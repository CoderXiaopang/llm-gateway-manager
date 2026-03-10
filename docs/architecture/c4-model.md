# C4 Model Architecture Diagrams

## Level 1: System Context

```mermaid
graph TB
    User[User/Developer]
    LLMGateway[LLM Gateway Manager]
    LiteLLM[LiteLLM Proxy]
    OpenAI[OpenAI API]
    Anthropic[Anthropic API]
    Azure[Azure OpenAI]

    User -->|Manages Models & Keys| LLMGateway
    User -->|Makes API Calls| LiteLLM
    LLMGateway -->|Configures| LiteLLM
    LiteLLM -->|Routes Requests| OpenAI
    LiteLLM -->|Routes Requests| Anthropic
    LiteLLM -->|Routes Requests| Azure
```

## Level 2: Container Diagram

```mermaid
graph TB
    subgraph "LLM Gateway Manager"
        Frontend[React Frontend<br/>Vite + Bun]
        Backend[FastAPI Backend<br/>Python]
        DB[(SQLite Database)]
    end

    LiteLLM[LiteLLM Container<br/>Docker]

    User[User] -->|HTTPS| Frontend
    Frontend -->|REST API| Backend
    Backend -->|SQL| DB
    Backend -->|HTTP| LiteLLM
    LiteLLM -->|API Calls| Providers[LLM Providers]
```

## Level 3: Component Diagram (Backend)

```mermaid
graph TB
    subgraph "Presentation Layer"
        API[API Controllers]
        Middleware[Middleware]
    end

    subgraph "Application Layer"
        UseCases[Use Cases]
        DTOs[DTOs]
    end

    subgraph "Domain Layer"
        Entities[Entities]
        Repositories[Repository Interfaces]
        Services[Domain Services]
    end

    subgraph "Infrastructure Layer"
        RepoImpl[Repository Implementations]
        External[External Services]
        Database[Database Access]
    end

    API --> UseCases
    UseCases --> Entities
    UseCases --> Repositories
    Repositories -.implements.- RepoImpl
    RepoImpl --> Database
    UseCases --> External
```

## Level 4: Code Diagram (Model Entity)

```mermaid
classDiagram
    class Model {
        +str model_name
        +dict litellm_params
        +ModelStatus status
        +ModelProvider provider
        +datetime created_at
        +validate()
        +activate()
        +deactivate()
        +is_active()
    }

    class ModelStatus {
        <<enumeration>>
        ACTIVE
        INACTIVE
        DEPRECATED
    }

    class ModelProvider {
        <<enumeration>>
        OPENAI
        ANTHROPIC
        AZURE
        BEDROCK
    }

    Model --> ModelStatus
    Model --> ModelProvider
```

## Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant L as LiteLLM
    participant P as LLM Provider

    U->>F: Configure Model
    F->>B: POST /api/models
    B->>B: Validate & Store
    B->>L: Update Config
    L-->>B: Config Updated
    B-->>F: Model Created
    F-->>U: Success

    U->>L: API Request
    L->>L: Validate Key
    L->>P: Forward Request
    P-->>L: Response
    L-->>U: Response
    L->>B: Log Usage
```
