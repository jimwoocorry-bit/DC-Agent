#!/bin/bash
# Hermes WebUI 启动脚本

cd /Users/dianchi/DC-Agent/hermes-webui

export HERMES_WEBUI_STATE_DIR=/Users/dianchi/DC-Agent/hermes-webui-state
export HERMES_HOME=/Users/dianchi/DC-Agent/hermes-config
export PYTHONPATH=/Users/dianchi/.hermes/hermes-agent

echo "🚀 启动 Hermes WebUI..."
echo "📍 状态目录：$HERMES_WEBUI_STATE_DIR"
echo "🏠 Hermes 配置：$HERMES_HOME"
echo "🌐 访问地址：http://localhost:8787"
echo ""

/Users/dianchi/.hermes/hermes-agent/venv/bin/python server.py
