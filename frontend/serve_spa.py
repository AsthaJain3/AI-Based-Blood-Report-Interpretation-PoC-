import http.server
import socketserver
import os
import sys

PORT = 3005
DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")

class SinglePageAppHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_GET(self):
        # Serve index.html for any path that doesn't map to a file (SPA routing)
        path = self.translate_path(self.path)
        if not os.path.exists(path) or os.path.isdir(path):
            self.path = '/'
        super().do_GET()

if __name__ == "__main__":
    # Ensure dist exists
    if not os.path.exists(DIRECTORY):
        print(f"Error: '{DIRECTORY}' directory not found. Did you run 'npm run build'?")
        sys.exit(1)

    print(f"Starting Frontend Server on port {PORT}...")
    print(f"Serving SPA from {DIRECTORY}")
    
    # Force IPv4 binding explicitly
    address = ("0.0.0.0", PORT)
    with socketserver.TCPServer(address, SinglePageAppHandler) as httpd:
        print(f"Frontend running at http://0.0.0.0:{PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping server.")
            httpd.shutdown()
