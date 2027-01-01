#!/usr/bin/env python3
"""Local practice target: a toy maze-activity server (KSM-like protocol).

NOT connected to any real game service. Everything is in-memory and local.
Run:  python3 mock_server.py --mode vuln        (intentionally weak)
      python3 mock_server.py --mode hardened    (with server-side checks)
"""
import argparse, json, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

JADE_PER_WIN = 10
SOUL_JADE_PER_WIN = 2
STAMINA_REWARD = 1
MAX_STAMINA = 420
MAX_FLOOR = 60


class Game:
    def __init__(self, hardened=False):
        self.hardened = hardened
        self.lock = threading.RLock()
        self.reset()

    def reset(self):
        self.stamina = 100
        self.jade = 0
        self.soul_jade = 0
        self.floor = 1
        self.cells = {f"{x}_{y}": {"x": x, "y": y, "state": 1, "work_type": 1}
                      for x in range(6) for y in range(5)}
        self.battles = {}          # battle_id -> {x, y, used}
        self.rewards = []          # list of reward dicts waiting to be "shown"
        self.next_bid = 1

    # ---------------- helpers ----------------
    def _cell_key(self, x, y):
        return f"{x}_{y}"

    def _clear_cell(self, x, y):
        k = self._cell_key(x, y)
        c = self.cells.get(k)
        if c is not None:
            c["state"] = 3
        if all(c["state"] != 1 for c in self.cells.values()):
            self.floor += 1
            self.cells = {f"{xx}_{yy}": {"x": xx, "y": yy, "state": 1, "work_type": 1}
                          for xx in range(6) for yy in range(5)}

    def _grant(self, jade, soul_jade, stamina):
        self.jade += jade
        self.soul_jade += soul_jade
        self.stamina = min(MAX_STAMINA, self.stamina + stamina)
        if jade or soul_jade or stamina:
            self.rewards.append({"jade": jade, "soul_jade": soul_jade, "stamina": stamina})

    # ---------------- rpc ----------------
    def rpc(self, path, params):
        method = path.rsplit("/", 1)[-1]
        p = params or {}
        h = self.hardened
        with self.lock:
            if method == "ksm_maze_logic.get_map_info":
                return {"re": 0, "info": {"map": {"floor": self.floor, "map_id": self.floor,
                                                  "cells": self.cells}}}

            if method == "ksm_maze_logic.play_work_fight":
                x, y = p.get("x"), p.get("y")
                if h:
                    if not (isinstance(x, int) and isinstance(y, int) and 0 <= x < 6 and 0 <= y < 5):
                        return {"re": 1001, "err": "bad_coord"}
                    c = self.cells.get(self._cell_key(x, y))
                    if c is None or c["state"] != 1:
                        return {"re": 1002, "err": "bad_cell"}
                    if self.stamina < 1:
                        return {"re": 1003, "err": "no_stamina"}
                    self.stamina -= 1
                else:
                    # intentionally weak: no type/range/stamina/state check
                    try:
                        if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                            self.cells.setdefault(self._cell_key(x, y),
                                                  {"x": x, "y": y, "state": 1, "work_type": 1})
                    except Exception:
                        pass
                bid = self.next_bid
                self.next_bid += 1
                self.battles[bid] = {"x": x, "y": y, "used": False}
                return {"re": 0, "battle_id": bid, "battleparams": {"battle_id": bid},
                        "teaminfo": {"re": 0}}

            if method == "on_client_battle_end":
                bid = p.get("battle_id")
                if h:
                    b = self.battles.get(bid)
                    if b is None:
                        return {"re": 2001, "err": "unknown_battle"}
                    if b.get("used"):
                        return {"re": 2002, "err": "battle_already_settled"}
                    if p.get("is_win") is not True:
                        return {"re": 2003, "err": "not_a_win"}
                    b["used"] = True
                    x, y = b["x"], b["y"]
                    self._clear_cell(x, y)
                    self._grant(JADE_PER_WIN, SOUL_JADE_PER_WIN, STAMINA_REWARD)
                    return {"re": 0, "rewarded": True}
                else:
                    # intentionally weak: trusts client-supplied battle_id / damage / win flag,
                    # does not mark a battle as used, and rewards scale with client data
                    dmg = p.get("detail", {}).get("total_damage", 0)
                    try:
                        dmg_i = int(dmg)
                    except Exception:
                        dmg_i = 0
                    jade = JADE_PER_WIN + dmg_i // 100000
                    self._grant(jade, SOUL_JADE_PER_WIN, STAMINA_REWARD)
                    if isinstance(bid, int):
                        b = self.battles.get(bid)
                        if b:
                            self._clear_cell(b["x"], b["y"])
                    return {"re": 0, "rewarded": True, "jade": jade}

            if method == "ksm_maze_logic.active_trigger_event":
                x, y = p.get("x"), p.get("y")
                if h:
                    if not (isinstance(x, int) and isinstance(y, int)):
                        return {"re": 3001, "err": "bad_coord"}
                    c = self.cells.get(self._cell_key(x, y))
                    if c is None or c["state"] != 1:
                        return {"re": 3002, "err": "cell_not_ready"}
                    self._clear_cell(x, y)
                    return {"re": 0}
                else:
                    try:
                        self._clear_cell(x, y)
                    except Exception:
                        pass
                    return {"re": 0}

            if method == "query_show_reward":
                r = self.rewards
                self.rewards = []
                return {"re": 0, "rewards": r}

            if method == "dev.state":
                return {"re": 0, "floor": self.floor, "stamina": self.stamina,
                        "jade": self.jade, "soul_jade": self.soul_jade}

            return {"re": 404, "err": "unknown_method"}


class Handler(BaseHTTPRequestHandler):
    game = None

    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", "0"))
            params = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            self._send(400, {"re": 400, "err": "bad_json"})
            return
        try:
            self._send(200, self.game.rpc(self.path, params))
        except Exception as e:  # vuln mode may crash on weird input
            self._send(500, {"re": 500, "err": type(e).__name__})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("vuln", "hardened"), default="vuln")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    Handler.game = Game(hardened=(a.mode == "hardened"))
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    print("mock maze server (%s) http://127.0.0.1:%d" % (a.mode, a.port), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
