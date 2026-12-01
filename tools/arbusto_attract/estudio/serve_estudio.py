"""serve_estudio.py - serves web/ without cache and saves screenshots posted by the study lab.
Run:  python tools/arbusto_attract/estudio/serve_estudio.py 8780
Open: http://localhost:8780/arbusto-lab-estudio/?grown=1&yaw=-8&hud=0     (window.__shot('name') saves docs/arbusto-attract/estudio/name.png)
"""
import http.server, functools, sys, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / 'docs/arbusto-attract/estudio'
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, must-revalidate'); self.send_header('Expires', '0'); super().end_headers()
    def do_POST(self):
        m = re.fullmatch(r'/shot/([A-Za-z0-9_\-]+)\.png', self.path)
        if not m: self.send_error(404); return
        data = self.rfile.read(int(self.headers['Content-Length']))
        OUT.mkdir(parents=True, exist_ok=True); (OUT / (m.group(1) + '.png')).write_bytes(data)
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), functools.partial(H, directory=str(ROOT / 'web'))).serve_forever()
