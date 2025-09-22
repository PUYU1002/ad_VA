#!/usr/bin/env python3
"""
后端服务启动脚本
"""

import uvicorn
from main import app

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, log_level="info")
