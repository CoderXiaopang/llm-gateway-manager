# LLM Gateway Manager

基于 LiteLLM 的多协议 AI 网关管理平台，提供 Web 管理界面。

## ✨ 特性

- 🎯 **统一网关**: 支持 OpenAI、Anthropic、Gemini 三种协议
- 🖥️ **Web 管理**: 直观的前端管理界面（中文）
- 🔄 **热重载**: 修改配置无需重启服务
- 📊 **请求日志**: 完整的 API 调用日志和统计
- 🐳 **一键部署**: Docker Compose 快速部署
- 🚀 **易于集成**: 兼容 Cursor、Claude Code、Cherry Studio 等工具

## 🚀 快速开始

### 一键部署

```bash
./deploy.sh
```

或手动执行：

```bash
docker compose up -d
```

### 访问地址

- **前端管理界面**: http://localhost:3001
- **后端 API 文档**: http://localhost:8000/docs
- **LiteLLM 网关**: http://localhost:4000

## 📦 服务说明

| 服务 | 端口 | 说明 |
|------|------|------|
| frontend | 3001 | React 管理界面 |
| backend | 8000 | FastAPI 后端 API |
| litellm | 4000 | LiteLLM 协议转换网关 |

## 🎯 快速使用

1. 访问 http://localhost:3001
2. 点击「添加模型」配置模型别名
3. 在「接入总览」查看接入地址
4. 配置你的 AI 工具使用网关

## 🛠️ 常用命令

```bash
# 启动
docker compose up -d

# 停止
docker compose down

# 查看日志
docker compose logs -f

# 重启
docker compose restart

# 重新构建
docker compose up -d --build
```

## 📖 详细文档

- [Docker 部署指南](DOCKER_DEPLOY.md) - 完整部署文档
- [快速开始](QUICKSTART.md) - 开发模式启动
- [开发文档](开发文档.md) - 项目需求文档

## 📄 许可证

MIT License
