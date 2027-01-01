#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地网页版御魂调属性：python3 tools/yh_tune_server.py  然后开 http://127.0.0.1:8787"""
import json, os, sys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yh_tune as T

ITEMS = os.path.join(T.CACHE, "items.json")
SUITS = os.path.join(T.CACHE, "suits.json")

def _read(p, d=None):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return d

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/index"):
            p = os.path.join(HERE, "tune_ui.html")
            try:
                with open(p, "rb") as fh:
                    self._send(200, fh.read(), "text/html; charset=utf-8")
            except Exception:
                self._send(404, "no ui")
            return
        if self.path.startswith("/api/items"):
            self._send(200, {"items": _read(ITEMS, []), "suits": _read(SUITS, {})})
            return
        self._send(404, {})

    def do_POST(self):
        ln = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(ln) if ln else b"{}"
        try:
            req = json.loads(raw or b"{}")
        except Exception:
            req = {}
        try:
            if self.path == "/api/dump":
                n = T.cmd_dump(None)
                self._send(200, {"ok": True, "items": _read(ITEMS, [])})
                return
            if self.path == "/api/set":
                uid = req.get("uid")
                sub = req.get("sub") or {}
                ops = [{"uid": uid, "sub": sub}]
                r = T.stage(["_tune_apply"]) if False else None
                # inline run_ops so we get result back
                payload = os.path.join(T.CACHE, "tune_cmd_local.json")
                import time
                with open(payload, "w", encoding="utf-8") as fh:
                    json.dump({"id": time.time_ns(), "ops": ops}, fh)
                if T.put(payload, "tune_cmd.json") != 0:
                    self._send(200, {"ok": False, "msg": "push failed"}); return
                res = T.stage(["_tune_apply"])
                self._send(200, {"ok": True, "tune": res})
                return
            if self.path == "/api/panel":
                hid = req.get("heroId")
                tgt = os.path.join(T.CACHE, "tune_target_local.json")
                with open(tgt, "w", encoding="utf-8") as fh:
                    json.dump({"heroId": int(hid)}, fh)
                if T.put(tgt, "tune_target.json") != 0:
                    self._send(200, {"ok": False, "msg": "push failed"}); return
                r = T.stage(["_tune_panel"])
                self._send(200, {"ok": True, "panel": (r or {}).get("panel")})
                return
            self._send(404, {})
        except Exception as e:
            self._send(500, {"ok": False, "msg": type(e).__name__ + ":" + str(e)[:120]})

def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8787
    print(f"http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()

if __name__ == "__main__":
    main()
