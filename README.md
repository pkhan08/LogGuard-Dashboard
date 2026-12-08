# LogGuard Dashboard

A local Flask + HTML/CSS/JavaScript dashboard for the Bash-based LogGuard project.

## 1. Put the dashboard beside your existing project

Extract this folder so you have:

```text
~/LogGuard/
├── logs/
│   ├── sample.log
│   ├── system.log
│   ├── error.log
│   └── ...
└── dashboard/
    ├── app.py
    ├── requirements.txt
    ├── templates/
    └── static/
```

You can also keep the extracted folder elsewhere and set `LOGGUARD_HOME` to your LogGuard project path.

## 2. Install and run on Ubuntu / WSL

```bash
sudo apt update
sudo apt install python3 python3-venv -y

cd ~/LogGuard/dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python app.py
```

Open this address in your Windows browser:

```text
http://127.0.0.1:5000
```

Stop the server with `Ctrl+C`.

## 3. If your dashboard folder is not inside ~/LogGuard

Set the location explicitly before running:

```bash
export LOGGUARD_HOME="$HOME/LogGuard"
python app.py
```

## 4. Connect your existing scripts

Run your existing collection and detection scripts before or alongside the dashboard:

```bash
~/LogGuard/run_logguard.sh
```

The dashboard reads these files when present: `sample.log`, `logguard.log`, `system.log`, `error.log`, `warning.log`, and `system_errors.log`. It refreshes every five seconds.

## Notes

- The app binds to `127.0.0.1` only; it is intended for local development.
- CPU and RAM metrics use `psutil`. If WSL does not expose a metric, the dashboard displays `N/A`.
- The log severity and security-signal counts are simple text-based estimates, not a full SIEM or verified intrusion detector.
- Chart.js is loaded from a CDN, so the chart requires an internet connection. The rest of the app is local.
- Do not expose this development server publicly without authentication, authorization, HTTPS, input/output hardening and a production WSGI server.
