# API 文档

LLM Gateway Manager 管理后端 API 完整文档。

## 基础信息

- **Base URL**: `http://localhost:8000`
- **内容类型**: `application/json`
- **认证**: 暂无（未来可添加）

## 目录

- [模型管理 API](#模型管理-api)
- [日志查询 API](#日志查询-api)
- [系统控制 API](#系统控制-api)
- [接入信息 API](#接入信息-api)
- [错误码](#错误码)

---

## 模型管理 API

### 获取所有模型

获取当前配置的所有模型别名列表。

**请求**

```http
GET /api/models
```

**响应**

```json
[
  {
    "alias": "gpt-4o",
    "backend_model": "tensorzero::model_name::qwen3-235b-a22b-instruct-2507",
    "api_base": "http://117.148.167.73:3000/openai/v1",
    "api_key": "none",
    "enabled": true,
    "description": "通用智能对话"
  },
  {
    "alias": "gpt-4o-mini",
    "backend_model": "tensorzero::model_name::qwen3.5-122b-a11b-no-think",
    "api_base": "http://117.148.167.73:3000/openai/v1",
    "api_key": "none",
    "enabled": true,
    "description": "快速响应"
  }
]
```

---

### 创建模型别名

添加新的模型别名配置。

**请求**

```http
POST /api/models
Content-Type: application/json

{
  "alias": "my-gpt-4",
  "backend_model": "tensorzero::model_name::qwen3-235b-a22b-instruct-2507",
  "api_base": "http://117.148.167.73:3000/openai/v1",
  "api_key": "none",
  "enabled": true,
  "description": "自定义 GPT-4 模型"
}
```

**参数说明**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| alias | string | ✅ | 模型别名，对外暴露的名称 |
| backend_model | string | ✅ | 实际模型名称 |
| api_base | string | ✅ | 后端 API 地址 |
| api_key | string | | API 密钥，默认 "none" |
| enabled | boolean | | 是否启用，默认 true |
| description | string | | 模型用途说明 |

**响应**

```json
{
  "alias": "my-gpt-4",
  "backend_model": "tensorzero::model_name::qwen3-235b-a22b-instruct-2507",
  "api_base": "http://117.148.167.73:3000/openai/v1",
  "api_key": "none",
  "enabled": true,
  "description": "自定义 GPT-4 模型"
}
```

**状态码**

- `201 Created` - 创建成功
- `400 Bad Request` - 参数错误
- `409 Conflict` - 别名已存在

---

### 更新模型配置

更新现有模型的配置信息。

**请求**

```http
PUT /api/models/{alias}
Content-Type: application/json

{
  "alias": "my-gpt-4",
  "backend_model": "tensorzero::model_name::new-model",
  "api_base": "http://117.148.167.73:3000/openai/v1",
  "api_key": "none",
  "enabled": false,
  "description": "已禁用的模型"
}
```

**响应**

```json
{
  "alias": "my-gpt-4",
  "backend_model": "tensorzero::model_name::new-model",
  "api_base": "http://117.148.167.73:3000/openai/v1",
  "api_key": "none",
  "enabled": false,
  "description": "已禁用的模型"
}
```

**状态码**

- `200 OK` - 更新成功
- `404 Not Found` - 模型不存在
- `400 Bad Request` - 参数错误

---

### 删除模型

删除指定的模型别名。

**请求**

```http
DELETE /api/models/{alias}
```

**响应**

```json
{
  "message": "Model deleted successfully"
}
```

**状态码**

- `200 OK` 或 `204 No Content` - 删除成功
- `404 Not Found` - 模型不存在

---

### 测试模型连通性

测试指定模型的连接状态和响应延迟。

**请求**

```http
POST /api/models/{alias}/test
```

**响应（成功）**

```json
{
  "status": "success",
  "latency_ms": 234,
  "message": "Model is healthy"
}
```

**响应（失败）**

```json
{
  "status": "error",
  "error": "Connection timeout",
  "message": "Failed to connect to backend"
}
```

**状态码**

- `200 OK` - 测试完成（无论成功或失败）
- `404 Not Found` - 模型不存在

---

## 日志查询 API

### 查询请求日志

查询 LiteLLM 的请求日志，支持过滤和分页。

**请求**

```http
GET /api/logs?page=1&page_size=50&model=gpt-4o&protocol=openai&start_time=2024-01-01T00:00:00Z&end_time=2024-12-31T23:59:59Z
```

**查询参数**

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| page | integer | 页码 | 1 |
| page_size | integer | 每页条数 | 50 |
| model | string | 按模型别名过滤 | - |
| protocol | string | 按协议过滤（openai/anthropic/gemini） | - |
| start_time | string | 开始时间（ISO8601） | - |
| end_time | string | 结束时间（ISO8601） | - |

**响应**

```json
{
  "total": 1523,
  "page": 1,
  "page_size": 50,
  "items": [
    {
      "id": "req_abc123",
      "timestamp": "2024-03-09T10:30:45Z",
      "model": "gpt-4o",
      "protocol": "openai",
      "status": "success",
      "latency_ms": 1234,
      "input_tokens": 45,
      "output_tokens": 128,
      "total_tokens": 173,
      "cost": 0.00234,
      "user": "user_123",
      "endpoint": "/v1/chat/completions"
    }
  ]
}
```

**状态码**

- `200 OK` - 查询成功
- `400 Bad Request` - 参数错误（如日期格式错误）

---

### 获取日志统计

获取请求日志的统计信息。

**请求**

```http
GET /api/logs/stats?start_time=2024-03-01T00:00:00Z&end_time=2024-03-09T23:59:59Z&group_by=model
```

**查询参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| start_time | string | 开始时间（ISO8601） |
| end_time | string | 结束时间（ISO8601） |
| group_by | string | 分组维度（model/protocol/hour/day） |

**响应**

```json
{
  "total_requests": 15234,
  "total_tokens": 2345678,
  "total_input_tokens": 1234567,
  "total_output_tokens": 1111111,
  "average_latency_ms": 856,
  "success_rate": 0.982,
  "error_rate": 0.018,
  "total_cost": 34.56,
  "by_model": {
    "gpt-4o": {
      "requests": 8234,
      "tokens": 1234567,
      "average_latency_ms": 923,
      "success_rate": 0.985
    },
    "gpt-4o-mini": {
      "requests": 7000,
      "tokens": 1111111,
      "average_latency_ms": 678,
      "success_rate": 0.978
    }
  }
}
```

**状态码**

- `200 OK` - 查询成功

---

## 系统控制 API

### 获取系统状态

获取 LiteLLM 进程的运行状态。

**请求**

```http
GET /api/system/status
```

**响应**

```json
{
  "status": "healthy",
  "running": true,
  "litellm_version": "1.23.4",
  "start_time": "2024-03-09T08:00:00Z",
  "uptime_seconds": 9045,
  "config_loaded": true,
  "total_models": 8,
  "active_requests": 3
}
```

**状态码**

- `200 OK` - 查询成功

---

### 热重载配置

重新加载 LiteLLM 配置文件，无需重启服务。

**请求**

```http
POST /api/system/reload
```

**响应**

```json
{
  "status": "success",
  "message": "Configuration reloaded successfully",
  "timestamp": "2024-03-09T10:45:30Z"
}
```

**状态码**

- `200 OK` - 重载成功
- `202 Accepted` - 重载请求已接受
- `500 Internal Server Error` - 重载失败

---

### 重启服务

重启 LiteLLM 容器（危险操作）。

**请求**

```http
POST /api/system/restart
Content-Type: application/json

{
  "confirm": true
}
```

**参数说明**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| confirm | boolean | ✅ | 必须为 true 才能执行重启 |

**响应**

```json
{
  "status": "success",
  "message": "Service restart initiated",
  "estimated_downtime_seconds": 15
}
```

**状态码**

- `200 OK` 或 `202 Accepted` - 重启已启动
- `400 Bad Request` - 缺少确认参数
- `403 Forbidden` - 权限不足

---

## 接入信息 API

### 获取协议接入信息

获取三种协议的接入地址和可用模型列表。

**请求**

```http
GET /api/endpoints
```

**响应**

```json
{
  "openai": {
    "base_url": "http://localhost:4000/v1",
    "api_key_required": false,
    "api_key_placeholder": "none",
    "available_models": [
      "gpt-4o",
      "gpt-4o-mini",
      "qwen-vl",
      "qwen-think"
    ],
    "endpoints": [
      "/v1/chat/completions",
      "/v1/completions",
      "/v1/embeddings"
    ]
  },
  "anthropic": {
    "base_url": "http://localhost:4000/anthropic",
    "api_key_required": false,
    "api_key_placeholder": "none",
    "available_models": [
      "claude-3-5-sonnet-20241022",
      "claude-3-haiku-20240307"
    ],
    "endpoints": [
      "/anthropic/v1/messages"
    ]
  },
  "gemini": {
    "base_url": "http://localhost:4000/gemini/v1beta",
    "api_key_required": false,
    "api_key_placeholder": "none",
    "available_models": [
      "gemini-1.5-pro",
      "gemini-1.5-flash"
    ],
    "endpoints": [
      "/gemini/v1beta/models",
      "/gemini/v1beta/generateContent"
    ]
  }
}
```

**状态码**

- `200 OK` - 查询成功

---

## 错误码

### 标准错误响应格式

```json
{
  "error": {
    "code": "MODEL_NOT_FOUND",
    "message": "Model 'invalid-model' does not exist",
    "details": {
      "available_models": ["gpt-4o", "gpt-4o-mini"]
    }
  }
}
```

### HTTP 状态码说明

| 状态码 | 说明 |
|--------|------|
| 200 OK | 请求成功 |
| 201 Created | 资源创建成功 |
| 204 No Content | 请求成功，无返回内容 |
| 400 Bad Request | 请求参数错误 |
| 404 Not Found | 资源不存在 |
| 409 Conflict | 资源冲突（如别名重复） |
| 422 Unprocessable Entity | 请求格式正确但验证失败 |
| 429 Too Many Requests | 请求过于频繁 |
| 500 Internal Server Error | 服务器内部错误 |
| 502 Bad Gateway | 后端服务不可用 |
| 503 Service Unavailable | 服务暂时不可用 |

### 业务错误码

| 错误码 | 说明 |
|--------|------|
| MODEL_NOT_FOUND | 模型不存在 |
| MODEL_ALREADY_EXISTS | 模型别名已存在 |
| INVALID_MODEL_CONFIG | 模型配置无效 |
| BACKEND_UNREACHABLE | 后端服务不可达 |
| CONFIG_WRITE_ERROR | 配置文件写入失败 |
| LITELLM_RELOAD_FAILED | LiteLLM 重载失败 |
| DATABASE_ERROR | 数据库错误 |
| INVALID_TIME_RANGE | 时间范围无效 |

---

## 使用示例

### cURL 示例

**创建模型**

```bash
curl -X POST http://localhost:8000/api/models \
  -H "Content-Type: application/json" \
  -d '{
    "alias": "my-model",
    "backend_model": "tensorzero::model_name::qwen3-235b",
    "api_base": "http://117.148.167.73:3000/openai/v1",
    "api_key": "none",
    "enabled": true,
    "description": "My custom model"
  }'
```

**查询日志**

```bash
curl "http://localhost:8000/api/logs?page=1&page_size=10&model=gpt-4o"
```

**测试模型**

```bash
curl -X POST http://localhost:8000/api/models/gpt-4o/test
```

### Python 示例

```python
import requests

BASE_URL = "http://localhost:8000"

# 创建模型
def create_model():
    data = {
        "alias": "my-model",
        "backend_model": "tensorzero::model_name::qwen3-235b",
        "api_base": "http://117.148.167.73:3000/openai/v1",
        "api_key": "none",
        "enabled": True,
        "description": "My custom model"
    }
    response = requests.post(f"{BASE_URL}/api/models", json=data)
    return response.json()

# 获取日志
def get_logs(model=None, page=1, page_size=50):
    params = {"page": page, "page_size": page_size}
    if model:
        params["model"] = model

    response = requests.get(f"{BASE_URL}/api/logs", params=params)
    return response.json()

# 热重载配置
def reload_config():
    response = requests.post(f"{BASE_URL}/api/system/reload")
    return response.json()
```

### JavaScript 示例

```javascript
const BASE_URL = 'http://localhost:8000';

// 创建模型
async function createModel() {
  const response = await fetch(`${BASE_URL}/api/models`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      alias: 'my-model',
      backend_model: 'tensorzero::model_name::qwen3-235b',
      api_base: 'http://117.148.167.73:3000/openai/v1',
      api_key: 'none',
      enabled: true,
      description: 'My custom model'
    })
  });
  return await response.json();
}

// 获取日志
async function getLogs(model = null, page = 1, pageSize = 50) {
  const params = new URLSearchParams({ page, page_size: pageSize });
  if (model) params.append('model', model);

  const response = await fetch(`${BASE_URL}/api/logs?${params}`);
  return await response.json();
}

// 测试模型
async function testModel(alias) {
  const response = await fetch(`${BASE_URL}/api/models/${alias}/test`, {
    method: 'POST'
  });
  return await response.json();
}
```

---

## 速率限制

当前版本暂无速率限制。未来版本可能会添加以下限制：

- 模型创建/更新/删除：10 次/分钟
- 日志查询：100 次/分钟
- 系统重载：5 次/分钟
- 系统重启：1 次/5 分钟

---

## 版本历史

- **v1.0.0** (2024-03-09) - 初始版本
  - 模型管理 CRUD
  - 日志查询和统计
  - 系统控制接口
  - 协议接入信息
