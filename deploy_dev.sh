#!/bin/bash

# LLM Gateway Manager - 开发模式一键部署脚本

set -e

PROJECT_ROOT="/Users/quxiaopang/个人文件/代码/多端转发"
cd "$PROJECT_ROOT"

echo "=== LLM Gateway Manager - 开发模式部署 ==="
echo

# 颜色输出
GREEN='\033[0.32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 1. 安装 Python 依赖
echo -e "${GREEN}[1/5] 安装后端依赖...${NC}"
if ! command -v pip &> /dev/null; then
    echo -e "${RED}错误: 未找到 pip，请先安装 Python 3.11+${NC}"
    exit 1
fi

pip install -q -r requirements.txt
echo -e "${GREEN}✓ 后端依赖安装完成${NC}"
echo

# 2. 安装前端依赖
echo -e "${GREEN}[2/5] 安装前端依赖...${NC}"
if ! command -v bun &> /dev/null; then
    echo -e "${RED}错误: 未找到 bun，请先安装: curl -fsSL https://bun.sh/install | bash${NC}"
    exit 1
fi

cd src/frontend
bun install > /dev/null 2>&1
cd "$PROJECT_ROOT"
echo -e "${GREEN}✓ 前端依赖安装完成${NC}"
echo

# 3. 安装并启动 LiteLLM
echo -e "${GREEN}[3/5] 启动 LiteLLM...${NC}"

# 检查 LiteLLM 是否已安装
if ! pip show litellm &> /dev/null; then
    echo "安装 LiteLLM..."
    pip install -q litellm
fi

# 检查端口 4000 是否被占用
if lsof -Pi :4000 -sTCP:LISTEN -t >/dev/null ; then
    echo -e "${YELLOW}⚠ 端口 4000 已被占用，跳过 LiteLLM 启动${NC}"
else
    nohup litellm --config litellm/litellm_config.yaml --port 4000 > /tmp/litellm.log 2>&1 &
    LITELLM_PID=$!
    echo "LiteLLM PID: $LITELLM_PID"
    sleep 2

    if ps -p $LITELLM_PID > /dev/null; then
        echo -e "${GREEN}✓ LiteLLM 启动成功 (PID: $LITELLM_PID)${NC}"
    else
        echo -e "${RED}✗ LiteLLM 启动失败，查看日志: tail /tmp/litellm.log${NC}"
    fi
fi
echo

# 4. 启动后端 API
echo -e "${GREEN}[4/5] 启动后端 API...${NC}"

if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    echo -e "${YELLOW}⚠ 端口 8000 已被占用，跳过后端启动${NC}"
else
    cd src/backend
    export PYTHONPATH="$PROJECT_ROOT/src/backend"
    nohup uvicorn main:app --host 0.0.0.0 --port 8000 --reload > /tmp/backend.log 2>&1 &
    BACKEND_PID=$!
    echo "Backend PID: $BACKEND_PID"
    sleep 2

    if ps -p $BACKEND_PID > /dev/null; then
        echo -e "${GREEN}✓ 后端 API 启动成功 (PID: $BACKEND_PID)${NC}"
    else
        echo -e "${RED}✗ 后端启动失败，查看日志: tail /tmp/backend.log${NC}"
    fi

    cd "$PROJECT_ROOT"
fi
echo

# 5. 启动前端
echo -e "${GREEN}[5/5] 启动前端界面...${NC}"

if lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null ; then
    echo -e "${YELLOW}⚠ 端口 3000 已被占用，跳过前端启动${NC}"
else
    cd src/frontend
    nohup bun run dev > /tmp/frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo "Frontend PID: $FRONTEND_PID"
    sleep 3

    if ps -p $FRONTEND_PID > /dev/null; then
        echo -e "${GREEN}✓ 前端界面启动成功 (PID: $FRONTEND_PID)${NC}"
    else
        echo -e "${RED}✗ 前端启动失败，查看日志: tail /tmp/frontend.log${NC}"
    fi

    cd "$PROJECT_ROOT"
fi
echo

# 完成
echo -e "${GREEN}=== 部署完成！===${NC}"
echo
echo "访问地址："
echo -e "  前端管理界面: ${GREEN}http://localhost:3000${NC}"
echo -e "  后端 API 文档: ${GREEN}http://localhost:8000/docs${NC}"
echo -e "  LiteLLM 网关:  ${GREEN}http://localhost:4000${NC}"
echo
echo "查看日志："
echo "  tail -f /tmp/litellm.log"
echo "  tail -f /tmp/backend.log"
echo "  tail -f /tmp/frontend.log"
echo
echo "停止服务："
echo "  kill $LITELLM_PID $BACKEND_PID $FRONTEND_PID"
echo "  或运行: ./scripts/stop.sh"
echo

# 保存 PID 到文件
echo "$LITELLM_PID" > /tmp/litellm.pid
echo "$BACKEND_PID" > /tmp/backend.pid
echo "$FRONTEND_PID" > /tmp/frontend.pid

echo -e "${YELLOW}提示: 按 Ctrl+C 不会停止后台服务，请使用上述命令手动停止${NC}"
