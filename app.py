from flask import Flask, jsonify, render_template
from pathlib import Path
from datetime import datetime
import re
import shutil
import os

try:
    import psutil
except ImportError:
    psutil = None

app = Flask(__name__)
PROJECT_DIR = Path(os.environ.get("LOGGUARD_HOME", Path.home() / "LogGuard"))
LOG_DIR = PROJECT_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

SEVERITIES = ("CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG")

def read_log_files(limit=500):
    """Read recent lines from known LogGuard log files; never execute log content."""
    names = ["sample.log", "logguard.log", "system.log", "error.log",
             "warning.log", "system_errors.log"]
    rows = []
    for name in names:
        path = LOG_DIR / name
        if not path.is_file():
            continue
        try:
            lines = path.read_text(errors="replace").splitlines()[-limit:]
        except OSError:
            continue
        for line in lines:
            upper = line.upper()
            level = next((s for s in SEVERITIES if re.search(rf"\b{s}\b", upper)), "INFO")
            rows.append({"source": name, "level": level, "message": line[:600]})
    return rows[-limit:][::-1]

def system_stats():
    if psutil:
        cpu = psutil.cpu_percent(interval=0.15)
        memory = psutil.virtual_memory()
        disk = shutil.disk_usage(str(PROJECT_DIR))
        return {
            "cpu": round(cpu, 1),
            "memory": round(memory.percent, 1),
            "disk": round(disk.used / disk.total * 100, 1) if disk.total else 0,
            "uptime": int(datetime.now().timestamp() - psutil.boot_time()),
            "ram_used": round(memory.used / (1024**3), 2),
            "ram_total": round(memory.total / (1024**3), 2),
        }
    disk = shutil.disk_usage(str(PROJECT_DIR))
    return {
        "cpu": None, "memory": None,
        "disk": round(disk.used / disk.total * 100, 1) if disk.total else 0,
        "uptime": None, "ram_used": None, "ram_total": None
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/overview")
def overview():
    logs = read_log_files()
    counts = {level: sum(1 for row in logs if row["level"] == level) for level in SEVERITIES}
    failed = sum(1 for row in logs if re.search(r"failed|unauthorized|denied|invalid password", row["message"], re.I))
    critical_events = counts["CRITICAL"] + counts["ERROR"]
    return jsonify({
        "stats": system_stats(),
        "counts": counts,
        "total": len(logs),
        "failed_events": failed,
        "critical_events": critical_events,
        "logs": logs[:100],
        "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "log_directory": str(LOG_DIR)
    })

if __name__ == "__main__":
    # Local development server. Keep it bound to localhost unless deliberately secured.
    app.run(host="127.0.0.1", port=5000, debug=False) 
