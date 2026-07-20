#!/usr/bin/env python3
"""Local preview server for the Seren Med Lounge site.

Mimics the production .htaccess clean-URL behavior: /about serves about.html,
/services/piles-hemorrhoids-treatment serves the matching .html file.

Usage:  python3 serve.py  (then open http://localhost:8899)
"""
import http.server
import os
import socketserver

PORT = 8899


class CleanURLHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        full = super().translate_path(path)
        # prefer page.html over a same-named directory (matches Apache rewrite)
        if not full.endswith('/') and os.path.exists(full + '.html'):
            return full + '.html'
        return full

    def send_error(self, code, message=None, explain=None):
        if code == 404 and os.path.exists(os.path.join(os.getcwd(), '404.html')):
            self.send_response(404)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            with open('404.html', 'rb') as f:
                self.wfile.write(f.read())
            return
        super().send_error(code, message, explain)


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    with socketserver.ThreadingTCPServer(('', PORT), CleanURLHandler) as httpd:
        print(f'Serving Seren Med Lounge V2 at http://localhost:{PORT}')
        httpd.serve_forever()
