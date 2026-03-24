#!/usr/bin/env python3
import http.server
import socketserver
import os

PORT = 8080

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'''
            <!DOCTYPE html>
            <html>
            <head><title>Test Server</title></head>
            <body>
                <h1>Simple Test Server Working!</h1>
                <p>If you can see this, basic HTTP connectivity is working.</p>
                <p>Time: <script>document.write(new Date())</script></p>
            </body>
            </html>
            ''')
        else:
            super().do_GET()

with socketserver.TCPServer(("127.0.0.1", PORT), MyHTTPRequestHandler) as httpd:
    print(f"Server running at http://127.0.0.1:{PORT}/")
    httpd.serve_forever()