from http.server import BaseHTTPRequestHandler, HTTPServer

TEST = "Testing CI/CD pipeline with Jenkins and Docker"

def greet(name):
    return f"Hello, {name}! ***fail-test***"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"ok" if self.path == "/health" else greet("CI/CD").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
