# Production Deployment Recommendations

## Wikipedia RAG Assistant — From Prototype to Production

This document outlines recommendations for deploying the Wikipedia RAG Assistant in a production environment, addressing scalability, reliability, security, and observability.

---

## 1. Infrastructure & Deployment

### Current State (Development)
- Single-machine deployment
- Ollama running locally
- ChromaDB with SQLite backend
- Streamlit dev server

### Production Recommendations

| Component | Development | Production |
|-----------|-------------|------------|
| LLM Serving | Ollama (single instance) | vLLM or TGI behind a load balancer |
| Vector Store | ChromaDB (local SQLite) | Pinecone, Weaviate, or Qdrant (managed) |
| Database | SQLite (via ChromaDB) | PostgreSQL with pgvector extension |
| Application Server | Streamlit dev server | FastAPI + React/Next.js behind Nginx |
| Deployment | Local machine | Docker containers on Kubernetes (EKS/GKE) |

### Docker Architecture

```
┌────────────────────────────────────────────────┐
│                  Kubernetes Cluster             │
│                                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐ │
│  │  FastAPI  │  │  vLLM    │  │  Qdrant      │ │
│  │  (API)    │──│  (LLM)   │  │  (Vector DB) │ │
│  │  3 pods   │  │  GPU pod │  │  3 pods      │ │
│  └──────────┘  └──────────┘  └──────────────┘ │
│       │                                         │
│  ┌──────────┐  ┌──────────────────────────────┐ │
│  │  Next.js  │  │  PostgreSQL (metadata)      │ │
│  │  (UI)     │  │  + Redis (cache)            │ │
│  │  2 pods   │  │                              │ │
│  └──────────┘  └──────────────────────────────┘ │
└────────────────────────────────────────────────┘
```

## 2. Scalability

### Horizontal Scaling
- **API layer**: Stateless FastAPI pods behind a load balancer
- **LLM inference**: Multiple GPU nodes with request queuing (vLLM supports continuous batching)
- **Vector store**: Sharded Qdrant/Weaviate cluster for billions of vectors

### Data Pipeline
- Replace one-time `ingest.py` with an **async ingestion pipeline** (Celery + Redis or Apache Kafka)
- Incremental updates: only re-embed changed/new articles
- Schedule periodic Wikipedia refresh (weekly cron job)

### Embedding at Scale
- Batch embedding with GPU acceleration (sentence-transformers on CUDA)
- Pre-compute and cache embeddings; invalidate on content change

## 3. Performance Optimization

| Optimization | Technique |
|-------------|-----------|
| Response caching | Redis cache with TTL for frequent queries |
| Embedding cache | Store query embeddings to avoid recomputation |
| Model quantization | GGUF Q4_K_M or AWQ for faster inference |
| Async I/O | Use `httpx.AsyncClient` for non-blocking Ollama calls |
| Connection pooling | Pool ChromaDB/PostgreSQL connections |
| CDN | Serve static UI assets via CloudFront/Cloudflare |

### Latency Targets

| Operation | Dev (current) | Production Target |
|-----------|---------------|-------------------|
| Embedding (query) | ~200ms | <50ms (GPU) |
| Vector search | ~50ms | <10ms (managed DB) |
| LLM generation | ~10s | <3s (vLLM + GPU) |
| End-to-end | ~12s | <5s |

## 4. Reliability & Availability

### High Availability
- Deploy across multiple availability zones
- Database replication (primary + read replicas)
- Health checks and auto-restart for all services
- Circuit breakers for LLM service calls

### Monitoring & Observability
- **Metrics**: Prometheus + Grafana (latency, throughput, error rates)
- **Logging**: Structured JSON logs → ELK Stack or Loki
- **Tracing**: OpenTelemetry for end-to-end request tracing
- **Alerting**: PagerDuty/OpsGenie for P1 incidents

### Key Metrics to Track
- Query latency (p50, p95, p99)
- Retrieval relevance scores
- LLM token usage and generation time
- Error rates by component
- User satisfaction (thumbs up/down on answers)

## 5. Security

| Area | Recommendation |
|------|----------------|
| Authentication | OAuth 2.0 / JWT tokens |
| API rate limiting | Token bucket per user (100 req/min) |
| Input validation | Sanitize queries; max length limits |
| Data encryption | TLS in transit; AES-256 at rest |
| Model access | Private model registry; no public endpoints |
| Prompt injection | Input sanitization; output filtering |
| CORS | Restrict to known frontend domains |

## 6. Cost Estimation (Cloud)

### AWS Example (Monthly)

| Resource | Spec | Cost/month |
|----------|------|------------|
| GPU Instance (LLM) | g5.xlarge (1x A10G) | ~$800 |
| API Servers | 2x t3.medium | ~$60 |
| Managed Vector DB | Pinecone Starter | ~$70 |
| PostgreSQL | RDS db.t3.small | ~$30 |
| Redis | ElastiCache t3.small | ~$25 |
| Load Balancer | ALB | ~$20 |
| **Total** | | **~$1,005/month** |

### Cost Optimization
- Use spot instances for batch embedding jobs
- Auto-scale LLM pods based on queue depth
- Cache frequent queries to reduce GPU usage
- Consider serverless inference (AWS Bedrock, GCP Vertex) for variable traffic

## 7. Data Management

### Content Pipeline
1. **Scheduled crawling**: Weekly Wikipedia updates via MediaWiki API
2. **Change detection**: Compare page revision IDs; re-embed only changed articles
3. **Quality control**: Validate chunk quality before embedding
4. **Backup**: Daily ChromaDB/PostgreSQL snapshots to S3

### Expansion Strategy
- Start with 40 entities → scale to thousands
- Add new entity categories (events, organizations, concepts)
- Support multiple languages (multilingual embedding models)
- User-contributed knowledge sources

## 8. Testing Strategy

| Level | Tools | Coverage |
|-------|-------|----------|
| Unit tests | pytest | Chunker, classifier, embedder |
| Integration tests | pytest + testcontainers | End-to-end RAG pipeline |
| Load tests | Locust / k6 | 100 concurrent users |
| Quality tests | RAGAS framework | Retrieval relevance, answer faithfulness |
| A/B tests | Feature flags | Model comparisons, prompt variants |

## 9. Migration Path

### Phase 1: Containerize (Week 1)
- Dockerize all components
- Docker Compose for local multi-service setup
- Environment-based configuration

### Phase 2: Cloud Deploy (Week 2-3)
- Deploy to Kubernetes (EKS/GKE)
- Set up managed vector DB and PostgreSQL
- Configure monitoring and alerting

### Phase 3: Scale & Optimize (Week 4+)
- Add caching layer
- Implement auto-scaling
- Set up CI/CD pipeline
- Performance tuning and cost optimization

---

## Summary

The current prototype demonstrates the core RAG architecture effectively. For production deployment, the key upgrades are:

1. **GPU-accelerated LLM serving** (vLLM) for 3-5x latency improvement
2. **Managed vector database** (Qdrant/Pinecone) for scalability and reliability
3. **Proper API layer** (FastAPI) replacing Streamlit for production workloads
4. **Observability stack** for monitoring and debugging
5. **Security hardening** with authentication, rate limiting, and input validation

These changes would transform the system from a single-user prototype into a production-grade service capable of handling thousands of concurrent users.
