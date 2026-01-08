"""Simple HTTP server for serving the frontend."""

import http.server
import socketserver
import os
from pathlib import Path

PORT = 9000
FRONTEND_DIR = Path(__file__).parent / "frontend"

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom HTTP request handler."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def end_headers(self):
        """Add CORS headers to all responses."""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        if self.path.endswith('.html'):
            self.send_header('Content-Type', 'text/html; charset=utf-8')
        super().end_headers()

    def do_GET(self):
        """Handle GET requests."""
        # Serve index.html for root path
        if self.path == '/':
            self.path = '/index.html'
        return super().do_GET()

    def guess_type(self, path):
        """Guess the type of a file."""
        mimetype = super().guess_type(path)
        if path.endswith('.html'):
            return 'text/html'
        return mimetype

    def log_message(self, format, *args):
        """Custom logging."""
        print(f"[{self.log_date_time_string()}] {format % args}")


def run_server():
    """Run the frontend server."""
    os.chdir(FRONTEND_DIR)
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"\n{'='*70}")
        print(f"  Frontend Server Running")
        print(f"{'='*70}\n")
        print(f"  URL: http://localhost:{PORT}")
        print(f"  Directory: {FRONTEND_DIR}")
        print(f"\n  Backend API: http://localhost:5000")
        print(f"  CORS: Enabled\n")
        print(f"  Press Ctrl+C to stop the server\n")
        print(f"{'='*70}\n")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")


if __name__ == "__main__":
    run_server()
