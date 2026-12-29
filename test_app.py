import threading
import urllib.request
from http.server import HTTPServer

from app import Handler, greet


def test_greet():
    assert greet("World") == "Hello, World!"


def test_greet_uses_name():
    assert greet("CI") != greet("CD")


def test_greet_empty_name():
    assert greet("") == "Hello, !"


def test_health_endpoint():
    server = HTTPServer(("127.0.0.1", 0), Handler)   # port 0 = any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    body = urllib.request.urlopen(f"http://127.0.0.1:{port}/health").read()
    server.shutdown()
    assert body == b"ok"
