import json
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        print(self.headers.get("x-api-key"), body)
        answer = json.dumps({"message_id": str(uuid.uuid4())}).encode()
        self.send_response(202)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(answer)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    print("listening on http://localhost:8080")
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
