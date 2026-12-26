import time
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

API_URL = "http://api:8000/health"
INTERVAL = 15
TIMEOUT = 5

lock = threading.Lock()
metrics = {
    "success": 0,
    "duration": 0.0,
    "checks_success": 0,
    "checks_failure": 0,
    "last_check": 0.0,
}

def probe_api():
    while True:
        start = time.monotonic()
        success = 0

        try:
            with urllib.request.urlopen(API_URL, timeout=TIMEOUT) as response:
                success = 1 if response.status == 200 else 0
        except Exception:
            success = 0

        duration = time.monotonic() - start

        with lock:
            metrics["success"] = success
            metrics["duration"] = duration
            metrics["last_check"] = time.time()
            if success:
                metrics["checks_success"] += 1
            else:
                metrics["checks_failure"] += 1

        time.sleep(INTERVAL)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"probe is running")
            return

        if self.path == "/metrics":
            with lock:
                data = f"""# HELP api_probe_success Whether the API health check succeeded.
# TYPE api_probe_success gauge
api_probe_success {metrics['success']}
# HELP api_probe_duration_seconds API health check duration.
# TYPE api_probe_duration_seconds gauge
api_probe_duration_seconds {metrics['duration']}
# HELP api_probe_checks_total Total API health checks.
# TYPE api_probe_checks_total counter
api_probe_checks_total{{result="success"}} {metrics['checks_success']}
api_probe_checks_total{{result="failure"}} {metrics['checks_failure']}
# HELP api_probe_last_check_timestamp_seconds Last check timestamp.
# TYPE api_probe_last_check_timestamp_seconds gauge
api_probe_last_check_timestamp_seconds {metrics['last_check']}
"""
            body = data.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_error(404)

    def log_message(self, format, *args):
        pass

threading.Thread(target=probe_api, daemon=True).start()
ThreadingHTTPServer(("0.0.0.0", 9108), Handler).serve_forever()
