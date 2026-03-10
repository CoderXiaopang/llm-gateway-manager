# ADR-002: Technology Stack Selection

## Status
Accepted

## Context
We need to select appropriate technologies for:
- Backend API development
- Frontend development
- Database persistence
- LLM proxy integration
- Containerization

## Decision

### Backend: FastAPI + Python 3.11
**Rationale**:
- Modern async framework with excellent performance
- Native async/await support for LLM API calls
- Automatic OpenAPI documentation
- Strong typing with Pydantic
- Easy integration with LiteLLM (Python library)

### Frontend: React + Vite + Bun
**Rationale**:
- React 18 for modern UI development
- Vite for fast development and optimized builds
- Bun for faster package management and runtime
- TypeScript for type safety

### Database: SQLite (upgradeable to PostgreSQL)
**Rationale**:
- Simple setup for development
- Zero configuration
- LiteLLM uses SQLite by default
- Easy migration path to PostgreSQL for production

### LLM Proxy: LiteLLM
**Rationale**:
- Unified interface for multiple providers
- Built-in load balancing and failover
- Cost tracking and analytics
- Active development and community

### Containerization: Docker + Docker Compose
**Rationale**:
- Consistent development environment
- Easy service orchestration
- Production-ready deployment
- Isolation and portability

## Consequences

### Positive
- **Performance**: Async Python + modern JS tooling
- **Developer Experience**: Fast builds, hot reload, type safety
- **Integration**: Seamless LiteLLM integration
- **Scalability**: Can upgrade database and add services

### Negative
- **Bun Maturity**: Newer runtime, less ecosystem
- **SQLite Limitations**: Not ideal for high concurrency
- **Migration Effort**: Future PostgreSQL migration required for production

## Alternatives Considered

### Backend Alternatives
1. **Node.js + Express**: Less optimal for LiteLLM integration
2. **Django**: Heavier framework, overkill for API-only service
3. **Go**: Better performance but less LiteLLM support

### Frontend Alternatives
1. **Next.js**: Overkill for SPA, server components not needed
2. **Vue**: Team familiarity with React
3. **Svelte**: Smaller ecosystem

### Database Alternatives
1. **PostgreSQL**: More complex setup for development
2. **MongoDB**: Not ideal for relational data
3. **Redis**: Not suitable for primary storage

## Technology Matrix

| Component | Technology | Version | Justification |
|-----------|-----------|---------|---------------|
| Backend Framework | FastAPI | 0.109+ | Async, OpenAPI, Pydantic |
| Language | Python | 3.11+ | LiteLLM compatibility |
| Frontend Framework | React | 18+ | Modern, popular, maintained |
| Build Tool | Vite | 5+ | Fast, optimized |
| Runtime | Bun | 1.0+ | Speed, modern |
| Database | SQLite | 3+ | Simple, LiteLLM compatible |
| LLM Proxy | LiteLLM | 1.30+ | Multi-provider support |
| Container | Docker | 24+ | Standard, reliable |

## Migration Path

### Phase 1: Development (Current)
- SQLite database
- Local Docker Compose
- Development mode

### Phase 2: Production
- Migrate to PostgreSQL
- Add Redis for caching
- Production Docker orchestration
- Add monitoring (Prometheus/Grafana)

## References
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LiteLLM Documentation](https://docs.litellm.ai/)
- [Bun Documentation](https://bun.sh/)

## Date
2026-03-09

## Authors
System Architecture Designer
