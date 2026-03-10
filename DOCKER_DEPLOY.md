# LiteLLM Gateway Manager - 一键部署指南

## 🚀 快速启动

### 前置要求
- Docker
- Docker Compose

### 一键部署

```bash
# 克隆或下载项目后，进入项目目录
cd 多端转发

# 一键启动所有服务
docker compose up -d

# 查看服务状态
docker compose ps

# 查看日志
docker compose logs -f
```

### 访问地址

启动成功后，访问以下地址：

- **前端管理界面**: http://localhost:3001
- **后端 API 文档**: http://localhost:8000/docs
- **LiteLLM 网关**: http://localhost:4000

## 📋 服务说明

| 服务 | 端口 | 说明 |
|------|------|------|
| frontend | 3001 | React 管理界面 |
| backend | 8000 | FastAPI 后端 API |
| litellm | 4000 | LiteLLM 协议转换网关 |

## 🔧 常用命令

```bash
# 启动服务
docker compose up -d

# 停止服务
docker compose down

# 重启服务
docker compose restart

# 查看日志
docker compose logs -f [service_name]

# 重新构建并启动
docker compose up -d --build

# 停止并删除所有数据（包括数据库）
docker compose down -v
```

## 📦 数据持久化

以下数据会自动持久化保存：
- LiteLLM 配置文件: `./litellm/litellm_config.yaml`
- LiteLLM 数据库: Docker volume `litellm-data`

## 🔄 更新部署

```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker compose up -d --build
```

## 🛠️ 故障排查

### 查看服务状态
```bash
docker compose ps
```

### 查看特定服务日志
```bash
# 前端日志
docker compose logs -f frontend

# 后端日志
docker compose logs -f backend

# LiteLLM 日志
docker compose logs -f litellm
```

### 重启单个服务
```bash
docker compose restart backend
```

### 健康检查
```bash
# 检查后端
curl http://localhost:8000/health

# 检查 LiteLLM
curl http://localhost:4000/health

# 检查前端
curl http://localhost:3001
```

## 🌐 网络访问

如果需要从其他机器访问，修改端口映射：

```yaml
services:
  frontend:
    ports:
      - "0.0.0.0:3001:80"  # 允许外部访问
```

## 📝 配置说明

### 环境变量

可以在 `docker-compose.yml` 中修改以下环境变量：

```yaml
backend:
  environment:
    - LITELLM_URL=http://litellm:4000
    - CORS_ORIGINS=http://localhost:3001,http://your-domain.com
```

### 端口映射

修改 `docker-compose.yml` 中的端口映射：

```yaml
ports:
  - "自定义端口:容器端口"
```

## 🔒 生产环境建议

1. **使用环境变量文件**
   ```bash
   # 创建 .env 文件
   cp .env.example .env
   # 编辑配置
   vim .env
   ```

2. **配置 HTTPS**
   - 使用 Nginx 反向代理
   - 配置 SSL 证书（Let's Encrypt）

3. **资源限制**
   在 `docker-compose.yml` 中添加：
   ```yaml
   deploy:
     resources:
       limits:
         cpus: '1'
         memory: 1G
   ```

4. **日志管理**
   ```yaml
   logging:
     driver: "json-file"
     options:
       max-size: "10m"
       max-file: "3"
   ```

## 📞 支持

- 项目问题: 创建 Issue
- 文档: 查看 `docs/` 目录

## 📄 许可证

MIT License
