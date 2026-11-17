#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SERVER_DIR="$PROJECT_ROOT/server"
APP_DIR="/opt/insulator-inspection"
MODEL_SOURCE="$PROJECT_ROOT/最终模型/yolov8n-final/best.pt"

echo "==> Installing system packages"
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip nginx

echo "==> Creating application directories"
sudo mkdir -p "$APP_DIR/models" "$APP_DIR/server/data"
sudo cp -r "$SERVER_DIR/." "$APP_DIR/server/"

if [ -f "$MODEL_SOURCE" ]; then
    sudo cp "$MODEL_SOURCE" "$APP_DIR/models/best.pt"
    echo "==> Copied primary model"
else
    echo "!! Primary model not found. Place it at $APP_DIR/models/best.pt"
fi

echo "==> Creating virtual environment"
if [ ! -d "$APP_DIR/venv" ]; then
    sudo python3 -m venv "$APP_DIR/venv"
fi
sudo "$APP_DIR/venv/bin/python" -m pip install --upgrade pip
sudo "$APP_DIR/venv/bin/python" -m pip install -r "$APP_DIR/server/requirements.txt"

echo "==> Installing systemd service"
sudo cp "$SERVER_DIR/deploy/insulator-inspection.service" /etc/systemd/system/insulator-inspection.service
sudo systemctl daemon-reload
sudo systemctl enable insulator-inspection
sudo systemctl restart insulator-inspection

echo "==> Installing Nginx configuration"
sudo cp "$SERVER_DIR/deploy/nginx.conf" /etc/nginx/sites-available/insulator-inspection
sudo ln -sf /etc/nginx/sites-available/insulator-inspection /etc/nginx/sites-enabled/insulator-inspection
sudo nginx -t
sudo systemctl reload nginx

echo "==> Done"
echo "Service: http://YOUR_SERVER_IP:8000/"
echo "Review:  http://YOUR_SERVER_IP:8001/review"
echo "Repair:  http://YOUR_SERVER_IP:8002/repair"

