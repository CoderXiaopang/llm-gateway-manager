# System Architecture Overview

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User/Developer                          │
└───────────────┬─────────────────────────────────┬───────────────┘
                │                                 │
                │ HTTPS (Port 3000)              │ HTTPS (Port 4000)
                │                                 │
┌───────────────▼─────────────────┐   ┌──────────▼────────────────┐
│     React Frontend (Vite)       │   │    LiteLLM Proxy          │
│  ┌──────────────────────────┐   │   │  ┌─────────────────────┐  │
│  │   UI Components          │   │   │  │  Router             │  │
│  │   - Model Manager        │   │   │  │  - OpenAI           │  │
│  │   - API Key Manager      │   │   │  │  - Anthropic        │  │
│  │   - Usage Dashboard      │   │   │  │  - Azure            │  │
│  └──────────────────────────┘   │   │  │  - Bedrock          │  │
│                                  │   │  └─────────────────────┘  │
│   State: Zustand                 │   │                           │
│   Data: React Query              │   │   Config: YAML            │
└───────────────┬──────────────────┘   └───────────┬───────────────┘
                │                                   │
                │ REST API (Port 8000)             │ HTTP API
                │                                   │
┌───────────────▼───────────────────────────────────▼───────────────┐
│                   FastAPI Backend (DDD)                            │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │              Presentation Layer (API)                        │ │
│  │  ┌────────────┐  ┌─────────────┐  ┌─────────────────────┐   │ │
│  │  │  Models    │  │  API Keys   │  │  Usage Tracking     │   │ │
│  │  │  Router    │  │  Router     │  │  Router             │   │ │
│  │  └────────────┘  └─────────────┘  └─────────────────────┘   │ │
│  │                                                              │ │
│  │  Middleware: Auth, CORS, Logging, Error Handling            │ │
│  └────────────────────┬─────────────────────────────────────────┘ │
│                       │                                            │
│  ┌────────────────────▼─────────────────────────────────────────┐ │
│  │              Application Layer (Use Cases)                   │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │ │
│  │  │  Create      │  │  Manage      │  │  Track           │   │ │
│  │  │  Model       │  │  API Keys    │  │  Usage           │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘   │ │
│  │                                                              │ │
│  │  DTOs, Application Services, Orchestration                  │ │
│  └────────────────────┬─────────────────────────────────────────┘ │
│                       │                                            │
│  ┌────────────────────▼─────────────────────────────────────────┐ │
│  │              Domain Layer (Business Logic)                   │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │ │
│  │  │  Model       │  │  APIKey      │  │  Repository      │   │ │
│  │  │  Entity      │  │  Entity      │  │  Interfaces      │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘   │ │
│  │                                                              │ │
│  │  Business Rules, Validation, Domain Services                │ │
│  └────────────────────┬─────────────────────────────────────────┘ │
│                       │                                            │
│  ┌────────────────────▼─────────────────────────────────────────┐ │
│  │           Infrastructure Layer (Technical)                   │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │ │
│  │  │  Repository  │  │  LiteLLM     │  │  Database        │   │ │
│  │  │  Impl        │  │  Client      │  │  Access          │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘   │ │
│  │                                                              │ │
│  │  ORM, External APIs, File System, Cache                     │ │
│  └────────────────────┬─────────────────────────────────────────┘ │
└─────────────────────────┼─────────────────────────────────────────┘
                          │
                ┌─────────▼──────────┐
                │   SQLite Database  │
                │  (litellm.db)      │
                │  - Models          │
                │  - API Keys        │
                │  - Usage Logs      │
                └────────────────────┘
```

## Layer Dependencies (DDD)

```
┌─────────────────────────────────────────────────────────────┐
│                      Dependency Flow                        │
│                   (Inward Dependencies)                     │
└─────────────────────────────────────────────────────────────┘

    Presentation Layer
           │
           │ depends on
           ▼
    Application Layer
           │
           │ depends on
           ▼
      Domain Layer
           ▲
           │ implements
           │
    Infrastructure Layer
```

**Key Principle**: The Domain Layer has NO dependencies on outer layers.

## Component Interaction Flow

### 1. Model Creation Flow
```
User Input
    │
    ▼
Frontend Component
    │
    │ POST /api/models
    ▼
API Router (Presentation)
    │
    │ calls
    ▼
Create Model Use Case (Application)
    │
    │ validates using
    ▼
Model Entity (Domain)
    │
    │ persists via
    ▼
Model Repository Interface (Domain)
    │
    │ implemented by
    ▼
Model Repository Impl (Infrastructure)
    │
    │ stores in
    ▼
SQLite Database
    │
    │ syncs with
    ▼
LiteLLM Client (Infrastructure)
    │
    │ updates
    ▼
LiteLLM Config YAML
```

### 2. API Request Flow
```
External Client
    │
    │ API Request
    ▼
