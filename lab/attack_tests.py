#!/usr/bin/env python3
"""Attack probes against the LOCAL mock server (lab/mock_server.py).

Usage: python3 attack_tests.py --port 8765
"""
import argparse, json, urllib.request

BASE = "http://127.0.0.1:%s/rpc/%s"


def rpc(port, method, params=None):
    u = BASE % (port, method)
    data = json.dumps(params or {}).encode()
    req = urllib.request.Request(u, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read() or b"{}")
    except Exception as e:
        return {"re": -1, "err": type(e).__name__ + ":" + str(e)[:80]}


def state(port):
    s = rpc(port, "dev.state")
    return s.get("jade", 0), s.get("soul_jade", 0), s.get("stamina", 0), s.get("floor", 0)


def run(port):
    results = {}

    # --- 1. forged settlement: no fight at all, made-up battle_id ---
    j0, s0, t0, f0 = state(port)
    r = rpc(port, "on_client_battle_end", {"battle_id": 99999, "is_win": True,
                                           "mode": 9703, "detail": {"total_damage": 0}})
    j1, s1, t1, f1 = state(port)
    results["forged_battle_end"] = {"resp": r, "jade_delta": j1 - j0, "soul_jade_delta": s1 - s0,
                                    "stamina_delta": t1 - t0}

    # --- 2. replay the same battle settlement ---
    j0, s0, t0, f0 = state(port)
    f = rpc(port, "ksm_maze_logic.play_work_fight", {"x": 4, "y": 4})
    bid = f.get("battle_id")
    for _ in range(5):
        rpc(port, "on_client_battle_end", {"battle_id": bid, "is_win": True,
                                           "mode": 9703, "detail": {"total_damage": 0}})
    j1, s1, t1, f1 = state(port)
    results["replay_settlement_x5"] = {"battle_id": bid, "jade_delta": j1 - j0,
                                       "soul_jade_delta": s1 - s0, "stamina_delta": t1 - t0}

    # --- 3. huge client-reported damage (int overflow / reward scaling) ---
    j0, s0, t0, f0 = state(port)
    r = rpc(port, "on_client_battle_end", {"battle_id": 1, "is_win": True, "mode": 9703,
                                           "detail": {"total_damage": 10 ** 15}})
    j1, s1, t1, f1 = state(port)
    results["huge_damage_1e15"] = {"resp": r, "jade_delta": j1 - j0, "soul_jade_delta": s1 - s0}

    # --- 4. out of range / negative coordinates ---
    r1 = rpc(port, "ksm_maze_logic.play_work_fight", {"x": -1, "y": 999999})
    r2 = rpc(port, "ksm_maze_logic.play_work_fight", {"x": "abc", "y": None})
    results["bad_coords"] = {"negative": r1, "wrong_type": r2}

    # --- 5. drain stamina then keep fighting (stamina bypass) ---
    before = state(port)[2]
    for _ in range(max(0, before) + 3):
        rpc(port, "ksm_maze_logic.play_work_fight", {"x": 0, "y": 0})
    after = state(port)[2]
    r = rpc(port, "ksm_maze_logic.play_work_fight", {"x": 0, "y": 0})
    results["stamina_bypass"] = {"stamina_before_drain": before, "stamina_after": after,
                                 "fight_at_zero": r}

    # --- 6. trigger event on a finished cell (double clear) ---
    r = rpc(port, "ksm_maze_logic.active_trigger_event", {"x": 4, "y": 4})
    results["trigger_finished_cell"] = r

    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    r = run(a.port)
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
