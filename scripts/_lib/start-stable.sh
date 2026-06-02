TMUX_CONF=
#!/usr/bin/env bash
BASE_DIR="/home/dalidong/financial_analysis"
LOGS_DIR="$BASE_DIR/logs"

# Activate venv
cd "$BASE_DIR" || exit 1
source .venv/bin/activate

# Create tmux session
tmux new-session -d -s financial-stable -n streamlit

# Run streamlit in stable mode (no auto-reload)
tmux send-keys -t financial-stable "streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --server.runOnSave false 2>&1 | tee $LOGS_DIR/streamlit-stable.log" Enter

echo "稳定服务已启动: http://localhost:8501"
