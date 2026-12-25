"""A stop button on your phone. The arm waits when the phone goes quiet."""

import hmac
import json
import secrets
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width">
<title>ChoreArm</title><style>
body{font:18px system-ui,sans-serif;margin:0;padding:20px;background:#f6f4ee;color:#1d2a2a;text-align:center}
button{width:100%;height:50vh;font-size:44px;font-weight:700;border:0;border-radius:24px;background:#c42b2b;color:#fff}
button:disabled{background:#6d6d69}p{min-height:3em}</style>
<h1>TITLE</h1><p id=s role=status>Connecting…</p><button id=b>STOP</button>
<p>The arm moves only while this page is open and your screen is on.</p>
<script>
const s=document.getElementById('s'),b=document.getElementById('b'),k=location.hash.slice(1);let want=false;
const go=async p=>{const r=await fetch(p,{method:'POST',headers:{'X-Key':k},signal:AbortSignal.timeout(1500)});if(!r.ok)throw 0;return r.json()};
function show(j){s.textContent=j.stopped?'Stopped: '+j.why+'. The arm is holding still.':'Working';b.disabled=j.stopped;if(j.stopped)want=false}
b.onclick=async()=>{want=true;s.textContent='Stopping…';while(want){try{show(await go('/stop'))}catch(e){s.textContent='Can’t reach the arm. Still trying. Cut its power to be sure.'}await new Promise(r=>setTimeout(r,200))}};
setInterval(async()=>{if(document.hidden||want)return;try{show(await go('/here'))}catch(e){if(!want)s.textContent='Not connected. The arm should be waiting.'}},400);
if(navigator.wakeLock)navigator.wakeLock.request('screen').catch(()=>{});
</script></html>"""


def address():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class StopPage:
    def __init__(self, port, title, limit=1.5):
        self.stopped = False
        self.say = ""
        self.limit = limit
        self.seen = None
        self.key = key = secrets.token_urlsafe(9)
        page = self

        class Handler(BaseHTTPRequestHandler):
            timeout = 5

            def answer(self, code, body, kind="application/json"):
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path != "/":
                    return self.answer(404, b"{}")
                self.answer(200, PAGE.replace("TITLE", title).encode(), "text/html; charset=utf-8")

            def do_POST(self):
                if not hmac.compare_digest(self.headers.get("X-Key", "").encode(), key.encode()):
                    return self.answer(403, b"{}")
                if self.path == "/stop":
                    page.stopped = True
                elif self.path != "/here":
                    return self.answer(404, b"{}")
                page.seen = time.monotonic()
                why = page.say or ("you pressed Stop" if page.stopped else "")
                self.answer(200, json.dumps({"stopped": bool(why), "why": why}).encode())

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        self.url = f"http://{address()}:{self.port}/#{key}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def quiet(self):
        return self.seen is None or time.monotonic() - self.seen > self.limit

    def close(self):
        self.server.shutdown()
        self.server.server_close()