LiteLLM Proxy
    │
    │ validates key
    ▼
Database (API Keys)
    │
    │ routes to
    ▼
LLM Provider (OpenAI/Anthropic/etc)
    │
    │ response
    ▼
LiteLLM Proxy
    │
    │ logs usage
    ▼
Backend API (Usage Tracking)
    │
    │ stores
    ▼
Database (Usage Logs)
```

## Technology Stack Map

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend Stack                          │
├─────────────────────────────────────────────────────────────┤
│  Framework:    React 18.2                                   │
│  Build Tool:   Vite 5.1                                     │
│  Runtime:      Bun 1.0                                      │
│  Language:     TypeScript 5.2                               │
│  State:        Zustand 4.5                                  │
│  Data Fetch:   React Query 5.24                             │
│  Routing:      React Router 6.22                            │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                     Backend Stack                           │
├─────────────────────────────────────────────────────────────┤
│  Framework:    FastAPI 0.109                                │
│  Language:     Python 3.11+                                 │
│  ORM:          SQLAlchemy 2.0                               │
│  Validation:   Pydantic 2.6                                 │
│  Migration:    Alembic 1.13                                 │
│  Auth:         python-jose 3.3                              │
│  Testing:      Pytest 8.0                                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  Infrastructure Stack                       │
├─────────────────────────────────────────────────────────────┤
│  Database:     SQLite 3 (dev) → PostgreSQL (prod)          │
│  Cache:        Redis 5.0 (optional)                         │
│  Proxy:        LiteLLM 1.30                                 │
│  Container:    Docker 24+                                   │
│  Orchestration: Docker Compose 3.8                          │
└─────────────────────────────────────────────────────────────┘
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Security Layers                         │
└─────────────────────────────────────────────────────────────┘

1. Network Layer
   ├── HTTPS/TLS encryption
   ├── CORS configuration
   └── Rate limiting

2. Application Layer
   ├── JWT authentication
   ├── API key validation
   ├── Input sanitization
   └── SQL injection prevention

3. Data Layer
   ├── Environment variables
   ├── Secret management
   ├── Database encryption
   └── Access control

4. Infrastructure Layer
   ├── Container isolation
   ├── Network segmentation
   └── Security scanning
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Docker Compose Setup                       │
└─────────────────────────────────────────────────────────────┘

[Docker Host]
    │
    ├── [litellm-gateway] Container
    │   ├── Image: ghcr.io/berriai/litellm:main-latest
    │   ├── Port: 4000
    │   └── Volume: ./litellm
    │
    ├── [llm-gateway-backend] Container
    │   ├── Build: Dockerfile.backend
    │   ├── Port: 8000
    │   └── Volume: ./src/backend, ./litellm
    │
    └── [llm-gateway-frontend] Container
        ├── Build: Dockerfile.frontend
        ├── Port: 3000
        └── Depends: backend

[Shared Volume]
    └── litellm/
        ├── litellm_config.yaml
        └── litellm.db
```

## Data Model (Domain)

```
┌────────────────────┐         ┌────────────────────┐
│      Model         │         │      APIKey        │
├────────────────────┤         ├────────────────────┤
│ + model_id         │         │ + key_id           │
│ + model_name       │         │ + key_name         │
│ + provider         │         │ + key_value        │
│ + status           │         │ + status           │
│ + litellm_params   │         │ + allowed_models   │
│ + display_name     │         │ + rate_limit       │
│ + description      │         │ + budget_limit     │
│ + max_tokens       │         │ + current_usage    │
│ + cost_per_1k      │         │ + expires_at       │
│ + tags             │         │ + created_at       │
│ + created_at       │         │ + updated_at       │
│ + updated_at       │         │ + last_used_at     │
├────────────────────┤         ├────────────────────┤
│ + validate()       │         │ + is_valid()       │
│ + activate()       │         │ + revoke()         │
│ + deactivate()     │         │ + record_usage()   │
│ + is_active()      │         │ + can_access()     │
└────────────────────┘         └────────────────────┘
```

## Quality Attributes Achieved

### Maintainability ✅
- Clear layer separation (DDD)
- Single Responsibility Principle
- Dependency Inversion
- Comprehensive documentation

### Scalability ✅
- Async architecture (FastAPI)
- Repository pattern
- Database abstraction
- Horizontal scaling ready

### Testability ✅
- Layer independence
- Interface-based design
- Dependency injection ready
- Pytest framework configured

### Extensibility ✅
- Plugin architecture (DDD)
- Easy to add new providers
- Easy to add new features
- Configuration-driven

### Performance 🔄
- Async/await patterns
- Caching ready (Redis)
- Database indexing ready
- Connection pooling

### Security ✅
- Environment-based secrets
- Input validation
- Type safety
- SQL injection prevention
