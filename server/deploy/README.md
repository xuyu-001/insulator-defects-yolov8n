# Small-server deployment

On a fresh Ubuntu 22.04/24.04 server:

```bash
cd /path/to/yolov8
bash server/deploy/install.sh
```

The script installs:

- Python 3 and Nginx
- a single FastAPI process managed by systemd
- four external ports through Nginx

Ports:

- 8000 upload
- 8001 review
- 8002 repair

The demo/tracking page remains available at `/demo` on any of the three ports.
Only 8000-8002 need to be open in the cloud firewall. The FastAPI process listens only on 127.0.0.1.

If the optional defect model is available, place it at:

```text
/opt/insulator-inspection/models/insulator_defect_rtdetr_r18.pt
```

