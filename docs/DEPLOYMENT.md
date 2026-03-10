# 部署指南

LLM Gateway Manager 生产环境部署完整指南。

## 目录

- [部署前准备](#部署前准备)
- [Docker 部署](#docker-部署)
- [环境变量配置](#环境变量配置)
- [数据持久化](#数据持久化)
- [反向代理配置](#反向代理配置)
- [安全加固](#安全加固)
- [监控和日志](#监控和日志)
- [备份和恢复](#备份和恢复)
- [故障排查](#故障排查)
- [性能优化](#性能优化)

---

## 部署前准备

### 系统要求

**硬件要求**

- CPU: 2 核心以上
- 内存: 4GB 以上（推荐 8GB）
- 磁盘: 20GB 可用空间（用于日志和数据库）
- 网络: 稳定的互联网连接

**软件要求**

- 操作系统: Linux (Ubuntu 20.04+, CentOS 8+, Debian 11+) 或 macOS
- Docker: 20.10 或更高版本
- Docker Compose: 2.0 或更高版本

**端口要求**

确保以下端口未被占用：

- `3001`: 前端管理界面
- `4000`: LiteLLM 网关
- `8000`: 管理后端 API

### 安装 Docker

**Ubuntu/Debian**

```bash
# 更新包索引
sudo apt-get update

# 安装依赖
sudo apt-get install -y apt-transport-https ca-certificates curl software-properties-common

# 添加 Docker 官方 GPG 密钥
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# 添加 Docker 仓库
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 安装 Docker
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# 启动 Docker
sudo systemctl start docker
sudo systemctl enable docker

# 验证安装
docker --version
docker compose version
```

**CentOS/RHEL**

```bash
# 安装 Docker
sudo yum install -y yum-utils
sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo yum install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# 启动 Docker
sudo systemctl start docker
sudo systemctl enable docker
```

---

## Docker 部署

### 快速部署

```bash
# 克隆项目
git clone <repository-url>
cd llm-gateway

# 创建环境配置文件
cp .env.example .env

# 编辑环境变量（见下节）
nano .env

# 创建必要的目录
mkdir -p litellm logs

# 启动所有服务
docker compose up -d

# 查看服务状态
docker compose ps

# 查看日志
docker compose logs -f
```

### 分步部署

**1. 准备配置文件**

创建 `.env` 文件：

```bash
# .env
# LiteLLM 配置
LITELLM_URL=http://litellm:4000
CONFIG_PATH=/app/litellm/litellm_config.yaml
DB_PATH=/app/litellm/litellm.db

# 后端配置
BACKEND_PORT=8000
BACKEND_LOG_LEVEL=info

# 前端配置
FRONTEND_PORT=3001
VITE_API_BASE_URL=http://localhost:8000

# 默认后端模型地址
DEFAULT_API_BASE=http://117.148.167.73:3000/openai/v1
DEFAULT_API_KEY=none
```

**2. 创建初始配置**

创建 `litellm/litellm_config.yaml`：

```yaml
model_list: []

general_settings:
  store_prompts_in_spend_logs: true
  max_parallel_requests: 100
  num_workers: 4
```

**3. 启动服务**

```bash
# 拉取镜像
docker compose pull

# 启动服务
docker compose up -d litellm
docker compose up -d backend
docker compose up -d frontend

# 验证服务
curl http://localhost:4000/health
curl http://localhost:8000/api/models
curl http://localhost:3001
```

**4. 验证部署**

```bash
# 检查容器状态
docker compose ps

# 检查日志
docker compose logs litellm
docker compose logs backend
docker compose logs frontend

# 测试 API
curl http://localhost:8000/api/system/status
```

---

## 环境变量配置

### 完整环境变量列表

```bash
# .env

# ========== LiteLLM 配置 ==========
LITELLM_URL=http://litellm:4000
LITELLM_PORT=4000
CONFIG_PATH=/app/litellm/litellm_config.yaml
DB_PATH=/app/litellm/litellm.db

# LiteLLM 高级配置
LITELLM_LOG_LEVEL=INFO
LITELLM_NUM_WORKERS=4
LITELLM_MAX_PARALLEL_REQUESTS=100
LITELLM_TIMEOUT=600

# ========== 后端配置 ==========
BACKEND_PORT=8000
BACKEND_HOST=0.0.0.0
BACKEND_LOG_LEVEL=info
BACKEND_WORKERS=4

# 数据库配置
DATABASE_URL=sqlite:///app/litellm/litellm.db

# CORS 配置
CORS_ORIGINS=http://localhost:3001,http://localhost:3000
CORS_ALLOW_CREDENTIALS=true

# ========== 前端配置 ==========
FRONTEND_PORT=3001
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_TITLE=LLM Gateway Manager

# ========== 默认配置 ==========
DEFAULT_API_BASE=http://117.148.167.73:3000/openai/v1
DEFAULT_API_KEY=none

# ========== 可选配置 ==========
# 启用认证（未来版本）
# ENABLE_AUTH=false
# JWT_SECRET=your-secret-key

# 启用 HTTPS
# ENABLE_HTTPS=false
# SSL_CERT_PATH=/path/to/cert.pem
# SSL_KEY_PATH=/path/to/key.pem
```

### 生产环境推荐配置

```bash
# .env.production

# 使用生产级别的日志
BACKEND_LOG_LEVEL=warning
LITELLM_LOG_LEVEL=WARNING

# 增加工作进程数
BACKEND_WORKERS=8
LITELLM_NUM_WORKERS=8

# 限制并发请求
LITELLM_MAX_PARALLEL_REQUESTS=200

# 增加超时时间
LITELLM_TIMEOUT=900

# 启用 CORS 白名单
CORS_ORIGINS=https://yourdomain.com
CORS_ALLOW_CREDENTIALS=true

# 数据库路径
DB_PATH=/data/litellm/litellm.db
CONFIG_PATH=/data/litellm/litellm_config.yaml
```

---

## 数据持久化

### 数据卷配置

修改 `docker-compose.yml` 添加持久化卷：

```yaml
version: '3.8'

services:
  litellm:
    image: ghcr.io/berriai/litellm:main-latest
    volumes:
      - ./litellm/litellm_config.yaml:/app/config.yaml
      - litellm-db:/app/data
      - litellm-logs:/app/logs
    restart: unless-stopped

  backend:
    volumes:
      - ./litellm:/app/litellm
      - backend-logs:/app/logs
    restart: unless-stopped

  frontend:
    restart: unless-stopped

volumes:
  litellm-db:
    driver: local
  litellm-logs:
    driver: local
  backend-logs:
    driver: local
```

### 外部存储挂载

使用外部存储（如 NFS、EBS）：

```yaml
volumes:
  litellm-db:
    driver: local
    driver_opts:
      type: nfs
      o: addr=nfs-server,rw
      device: ":/path/to/litellm-db"
```

---

## 反向代理配置

### Nginx 配置

```nginx
# /etc/nginx/sites-available/llm-gateway

upstream frontend {
    server localhost:3001;
}

upstream backend {
    server localhost:8000;
}

upstream litellm {
    server localhost:4000;
}

# HTTP 重定向到 HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

# HTTPS 配置
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    # SSL 证书
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # 前端
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # 管理后端 API
    location /api/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时配置
        proxy_connect_timeout 600s;
        proxy_send_timeout 600s;
        proxy_read_timeout 600s;
    }

    # LiteLLM 网关
    location /v1/ {
        proxy_pass http://litellm;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 流式响应支持
        proxy_buffering off;
        proxy_cache off;

        # 超时配置
        proxy_connect_timeout 600s;
        proxy_send_timeout 600s;
        proxy_read_timeout 600s;
    }

    # Anthropic 协议
    location /anthropic/ {
        proxy_pass http://litellm;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_buffering off;
    }

    # Gemini 协议
    location /gemini/ {
        proxy_pass http://litellm;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_buffering off;
    }

    # 日志
    access_log /var/log/nginx/llm-gateway-access.log;
    error_log /var/log/nginx/llm-gateway-error.log;
}
```

启用配置：

```bash
# 创建软链接
sudo ln -s /etc/nginx/sites-available/llm-gateway /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重载配置
sudo systemctl reload nginx
```

### Traefik 配置

```yaml
# docker-compose.traefik.yml
version: '3.8'

services:
  traefik:
    image: traefik:v2.10
    command:
      - --api.insecure=true
      - --providers.docker=true
      - --entrypoints.web.address=:80
      - --entrypoints.websecure.address=:443
      - --certificatesresolvers.letsencrypt.acme.tlschallenge=true
      - --certificatesresolvers.letsencrypt.acme.email=your@email.com
      - --certificatesresolvers.letsencrypt.acme.storage=/letsencrypt/acme.json
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - ./letsencrypt:/letsencrypt

  frontend:
    labels:
      - traefik.enable=true
      - traefik.http.routers.frontend.rule=Host(`yourdomain.com`)
      - traefik.http.routers.frontend.entrypoints=websecure
      - traefik.http.routers.frontend.tls.certresolver=letsencrypt

  backend:
    labels:
      - traefik.enable=true
      - traefik.http.routers.backend.rule=Host(`yourdomain.com`) && PathPrefix(`/api`)
      - traefik.http.routers.backend.entrypoints=websecure
      - traefik.http.routers.backend.tls.certresolver=letsencrypt

  litellm:
    labels:
      - traefik.enable=true
      - traefik.http.routers.litellm.rule=Host(`yourdomain.com`) && (PathPrefix(`/v1`) || PathPrefix(`/anthropic`) || PathPrefix(`/gemini`))
      - traefik.http.routers.litellm.entrypoints=websecure
      - traefik.http.routers.litellm.tls.certresolver=letsencrypt
```

---

## 安全加固

### 1. 限制网络访问

使用防火墙限制访问：

```bash
# UFW (Ubuntu)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# 仅允许特定 IP 访问管理端口
sudo ufw allow from 192.168.1.0/24 to any port 8000
```

### 2. 启用 HTTPS

使用 Let's Encrypt 免费证书：

```bash
# 安装 Certbot
sudo apt-get install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d yourdomain.com

# 自动续期
sudo certbot renew --dry-run
```

### 3. 环境变量安全

不要将敏感信息提交到 Git：

```bash
# .gitignore
.env
.env.production
.env.local
litellm/*.db
litellm/*.log
```

### 4. 容器安全

```yaml
# docker-compose.yml 安全配置
services:
  backend:
    read_only: true
    security_opt:
      - no-new-privileges:true
    cap_drop:
      - ALL
    cap_add:
      - NET_BIND_SERVICE
```

---

## 监控和日志

### 日志管理

```yaml
# docker-compose.yml
services:
  litellm:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### 查看日志

```bash
# 实时日志
docker compose logs -f

# 特定服务日志
docker compose logs -f backend

# 最近 100 行
docker compose logs --tail=100 litellm

# 导出日志
docker compose logs > logs/$(date +%Y%m%d).log
```

### Prometheus 监控

```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'litellm'
    static_configs:
      - targets: ['litellm:4000']
```

---

## 备份和恢复

### 自动备份脚本

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR=/backups
DATE=$(date +%Y%m%d_%H%M%S)

# 备份数据库
docker compose exec -T backend sqlite3 /app/litellm/litellm.db ".backup '/tmp/litellm_${DATE}.db'"
docker compose cp backend:/tmp/litellm_${DATE}.db ${BACKUP_DIR}/

# 备份配置
docker compose cp backend:/app/litellm/litellm_config.yaml ${BACKUP_DIR}/config_${DATE}.yaml

# 删除 7 天前的备份
find ${BACKUP_DIR} -type f -mtime +7 -delete

echo "Backup completed: ${DATE}"
```

设置定时任务：

```bash
# 添加到 crontab
crontab -e

# 每天凌晨 2 点备份
0 2 * * * /path/to/backup.sh >> /var/log/llm-gateway-backup.log 2>&1
```

### 恢复数据

```bash
# 恢复数据库
docker compose cp /backups/litellm_20240309.db backend:/tmp/
docker compose exec backend mv /tmp/litellm_20240309.db /app/litellm/litellm.db

# 恢复配置
docker compose cp /backups/config_20240309.yaml backend:/app/litellm/litellm_config.yaml

# 重启服务
docker compose restart
```

---

## 故障排查

### 常见问题

#### 1. 服务无法启动

```bash
# 检查端口占用
netstat -tulpn | grep -E "3001|4000|8000"

# 检查 Docker 日志
docker compose logs

# 检查磁盘空间
df -h

# 清理 Docker 资源
docker system prune -a
```

#### 2. LiteLLM 连接失败

```bash
# 检查 LiteLLM 健康状态
curl http://localhost:4000/health

# 检查配置文件
cat litellm/litellm_config.yaml

# 手动重载配置
curl -X POST http://localhost:8000/api/system/reload
```

#### 3. 数据库锁定

```bash
# 停止服务
docker compose down

# 删除数据库锁
rm litellm/*.db-shm litellm/*.db-wal

# 重启服务
docker compose up -d
```

#### 4. 高内存占用

```bash
# 查看容器资源使用
docker stats

# 限制容器内存
# 在 docker-compose.yml 添加:
services:
  litellm:
    deploy:
      resources:
        limits:
          memory: 2G
```

### 诊断命令

```bash
# 完整诊断脚本
#!/bin/bash

echo "=== Docker 状态 ==="
docker compose ps

echo -e "\n=== 容器资源使用 ==="
docker stats --no-stream

echo -e "\n=== 服务健康检查 ==="
curl -s http://localhost:4000/health | jq .
curl -s http://localhost:8000/api/system/status | jq .

echo -e "\n=== 磁盘空间 ==="
df -h

echo -e "\n=== 最近日志 ==="
docker compose logs --tail=50
```

---

## 性能优化

### 1. 数据库优化

```sql
-- 在 litellm.db 中执行
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA cache_size=10000;
PRAGMA temp_store=MEMORY;
```

### 2. LiteLLM 优化

```yaml
# litellm_config.yaml
general_settings:
  num_workers: 8
  max_parallel_requests: 200
  request_timeout: 600
  cache:
    type: redis
    host: localhost
    port: 6379
```

### 3. 后端优化

```bash
# 增加工作进程
BACKEND_WORKERS=8

# 使用更快的 ASGI 服务器
pip install uvloop httptools
uvicorn main:app --workers 8 --loop uvloop
```

### 4. 前端优化

```bash
# 生产构建优化
npm run build -- --minify --sourcemap=false

# 启用 Gzip 压缩 (Nginx)
gzip on;
gzip_types text/plain text/css application/json application/javascript;
```

---

## 高可用部署

### Docker Swarm 集群

```bash
# 初始化 Swarm
docker swarm init

# 部署服务栈
docker stack deploy -c docker-compose.yml llm-gateway

# 扩展服务
docker service scale llm-gateway_backend=3
docker service scale llm-gateway_litellm=3
```

### 负载均衡

```nginx
upstream backend_cluster {
    least_conn;
    server backend1:8000;
    server backend2:8000;
    server backend3:8000;
}

upstream litellm_cluster {
    least_conn;
    server litellm1:4000;
    server litellm2:4000;
    server litellm3:4000;
}
```

---

## 总结

部署 LLM Gateway Manager 的关键步骤：

1. 准备符合要求的服务器和 Docker 环境
2. 配置环境变量和数据持久化
3. 使用反向代理（Nginx/Traefik）并启用 HTTPS
4. 实施安全加固措施
5. 配置监控、日志和备份
6. 定期维护和性能优化

遇到问题请参考故障排查章节或查看项目文档。
