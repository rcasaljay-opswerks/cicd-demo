import threading
import urllib.request
from http.server import HTTPServer

from app import Handler, greet

#Test cases for the greet function
def test_greet():
    print("Testing greet function")
    assert greet("World") == "Hello, World!"

#Test cases for the greet function with different names
def test_greet_uses_name():
    print("Testing greet function with different names")
    assert greet("Alice") != greet("Bob")

#Test case for the /health endpoint
def test_health_endpoint():
    print("Testing /health endpoint")
    server = HTTPServer(("127.0.0.1", 0), Handler)   # port 0 = any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    body = urllib.request.urlopen(f"http://127.0.0.1:{port}/health").read()
    server.shutdown()
    assert body == b"ok"
