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


def _load_global_headers():
    out, block = [], None
    try:
        for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_headers')):
            if not line.strip() or line.lstrip().startswith('#'):
                continue
            if not line.startswith((' ', '\t')):
                block = line.strip()
            elif block == '/*' and ':' in line:
                k, v = line.strip().split(':', 1)
                out.append((k.strip(), v.strip()))
    except OSError:
        pass
    return out


GLOBAL_HEADERS = _load_global_headers()


class CleanURLHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        full = super().translate_path(path)
        # prefer page.html over a same-named directory (matches Apache rewrite)
        if not full.endswith('/') and os.path.exists(full + '.html'):
            return full + '.html'
        return full

    def end_headers(self):
        # local preview only: never cache, so edits show up on a normal reload
        self.send_header('Cache-Control', 'no-store, must-revalidate')
        # apply the same site-wide security headers Netlify will send (from _headers, "/*" block)
        for name, value in GLOBAL_HEADERS:
            if name.lower() == 'strict-transport-security':
                continue
            if name.lower() == 'content-security-policy':
                value = value.replace('; upgrade-insecure-requests', '')  # localhost is plain http
            self.send_header(name, value)
        super().end_headers()

    def send_error(self, code, message=None, explain=None):
        if code == 404 and os.path.exists(os.path.join(os.getcwd(), '404.html')):
            self.send_response(404)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            with open('404.html', 'rb') as f:
                self.wfile.write(f.read())
            return
        super().send_error(code, message, explain)


socketserver.ThreadingTCPServer.allow_reuse_address = True

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    with socketserver.ThreadingTCPServer(('', PORT), CleanURLHandler) as httpd:
        print(f'Serving Seren Med Lounge V2 at http://localhost:{PORT}')
        httpd.serve_forever()
