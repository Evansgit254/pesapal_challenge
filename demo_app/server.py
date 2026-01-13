import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Add parent dir to path to import rdbms_core
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rdbms_core import RDBMS

db = RDBMS("demo_app.json")

# Initialize table
try:
    db.create_table("tasks", {"id": "INTEGER", "title": "STRING", "status": "STRING"}, "id")
except:
    pass

class RequestHandler(BaseHTTPRequestHandler):
    def _send_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_OPTIONS(self):
        self._send_response({})

    def do_GET(self):
        if self.path == "/tasks":
            results = db.get_table("tasks").select()
            self._send_response(results)
        elif self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            try:
                with open(os.path.join(os.path.dirname(__file__), "index.html"), "rb") as f:
                    self.wfile.write(f.read())
            except Exception as e:
                self.wfile.write(f"Error loading index.html: {e}".encode())
        else:
            self._send_response({"error": "Not Found"}, 404)

    def do_POST(self):
        if self.path == "/tasks":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            task = json.loads(post_data)
            try:
                db.get_table("tasks").insert(task)
                db.save()
                self._send_response({"message": "Task created"})
            except Exception as e:
                self._send_response({"error": str(e)}, 400)

    def do_DELETE(self):
        if self.path.startswith("/tasks/"):
            task_id = int(self.path.split("/")[-1])
            try:
                db.get_table("tasks").delete({"id": task_id})
                db.save()
                self._send_response({"message": "Task deleted"})
            except Exception as e:
                self._send_response({"error": str(e)}, 400)

def run(server_class=HTTPServer, handler_class=RequestHandler, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting server on port {port}...")
    httpd.serve_forever()

if __name__ == "__main__":
    run()
