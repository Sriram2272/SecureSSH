#!/bin/bash

cd "$(dirname "$0")/.."

echo "========================================"
echo "SecureSSH Demo - Starting Services"
echo "========================================"
echo ""

trap 'kill 0' SIGINT

echo "Starting Flask backend on port 5000..."
python3 webui/app.py &
FLASK_PID=$!

sleep 2

echo "Starting SSH demo server on port 2222..."
python3 sshd_demo/server.py &
SSH_PID=$!

echo ""
echo "========================================"
echo "Services Running:"
echo "  Flask Backend: http://localhost:5000 (PID: $FLASK_PID)"
echo "  SSH Server: port 2222 (PID: $SSH_PID)"
echo "========================================"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

wait
