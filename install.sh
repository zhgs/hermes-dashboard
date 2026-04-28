#!/bin/bash

set -e

echo "========================================"
echo "  Hermes Dashboard - 依赖安装脚本"
echo "========================================"
echo ""

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"

echo "📦 安装后端依赖..."
cd "$BACKEND_DIR"

if [ ! -d "venv" ]; then
    echo "🔧 创建Python虚拟环境..."
    python3 -m venv venv
fi

echo "🔧 激活虚拟环境并安装依赖..."
source venv/bin/activate
pip install -r requirements.txt

echo ""
echo "📦 安装前端依赖..."
cd "$FRONTEND_DIR"
npm install

echo ""
echo "========================================"
echo "  ✅ 依赖安装完成!"
echo "========================================"
echo ""
echo "运行 ./start.sh 启动服务"
