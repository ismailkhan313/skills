#!/usr/bin/env python3
"""Loopback-only redirector for the Chrome fallback.

  redirect_server.py ids.json [port]        (default port 8766)

GET http://127.0.0.1:<port>/go/<lecture>/<index> answers 302 to that file's Drive
download URL. Chrome is sent to the local address, so a Drive ID never has to be
typed or printed (the tool output masks IDs that look like base64). Stop it with
`pkill -f redirect_server.py` when the batch is done.
"""
import http.server, json, re, sys

IDS = json.load(open(sys.argv[1]))
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8766

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        m = re.fullmatch(r"/go/(\d+)/(\d)", self.path)
        if not m or m.group(1) not in IDS or int(m.group(2)) >= len(IDS[m.group(1)]):
            self.send_response(404); self.end_headers(); return
        fid = IDS[m.group(1)][int(m.group(2))]
        self.send_response(302)
        self.send_header("Location", f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t")
        self.end_headers()
    def log_message(self, *a):
        pass

http.server.HTTPServer(("127.0.0.1", PORT), H).serve_forever()
