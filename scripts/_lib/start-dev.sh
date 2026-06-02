#!/usr/bin/env bash
DEV_DIR="/home/dalidong/financial_analysis-dev"
LOGS_DIR="$DEV_DIR/logs"

# Create dev logs dir if not exists
mkdir -p "$LOGS_DIR"

# Activate venv
cd "$DEV_DIR" || exit 1
source "${DEV_DIR}/../financial_analysis/.venv/bin/activate"

# Create tmux session
tmux new-session -d -s financial-dev -n streamlit

# Run streamlit in dev mode (auto-reload on file change)
tmux send-keys -t financial-dev "streamlit run app.py --server.port 8502 --server.address 0.0.0.0 --server.runOnSave true 2>&1 | tee $LOGS_DIR/streamlit-dev.log" Enter

echo "开发预览已启动: http://localhost:8502 (自动刷新已启用)"
