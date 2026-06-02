#!/usr/bin/env bash
# Stop all tmux sessions for financial analyzer

sessions=("financial-stable" "financial-dev")

for session in "${sessions[@]}"; do
    if tmux has-session -t "$session" 2>/dev/null; then
        tmux kill-session -t "$session" 2>/dev/null
        echo "已停止: $session"
    fi
done

echo "全部服务已停止"
