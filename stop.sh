#!/bin/bash

# 停止并清理所有服务

echo "=== 停止 LLM Gateway Manager ==="
echo

# 停止服务
echo "🛑 停止服务..."
docker compose down

echo
echo "✅ 服务已停止"
echo
echo "如需删除所有数据（包括数据库），请运行:"
echo "  docker compose down -v"
echo
