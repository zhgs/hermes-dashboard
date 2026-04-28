#!/bin/bash

set -e

echo "========================================"
echo "  Hermes Dashboard - 启动脚本"
echo "========================================"
echo ""

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
HERMES_DIR="$HOME/.hermes"

echo "📁 项目目录: $PROJECT_DIR"
echo "📁 Hermes目录: $HERMES_DIR"
echo ""

mkdir -p "$HERMES_DIR"
mkdir -p "$HERMES_DIR/sessions"
mkdir -p "$HERMES_DIR/skills"
mkdir -p "$HERMES_DIR/logs"
mkdir -p "$HERMES_DIR/backups"

CONFIG_FILE="$HERMES_DIR/config.yaml"
if [ ! -f "$CONFIG_FILE" ]; then
    echo "📝 创建默认配置文件..."
    cat > "$CONFIG_FILE" << 'EOF'
# Hermes 主配置文件
version: "1.0"

models:
  default: "gpt-4"
  list:
    - name: "gpt-3.5-turbo"
      provider: "openai"
    - name: "gpt-4"
      provider: "openai"
    - name: "claude-3-opus"
      provider: "anthropic"

skills:
  enabled: true
  auto_load: true

logs:
  level: "INFO"
  max_size: "10MB"
  backup_count: 7
EOF
fi

echo ""
echo "📦 检查后端依赖..."
cd "$BACKEND_DIR"

if [ ! -d "venv" ]; then
    echo "🔧 创建Python虚拟环境..."
    python3 -m venv venv
fi

echo "🔧 激活虚拟环境并安装依赖..."
source venv/bin/activate
pip install -q -r requirements.txt

echo ""
echo "📦 检查前端依赖..."
cd "$FRONTEND_DIR"

if [ ! -d "node_modules" ]; then
    echo "🔧 安装前端依赖..."
    npm install
fi

echo ""
echo "🚀 启动服务..."
echo ""

BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
    echo ""
    echo "🛑 正在停止服务..."
    if [ -n "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ -n "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    echo "✅ 服务已停止"
    exit 0
}

trap cleanup SIGINT SIGTERM

echo "🔧 启动后端服务 (端口 8080)..."
cd "$BACKEND_DIR"
source venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload &
BACKEND_PID=$!

sleep 2

echo "🎨 启动前端服务 (端口 5173)..."
cd "$FRONTEND_DIR"
npm run dev &
FRONTEND_PID=$!

sleep 3

echo ""
echo "========================================"
echo "  ✅ Hermes Dashboard 已启动成功!"
echo "========================================"
echo ""
echo "📍 访问地址:"
echo "   前端页面: http://localhost:5173"
echo "   API文档:  http://localhost:8080/docs"
echo ""
echo "📁 Hermes目录: $HERMES_DIR"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

wait
