# Project Structure Overview

## Created: 2026-03-09

## Complete Directory Structure

```
/Users/quxiaopang/个人文件/代码/多端转发/
│
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
├── README.md                    # Project documentation
├── requirements.txt             # Python dependencies
│
├── config/                      # Configuration files
│   ├── docker-compose.yml       # Docker orchestration
│   ├── Dockerfile.backend       # Backend container
│   └── Dockerfile.frontend      # Frontend container
│
├── src/                         # Source code
│   ├── backend/                 # FastAPI backend (DDD)
│   │   ├── __init__.py
│   │   ├── domain/              # Domain Layer
│   │   │   ├── entities/        # Business entities
│   │   │   │   ├── __init__.py
│   │   │   │   ├── model.py     # Model entity
│   │   │   │   └── api_key.py   # API Key entity
│   │   │   ├── repositories/    # Repository interfaces
│   │   │   │   ├── __init__.py
│   │   │   │   ├── model_repository.py
│   │   │   │   └── api_key_repository.py
│   │   │   └── services/        # Domain services
│   │   │       └── __init__.py
│   │   ├── application/         # Application Layer
│   │   │   ├── use_cases/       # Use case implementations
│   │   │   │   └── __init__.py
│   │   │   └── dtos/            # Data transfer objects
│   │   │       └── __init__.py
│   │   ├── infrastructure/      # Infrastructure Layer
│   │   │   ├── database/        # Database setup
│   │   │   │   └── __init__.py
│   │   │   ├── repositories/    # Repository implementations
│   │   │   │   └── __init__.py
│   │   │   └── external/        # External services (LiteLLM)
│   │   │       └── __init__.py
│   │   └── presentation/        # Presentation Layer
│   │       ├── api/             # API routes
│   │       │   └── __init__.py
│   │       └── middleware/      # HTTP middleware
│   │           └── __init__.py
│   │
│   └── frontend/                # React frontend
│       ├── index.html           # HTML template
│       ├── package.json         # Node dependencies
│       ├── tsconfig.json        # TypeScript config
│       ├── vite.config.ts       # Vite config
│       └── src/
│           ├── main.tsx         # Entry point
│           └── App.tsx          # Root component
│
├── litellm/                     # LiteLLM configuration
│   └── litellm_config.yaml      # LiteLLM config
│
├── docs/                        # Documentation
│   ├── README.md                # Documentation index
│   └── architecture/
│       ├── ddd-layers.md        # DDD architecture guide
│       ├── c4-model.md          # C4 diagrams
│       ├── adr-001-ddd-architecture.md
│       └── adr-002-technology-stack.md
│
├── tests/                       # Test files
│   ├── __init__.py
│   └── conftest.py              # Pytest configuration
│
└── scripts/                     # Utility scripts
    ├── setup.sh                 # Initial setup
    └── dev.sh                   # Development startup
```

## Architecture Layers (DDD)

### 1. Domain Layer (`src/backend/domain/`)
**Status**: ✅ Core entities created
- `entities/model.py` - Model entity with business logic
- `entities/api_key.py` - API Key entity with validation
- `repositories/` - Repository interfaces (contracts)

### 2. Application Layer (`src/backend/application/`)
**Status**: ⚠️ Ready for implementation
- `use_cases/` - Application use cases
- `dtos/` - Request/response DTOs

### 3. Infrastructure Layer (`src/backend/infrastructure/`)
**Status**: ⚠️ Ready for implementation
- `database/` - Database connections
- `repositories/` - Repository implementations
- `external/` - LiteLLM integration

### 4. Presentation Layer (`src/backend/presentation/`)
**Status**: ⚠️ Ready for implementation
- `api/` - FastAPI routers
- `middleware/` - HTTP middleware

## Key Features Created

### Backend (DDD Architecture)
✅ Domain entities with business logic
✅ Repository interfaces (dependency inversion)
✅ Complete layer structure
✅ Type-safe entities with validation
⚠️ Use cases (to be implemented)
⚠️ Repository implementations (to be implemented)
⚠️ API endpoints (to be implemented)

### Frontend (React + Vite)
✅ Project structure
✅ TypeScript configuration
✅ Vite build setup
✅ Basic React app skeleton
⚠️ UI components (to be implemented)
⚠️ State management (to be implemented)

### Configuration
✅ Docker Compose orchestration
✅ Backend Dockerfile
✅ Frontend Dockerfile
✅ LiteLLM configuration
✅ Environment template
✅ Git ignore rules

### Documentation
✅ README with quick start
✅ Architecture documentation
✅ DDD layers explanation
✅ C4 model diagrams
✅ ADR-001: DDD Architecture
✅ ADR-002: Technology Stack

### Scripts
✅ Setup script
✅ Development script

## Next Steps

### Phase 1: Core Implementation
1. ✅ Project structure created
2. ⚠️ Implement repository implementations
3. ⚠️ Create database models and migrations
4. ⚠️ Implement use cases
5. ⚠️ Create API endpoints

### Phase 2: Frontend Development
1. ⚠️ Create UI components
2. ⚠️ Implement state management
3. ⚠️ Build model management interface
4. ⚠️ Build API key management interface

### Phase 3: Integration
1. ⚠️ Connect frontend to backend
2. ⚠️ Integrate with LiteLLM
3. ⚠️ Add authentication
4. ⚠️ Add monitoring

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Backend Framework | FastAPI 0.109+ | Async REST API |
| Language | Python 3.11+ | Backend logic |
| Frontend | React 18 | UI framework |
| Build Tool | Vite 5+ | Frontend build |
| Runtime | Bun 1.0+ | Package manager |
| Database | SQLite | Development DB |
| LLM Proxy | LiteLLM 1.30+ | Multi-provider gateway |
| Container | Docker | Deployment |

## Quality Attributes

### Maintainability
- ✅ Clear layer separation
- ✅ DDD principles
- ✅ Type safety (Pydantic, TypeScript)
- ✅ Comprehensive documentation

### Scalability
- ✅ Async FastAPI
- ✅ Repository pattern for data access
- ✅ Containerized deployment
- ⚠️ Can migrate to PostgreSQL

### Testability
- ✅ Layer independence
- ✅ Repository interfaces
- ✅ Pytest configuration
- ⚠️ Tests to be implemented

### Security
- ✅ Environment variable configuration
- ✅ Git ignore for secrets
- ⚠️ Authentication to be implemented
- ⚠️ Input validation to be added

## File Count Summary

- Backend Python files: 17+
- Frontend TypeScript files: 3+
- Configuration files: 10+
- Documentation files: 6+
- Total structured files: 36+
