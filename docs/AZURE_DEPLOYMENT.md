# Azure deployment

## Topology

The hosted system uses an Ubuntu Azure VM. Nginx is the public HTTPS entry point. The Python application listens privately on port 8765 and OpenTripPlanner listens privately on port 8766. systemd starts and restarts the services.

## Deployment assets

- `deploy/azure/bootstrap.sh` installs and configures the runtime
- `deploy/azure/upload-runtime.ps1` uploads generated database, graph, and OTP runtime files
- `deploy/azure/bengaluru-app.service` runs the Python application
- `deploy/azure/bengaluru-otp.service` runs OpenTripPlanner
- `deploy/azure/nginx.conf` configures the public gateway
- `deploy/azure/verify.sh` checks service health

## Health checks

On the VM:

```bash
sudo systemctl status bengaluru-otp bengaluru-app nginx
sudo journalctl -u bengaluru-otp -u bengaluru-app -n 100 --no-pager
/opt/bengaluru-transit/deploy/azure/verify.sh
```

The public service also exposes `GET /api/ready`. It returns HTTP 200 only when the SQLite database exists and OpenTripPlanner responds. Azure or an external monitor can use this endpoint to distinguish a running process from a ready transit service. Gemini is optional and therefore does not make readiness fail.

The Gemini key belongs in the host secret file, not in Git:

```text
/etc/bengaluru-transit.env
```

The application service selects BMTC 2.0 live tracking with
`BMTC_LIVE_PROVIDER=bmtc2`. After updating the code, reload the service unit and
restart the application so the current live socket provider is active.

## Cost control

Use **Stop** in the Azure portal and wait for **Stopped (deallocated)** when the VM is not needed. The disk and public IP can still create small charges. Never commit API keys, databases, logs, or downloaded runtime artifacts.
