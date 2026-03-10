# LiteLLM Management Backend

FastAPI backend for managing LiteLLM models and monitoring request logs.

## Features

- **Model Management**: Full CRUD operations for LiteLLM model configurations
- **Log Analysis**: Query and analyze request logs from LiteLLM database
- **System Control**: Health checks, config reload, and system status
- **Auto Reload**: Automatic LiteLLM configuration reload after changes

## Project Structure

```
src/backend/
├── main.py                 # FastAPI application entry point
├── schemas.py              # Pydantic v2 data models
├── services/
│   ├── config_manager.py   # YAML configuration management
│   └── litellm_client.py   # LiteLLM API client
├── routers/
│   ├── models.py           # Model CRUD endpoints
│   ├── logs.py             # Log query endpoints
│   └── system.py           # System control endpoints
├── run.py                  # Development server script
└── .env.example            # Environment variables template

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp src/backend/.env.example src/backend/.env
# Edit .env with your settings
```

3. Ensure LiteLLM is running:
```bash
# Default: http://0.0.0.0:4000
litellm --config litellm_config.yaml
```

## Running

### Development Mode
```bash
cd src/backend
python run.py
```

### Production Mode
```bash
cd src/backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Models
- `GET /api/models` - List all models
- `GET /api/models/{model_name}` - Get specific model
- `POST /api/models` - Create new model
- `PUT /api/models/{model_name}` - Update model
- `DELETE /api/models/{model_name}` - Delete model
- `POST /api/models/test` - Test model with prompt
- `GET /api/models/litellm/active` - Get active models from LiteLLM

### Logs
- `GET /api/logs` - Query logs with filters and pagination
- `GET /api/logs/stats` - Get log statistics
- `GET /api/logs/models` - Get unique models from logs
- `DELETE /api/logs` - Clear logs with optional filters

### System
- `GET /api/system/status` - Get system status
- `POST /api/system/reload` - Reload LiteLLM config
- `GET /api/system/health` - Health check
- `GET /api/system/config` - Get config file info
- `GET /api/system/database` - Get database info
- `GET /api/system/metrics` - Get LiteLLM metrics
- `POST /api/system/restart` - Restart LiteLLM
- `GET /api/system/settings` - Get LiteLLM settings
- `PUT /api/system/settings` - Update settings

## Configuration

### Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `BACKEND_HOST` - Server host (default: 0.0.0.0)
- `BACKEND_PORT` - Server port (default: 8000)
- `LITELLM_API_URL` - LiteLLM API URL (default: http://0.0.0.0:4000)
- `LITELLM_MASTER_KEY` - LiteLLM master key
- `LITELLM_CONFIG_PATH` - Path to litellm_config.yaml
- `LITELLM_DB_PATH` - Path to litellm.db

### Model Configuration

Models are stored in `litellm_config.yaml` with the following structure:

```yaml
model_list:
  - model_name: "gpt-4"
    litellm_params:
      model: "openai/gpt-4"  # Note: Must include openai/ prefix
      api_key: "os.environ/OPENAI_API_KEY"
    model_info:
      id: "gpt-4"
      provider: "openai"
```

**Important**: The `model` field in `litellm_params` must include the `openai/` prefix for proper routing.

## Database Schema

Reads from LiteLLM's SQLite database (`litellm.db`):

- **Table**: `LiteLLM_SpendLogs`
- **Key Fields**: request_id, model, user, startTime, endTime, spend, tokens

## Development

### Code Style
```bash
# Format code
black src/backend/

# Lint
ruff check src/backend/

# Type check
mypy src/backend/
```

### Testing
```bash
pytest tests/
```

## Architecture

- **FastAPI**: Modern async web framework
- **Pydantic v2**: Data validation and serialization
- **httpx**: Async HTTP client for LiteLLM API
- **aiosqlite**: Async SQLite for log queries
- **PyYAML**: YAML configuration management

## License

See main project LICENSE file.
