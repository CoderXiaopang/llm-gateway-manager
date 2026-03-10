# 快速开始指南

## 开发模式（推荐，无需 Docker）

### 1. 启动 LiteLLM（必需）

```bash
# 安装 LiteLLM
pip install litellm

# 启动 LiteLLM 服务
litellm --config litellm/litellm_config.yaml --port 4000
```

###2. 启动后端 API

```bash
cd src/backend
pip install -r ../../requirements.txt
python run.py
```

访问：http://localhost:8000/docs

### 3. 启动前端界面

```bash
cd src/frontend
bun install
bun run dev
```

访问：http://localhost:3000

## Docker 模式（生产环境）

```bash
# 构建并启动
docker compose -f config/docker-compose.yml up --build -d

# 查看日志
docker compose -f config/docker-compose.yml logs -f

# 停止服务
docker compose -f config/docker-compose.yml down
```

访问：
- 前端：http://localhost:3001
- 后端：http://localhost:8000
- LiteLLM：http://localhost:4000

## 故障排查

### 问题 1：端口被占用
```bash
# 查看端口占用
lsof -i :3000
lsof -i :4000
lsof -i :8000

# 杀掉进程
kill -9 <PID>
```

### 问题 2：依赖安装失败
```bash
# 后端
cd src/backend
pip install --upgrade pip
pip install -r ../../requirements.txt

# 前端
cd src/frontend
rm -rf node_modules bun.lockb
bun install
```

### 问题 3：LiteLLM 连接失败
确保 LiteLLM 服务已启动：
```bash
curl http://localhost:4000/health
```

## 环境要求

- Python 3.11+
- Bun 1.0+
- Docker (可选)
- LiteLLM

## 目录结构

```
多端转发/
├── litellm/                  # LiteLLM 配置
│   └── litellm_config.yaml  # 模型配置文件
├── src/
│   ├── backend/             # FastAPI 后端
│   │   ├── main.py         # API 入口
│   │   ├── run.py          # 开发服务器
│   │   ├── routers/        # API 路由
│   │   └── services/       # 业务逻辑
│   └── frontend/            # React 前端
│       ├── src/pages/      # 页面组件
│       └── src/api/        # API 客户端
├── config/                  # Docker 配置
├── docs/                    # 文档
└── tests/                   # 测试
```

## 预设模型别名

系统内置 8 个预设模型别名，可在**系统设置**页一键导入：

| 别名 | 实际模型 | 用途 |
|------|---------|------|
| `gpt-4o` | qwen3-235b | 智能对话 |
| `gpt-4o-mini` | qwen3.5-122b | 快速响应 |
| `claude-3-5-sonnet` | qwen3-235b | Anthropic 工具 |
| `claude-3-haiku` | qwen3.5-122b | Anthropic 快速 |
| `gemini-1.5-pro` | qwen3-235b | Gemini 工具 |
| `gemini-1.5-flash` | qwen3.5-122b | Gemini 快速 |
| `qwen-vl` | qwen2.5-vl-72b | 多模态 |
| `qwen-think` | qwen3.5-122b-think | 深度推理 |

## 接入示例

### Cursor / Windsurf

1. 打开设置 → Models → Add Model
2. Base URL: `http://localhost:4000/v1`
3. API Key: 任意值
4. Model: `gpt-4o`

### Python

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:4000/v1",
    api_key="any"
)

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```

### Claude Code CLI

```bash
export ANTHROPIC_BASE_URL=http://localhost:4000/anthropic
export ANTHROPIC_API_KEY=any

claude code --model claude-3-5-sonnet-20241022
```

## 更多文档

- API 文档：`docs/API.md`
- 后端实现：`docs/BACKEND_IMPLEMENTATION.md`
- 前端指南：`docs/QUICKSTART-FRONTEND.md`
- 部署指南：`docs/DEPLOYMENT.md`
