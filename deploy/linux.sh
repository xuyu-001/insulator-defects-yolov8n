#!/usr/bin/env bash
# Fresh CPU deployment for Ubuntu 24.04 with systemd.
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR=/opt/insulator-inspection-release
SERVICE=insulator-inspection-release
PORT=9100
BIND=127.0.0.1
CHECK=0

die() { echo "ERROR: $*" >&2; exit 1; }
usage() {
    echo "Usage: bash deploy/linux.sh [--check] [--app-dir /opt/NAME] [--service NAME] [--port 9100] [--host 127.0.0.1|0.0.0.0]"
}
while (($#)); do
    case "$1" in
        --check) CHECK=1; shift ;;
        --app-dir|--service|--port|--host)
            (($# >= 2)) || die "Missing value for $1"
            case "$1" in
                --app-dir) APP_DIR="$2" ;;
                --service) SERVICE="$2" ;;
                --port) PORT="$2" ;;
                --host) BIND="$2" ;;
            esac
            shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) usage; die "Unknown option: $1" ;;
    esac
done

[[ "$APP_DIR" =~ ^/opt/[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$ ]] || die "Use a new /opt/NAME directory"
[[ "$SERVICE" =~ ^[a-z][a-z0-9-]{0,62}$ ]] || die "Invalid service name"
[[ "$PORT" =~ ^[1-9][0-9]{0,4}$ ]] || die "Invalid port"
((PORT >= 1024 && PORT <= 65535)) || die "Port must be 1024..65535"
[[ "$BIND" == 127.0.0.1 || "$BIND" == 0.0.0.0 ]] || die "Unsupported bind address"
[[ -r /etc/os-release ]] || die "Linux OS information unavailable"
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 ]] || die "Supported target: Ubuntu 24.04"
command -v python3 >/dev/null || die "Install Python 3.12 first"
python3 -c 'import sys; assert sys.version_info[:2] == (3,12), "Python 3.12 required"'
command -v systemctl >/dev/null || die "systemd is required"
[[ -d /run/systemd/system ]] || die "systemd must be running"
command -v ss >/dev/null || die "Install iproute2 first"
[[ ! -e "$APP_DIR" && ! -L "$APP_DIR" ]] || die "Installation path already exists: $APP_DIR"
[[ ! -e "/etc/systemd/system/$SERVICE.service" && ! -L "/etc/systemd/system/$SERVICE.service" ]] || die "Service unit already exists"
[[ "$(systemctl show "$SERVICE.service" --property=LoadState --value)" == not-found ]] || die "Service is already registered"
[[ -z "$(ss -H -ltn "sport = :$PORT")" ]] || die "TCP port $PORT is in use"
[[ -r "$ROOT/server/app/main.py" && -r "$ROOT/server/requirements.txt" && -r "$ROOT/SHA256SUMS" ]] || die "Extract the full release first"
for model in primary.pt rescue.pt insulator_defect_yolov8n.pt; do
    [[ -s "$ROOT/models/$model" ]] || die "Missing model: $model"
done
(cd "$ROOT" && sha256sum --check SHA256SUMS) || die "Model checksums do not match"
echo "Preflight passed: $APP_DIR / $SERVICE / $BIND:$PORT"
if ((CHECK)); then exit 0; fi
((EUID == 0)) || die "Run installation with sudo; --check can run without sudo"

trap 'echo "Installation stopped. Inspect the new path and journal before retrying: $APP_DIR / $SERVICE" >&2' ERR
apt-get update
apt-get install -y python3-venv python3-pip libgl1 libglib2.0-0 curl
if ! id insulator-web >/dev/null 2>&1; then
    useradd --system --user-group --home-dir /nonexistent --shell /usr/sbin/nologin insulator-web
fi
[[ "$(id -u insulator-web)" != 0 ]] || die "Service account cannot be root"
install -d -m 755 "$APP_DIR" "$APP_DIR/server" "$APP_DIR/models"
cp -a "$ROOT/server/app" "$APP_DIR/server/app"
install -m 644 "$ROOT/server/requirements.txt" "$APP_DIR/server/requirements.txt"
install -m 644 "$ROOT/models/"*.pt "$APP_DIR/models/"
install -d -o insulator-web -g "$(id -gn insulator-web)" -m 750 "$APP_DIR/data"
python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/python" -m pip install --upgrade pip
# Avoid downloading CUDA dependencies for this CPU deployment.
"$APP_DIR/venv/bin/python" -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
"$APP_DIR/venv/bin/python" -m pip install -r "$APP_DIR/server/requirements.txt"
"$APP_DIR/venv/bin/python" -m pip check
"$APP_DIR/venv/bin/python" -m pip freeze > "$APP_DIR/requirements-installed.txt"

cat > "$APP_DIR/service.env" <<EOF
MODEL_PATH=$APP_DIR/models/primary.pt
RESCUE_MODEL_PATH=$APP_DIR/models/rescue.pt
DEFECT_MODEL_PATH=$APP_DIR/models/insulator_defect_yolov8n.pt
DATA_DIR=$APP_DIR/data
DATABASE_URL=sqlite:///$APP_DIR/data/insulator.db
DEVICE=cpu
IMGSZ=640
CONF_THRESHOLD=0.35
IOU_THRESHOLD=0.45
DEFECT_CONF_THRESHOLD=0.30
INSULATOR_DISPLAY_THRESHOLD=0.80
DEFECT_DISPLAY_THRESHOLD=0.65
MAX_UPLOAD_MB=200
CORS_ORIGINS=*
YOLO_CONFIG_DIR=$APP_DIR/data/.ultralytics
OMP_NUM_THREADS=1
EOF
chmod 600 "$APP_DIR/service.env"
cat > "/etc/systemd/system/$SERVICE.service" <<EOF
[Unit]
Description=Insulator Inspection Release
After=network.target

[Service]
Type=simple
User=insulator-web
Group=$(id -gn insulator-web)
WorkingDirectory=$APP_DIR/server
EnvironmentFile=$APP_DIR/service.env
ExecStart=$APP_DIR/venv/bin/python -m uvicorn app.main:app --host $BIND --port $PORT --workers 1
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ProtectHome=true
UMask=0027

[Install]
WantedBy=multi-user.target
EOF
systemd-analyze verify "/etc/systemd/system/$SERVICE.service"
systemctl daemon-reload
systemctl enable --now "$SERVICE.service"
healthy=0
for attempt in {1..30}; do
    if curl -fsS "http://127.0.0.1:$PORT/health" >/dev/null; then healthy=1; break; fi
    sleep 2
done
((healthy)) || { journalctl -u "$SERVICE.service" -n 40 --no-pager; die "Health check failed"; }
echo "Installed: $SERVICE; health: http://127.0.0.1:$PORT/health"
echo "Pages: / (upload), /review, /repair; data: $APP_DIR/data"
echo "For public access configure your reverse proxy or use --host 0.0.0.0 and open the selected TCP port."
