# Domain-Driven Design Architecture

## Overview
This project follows Domain-Driven Design (DDD) principles with a clean layered architecture.

## Layer Structure

### 1. Domain Layer (`src/backend/domain/`)
The core business logic layer, independent of external frameworks.

**Components:**
- `entities/` - Core business entities (Model, APIKey)
- `repositories/` - Repository interfaces (contracts)
- `services/` - Domain services for complex business logic
- `value_objects/` - Immutable value objects
- `events/` - Domain events

**Principles:**
- Framework-independent
- Contains business rules and validation
- No dependencies on outer layers

### 2. Application Layer (`src/backend/application/`)
Orchestrates domain logic and defines use cases.

**Components:**
- `use_cases/` - Application use cases
- `dtos/` - Data Transfer Objects
- `services/` - Application services
- `interfaces/` - Application-level interfaces

**Responsibilities:**
- Coordinate domain objects
- Implement use cases
- Transaction management

### 3. Infrastructure Layer (`src/backend/infrastructure/`)
Technical implementations and external integrations.

**Components:**
- `database/` - Database connections and ORM
- `repositories/` - Repository implementations
- `external/` - External service integrations (LiteLLM)
- `cache/` - Caching implementations
- `messaging/` - Event bus implementations

**Responsibilities:**
- Implement repository interfaces
- Integrate with external services
- Handle persistence

### 4. Presentation Layer (`src/backend/presentation/`)
API endpoints and HTTP handling.

**Components:**
- `api/` - FastAPI routers and endpoints
- `middleware/` - HTTP middleware
- `schemas/` - Request/response schemas
- `dependencies/` - FastAPI dependencies

**Responsibilities:**
- HTTP request/response handling
- Input validation
- Authentication/Authorization

## Dependency Rule

Dependencies flow inward:
```
Presentation -> Application -> Domain
Infrastructure -> Application -> Domain
```

The Domain layer has no dependencies on outer layers.

## Benefits

1. **Testability** - Each layer can be tested independently
2. **Maintainability** - Clear separation of concerns
3. **Flexibility** - Easy to swap implementations
4. **Scalability** - Organized structure for growth
5. **Business Focus** - Domain logic is isolated and protected
