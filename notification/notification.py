"""Send a build notification to a webhook.

Also hosts a webhook receiver that accepts POST requests.

Usage:
    python notification.py failed
    python notification.py recovered
    python notification.py serve      # listen on PORT (default 8000)

Environment variables:
    WEBHOOK_URL    webhook endpoint (required for failed/recovered)
    PORT           port for "serve" (default 8000)
    JOB_NAME       Jenkins job name
    BUILD_NUMBER   Jenkins build number
    BUILD_URL      Jenkins build URL (used by the "failed" message)

Like the original `curl ... || true`, this never fails the build: any error
is printed and the script still exits 0.
"""
import json
import os
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer


def build_message(event, job_name, build_number, build_url):
    if event == "recovered":
        return f"RECOVERED: {job_name} #{build_number}"
    if event == "failed":
        return f"FAILED: {job_name} #{build_number} - {build_url}"
    raise ValueError(f"unknown event: {event!r} (use 'failed' or 'recovered')")


def send(webhook_url, text):
    request = urllib.request.Request(
        webhook_url,
        data=json.dumps({"text": text}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.status


class WebhookHandler(BaseHTTPRequestHandler):
    """Accepts POST with a JSON body such as {"text": "..."}."""

    def _reply(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            text = data["text"]
        except (ValueError, KeyError, TypeError):
            self._reply(400, {"error": 'expected JSON like {"text": "..."}'})
            return
        print(f"Notification received: {text}", flush=True)
        self._reply(200, {"status": "received"})

    def do_GET(self):
        if self.path == "/health":
            self._reply(200, {"status": "ok"})
        else:
            self._reply(405, {"error": "use POST"})


def serve(port):
    print(f"Listening for notifications on port {port}", flush=True)
    HTTPServer(("0.0.0.0", port), WebhookHandler).serve_forever()


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 0

    if argv[1] == "serve":
        serve(int(os.environ.get("PORT", "8000")))
        return 0

    webhook_url = os.environ.get("WEBHOOK_URL")
    if not webhook_url:
        print("WEBHOOK_URL is not set; skipping notification")
        return 0

    try:
        text = build_message(
            argv[1],
            os.environ.get("JOB_NAME", "unknown-job"),
            os.environ.get("BUILD_NUMBER", "?"),
            os.environ.get("BUILD_URL", ""),
        )
        status = send(webhook_url, text)
        print(f"Notification sent ({status}): {text}")
    except Exception as exc:  # equivalent of `|| true`
        print(f"Notification failed: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
