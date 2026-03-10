#!/usr/bin/env python3
"""
开发服务器启动脚本 - 修复导入问题
"""
import sys
import os
from pathlib import Path

# 添加 backend 目录到 Python 路径
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# 设置环境变量
os.environ.setdefault("LITELLM_URL", "http://localhost:4000")
os.environ.setdefault("CONFIG_PATH", str(backend_dir.parent.parent / "litellm/litellm_config.yaml"))
os.environ.setdefault("DB_PATH", str(backend_dir.parent.parent / "litellm/litellm.db"))
os.environ.setdefault("CORS_ORIGINS", "http://localhost:3000,http://localhost:3001")

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", "8000"))
    
    print(f"Starting LiteLLM Management API on {host}:{port}")
    print(f"Docs: http://{host}:{port}/docs")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
