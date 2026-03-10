#!/bin/bash

# 一键部署脚本

set -e

echo "=== LLM Gateway Manager - 一键部署 ==="
echo

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ 错误: 未安装 Docker"
    echo "请访问 https://docs.docker.com/get-docker/ 安装 Docker"
    exit 1
fi

# 检查 Docker Compose
if ! command -v docker compose &> /dev/null; then
    echo "❌ 错误: 未安装 Docker Compose"
    echo "请访问 https://docs.docker.com/compose/install/ 安装 Docker Compose"
    exit 1
fi

echo "✅ Docker 环境检查通过"
echo

# 创建必要的目录
echo "📁 创建配置目录..."
mkdir -p litellm

# 创建初始配置文件（如果不存在）
if [ ! -f litellm/litellm_config.yaml ]; then
    echo "📝 创建初始 LiteLLM 配置..."
    cat > litellm/litellm_config.yaml << 'EOF'
model_list: []

general_settings:
  store_prompts_in_spend_logs: true
EOF
fi

echo "✅ 配置文件就绪"
echo

# 构建并启动服务
echo "🚀 构建并启动服务..."
docker compose up -d --build

echo
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo
echo "📊 服务状态:"
docker compose ps

echo
echo "=== 部署完成! ==="
echo
echo "访问地址:"
echo "  📱 前端管理界面: http://localhost:3001"
echo "  📚 后端 API 文档: http://localhost:8000/docs"
echo "  🌐 LiteLLM 网关:  http://localhost:4000"
echo
echo "常用命令:"
echo "  查看日志: docker compose logs -f"
echo "  停止服务: docker compose down"
echo "  重启服务: docker compose restart"
echo
