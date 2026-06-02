#!/usr/bin/env bash
# _utils.sh - 共享工具函数

# ANSI colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Base paths
BASE_DIR="/home/dalidong/financial_analysis"
DEV_DIR="/home/dalidong/financial_analysis-dev"
LOGS_DIR="$BASE_DIR/logs"

# Color output helpers
cinfo() { echo -e "${BLUE}ℹ${NC} $1"; }
cok() { echo -e "${GREEN}✓${NC} $1"; }
cwarn() { echo -e "${YELLOW}⚠${NC} $1"; }
cerr() { echo -e "${RED}✗${NC} $1"; }

# Check if tmux session exists
session_exists() {
    tmux has-session -t "$1" 2>/dev/null
}

# Check if port is occupied
port_occupied() {
    ss -tlnp 2>/dev/null | grep -q ":$1 " || netstat -tlnp 2>/dev/null | grep -q ":$1 "
}

# Get streamlit PID by tmux session
get_streamlit_pid() {
    local session="$1"
    if session_exists "$session"; then
        tmux list-panes -t "$session" -F "#{pane_pid}" 2>/dev/null | head -1
    fi
}

# Get CPU and memory info for a PID
get_process_stats() {
    local pid="$1"
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
        ps -p "$pid" -o pcpu,pmem --no-headers 2>/dev/null | awk '{print $1"%", $2"%"}'
    else
        echo "- -"
    fi
}
