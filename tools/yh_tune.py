#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""阴阳师御魂 —— 现场调属性工具（改库存里已有御魂的副属性/主属性）

用法:
  python3 tools/yh_tune.py dump                  # 拉取库存清单
  python3 tools/yh_tune.py list [--suit 隐念] [--slot 1] [--limit 40]
  python3 tools/yh_tune.py show <uid>
  python3 tools/yh_tune.py set <uid> 速=2 暴=5 爆=3   # 把该件的副属性改成这样（没提到的保留）
  python3 tools/yh_tune.py main <uid> 速                  # 改2号位主属性（这个要你自己确认合法）
"""
import json, os, subprocess, sys, time

D = "62B356DC-D473-5003-89B1-1C2033E3E17F"
B = "dev.yuhuncheck.crit95.k75g29kcwr"
S = "Library/Application Support/LocalTrialRestore"
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".tune_cache")
os.makedirs(CACHE, exist_ok=True)

def _sub(args):
    return subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def put(local, remote):
    return _sub(["xcrun", "devicectl", "device", "copy", "to", "-d", D,
                 "--domain-type", "appDataContainer", "--domain-identifier", B,
                 "--user", "mobile", "--source", local, "--destination", f"{S}/{remote}"]).returncode

def get(remote, local):
    return _sub(["xcrun", "devicectl", "device", "copy", "from", "-d", D,
                 "--domain-type", "appDataContainer", "--domain-identifier", B,
                 "--user", "mobile", "--source", f"{S}/{remote}", "--destination", local]).returncode

def read_text(remote):
    p = os.path.join(CACHE, "tmp_get")
    if get(remote, p) != 0:
        return None
    try:
        with open(p, encoding="utf-8") as fh:
            return fh.read()
    except Exception:
        return None

def stage(funcs, wait=25):
    prev = read_text("stage_out.json")
    payload = os.path.join(CACHE, "stage_local.json")
    with open(payload, "w", encoding="utf-8") as fh:
        json.dump({"funcs": list(funcs), "t": time.time_ns()}, fh)
    put(payload, "stage.json")
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(1.0)
        cur = read_text("stage_out.json")
        if cur and cur != prev:
            try:
                return json.loads(cur)
            except Exception:
                pass
    return None

# ---- attr 名映射 ----
CN2KEY = {
    "攻%": "attackAdditionRate", "攻击%": "attackAdditionRate",
    "攻": "attackAdditionVal", "固定攻": "attackAdditionVal",
    "生%": "maxHpAdditionRate", "生": "maxHpAdditionVal",
    "防%": "defenseAdditionRate", "防": "defenseAdditionVal",
    "速": "speedAdditionVal", "速度": "speedAdditionVal",
    "暴": "critRateAdditionVal", "暴击": "critRateAdditionVal",
    "爆": "critPowerAdditionVal", "爆伤": "critPowerAdditionVal",
    "命": "debuffEnhance", "命中": "debuffEnhance",
    "抗": "debuffResist", "抵抗": "debuffResist",
}
KEY2CN = {
    "attackAdditionRate": "攻%", "attackAdditionVal": "攻",
    "maxHpAdditionRate": "生%", "maxHpAdditionVal": "生",
    "defenseAdditionRate": "防%", "defenseAdditionVal": "防",
    "speedAdditionVal": "速", "critRateAdditionVal": "暴",
    "critPowerAdditionVal": "爆", "debuffEnhance": "命", "debuffResist": "抗",
}
RIDX = {1: {0: 0}, 2: {1: 0, 5: 1, 3: 2, 6: 3}, 3: {4: 1},
        4: {1: 0, 5: 1, 3: 2, 9: 3, 10: 4}, 5: {2: 2},
        6: {1: 0, 5: 1, 3: 2, 8: 3, 7: 4}}
ATTRS = ["attackAdditionVal", "attackAdditionRate", "maxHpAdditionVal", "maxHpAdditionRate",
         "defenseAdditionVal", "defenseAdditionRate", "speedAdditionVal", "critRateAdditionVal",
         "critPowerAdditionVal", "debuffEnhance", "debuffResist"]

def load_suits():
    p = os.path.join(CACHE, "suits.json")
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}

def save_suits(d):
    with open(os.path.join(CACHE, "suits.json"), "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False)

def load_items():
    p = os.path.join(CACHE, "items.json")
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return None

def main_attr_name(slot, ridx):
    inv = {v: k for k, v in RIDX.get(int(slot), {}).items()}
    ai = inv.get(int(ridx), None)
    if ai is None:
        return "?"
    return KEY2CN.get(ATTRS[ai], ATTRS[ai])

def fmt_item(it):
    uid, suit, slot, ridx, mval, ra, qua, lvl = it
    subs = " ".join(f"{KEY2CN.get(k, k)}{int(v)}" for k, v in ra)
    return f"{uid}  {load_suits().get(str(suit), suit)}  {slot}号  主:{main_attr_name(slot,ridx)}={mval:g}  副:{subs}  {lvl}级"

def cmd_dump(args):
    r = stage(["_tune_list", "_suit_names"])
    if not r or "tune_list" not in r:
        print("没拿到结果（tick 停了？先重启游戏）:", r); return 1
    tmp = os.path.join(CACHE, "tune_list.json")
    if get("tune_list.json", tmp) != 0:
        print("拿清单失败"); return 1
    with open(tmp, encoding="utf-8") as fh:
        items = json.load(fh)
    with open(os.path.join(CACHE, "items.json"), "w", encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False)
    sn = (r.get("suitnames") or {}).get("pairs") or []
    save_suits({str(a): b for a, b in sn})
    print(f"items {len(items)}  suits {len(sn)}")
    return 0

def cmd_list(args):
    items = load_items()
    if items is None:
        cmd_dump(args); items = load_items() or []
    suits = load_suits()
    suit_f = args.suit
    n = 0
    for it in items:
        if args.slot and int(it[2]) != int(args.slot):
            continue
        if suit_f and suit_f not in suits.get(str(it[1]), str(it[1])):
            continue
        print(fmt_item(it)); n += 1
        if n >= (args.limit or 40):
            break
    print("shown", n)

def cmd_show(args):
    items = load_items() or cmd_dump(args) or []
    for it in items:
        if it[0] == args.uid:
            print(fmt_item(it)); return
    print("no such uid")

def cmd_set(args):
    items = load_items()
    if items is None:
        cmd_dump(args); items = load_items() or []
    it = next((x for x in items if x[0] == args.uid), None)
    if it is None:
        print("no such uid"); return 1
    cur = {k: float(v) for k, v in it[5]}
    for kv in args.kv:
        k, v = kv.split("=", 1)
        k = CN2KEY.get(k, k)
        cur[k] = float(v)
    ops = [{"uid": args.uid, "sub": cur}]
    run_ops(ops)

def cmd_main(args):
    # 改主属性：按 slot 的合法位置表
    items = load_items()
    if items is None:
        cmd_dump(args); items = load_items() or []
    it = next((x for x in items if x[0] == args.uid), None)
    if it is None:
        print("no such uid"); return 1
    slot = int(it[2])
    want = CN2KEY.get(args.attr, args.attr)
    pos = None
    for ai, p in RIDX.get(slot, {}).items():
        if ATTRS[ai] == want:
            pos = p; break
    if pos is None:
        print(f"slot {slot} 不能有主属性 {args.attr}")
        return 1
    DEFAULT_MAIN = {
        (1, "attackAdditionVal"): 486.0, (3, "defenseAdditionVal"): 104.0, (5, "maxHpAdditionVal"): 2052.0,
        (2, "attackAdditionRate"): 0.55, (2, "defenseAdditionRate"): 0.55, (2, "maxHpAdditionRate"): 0.55,
        (2, "speedAdditionVal"): 57.0,
        (4, "attackAdditionRate"): 0.55, (4, "defenseAdditionRate"): 0.55, (4, "maxHpAdditionRate"): 0.55,
        (4, "debuffEnhance"): 0.55, (4, "debuffResist"): 0.55,
        (6, "attackAdditionRate"): 0.55, (6, "defenseAdditionRate"): 0.55, (6, "maxHpAdditionRate"): 0.55,
        (6, "critPowerAdditionVal"): 0.89, (6, "critRateAdditionVal"): 0.55,
    }
    val = DEFAULT_MAIN.get((slot, want))
    for kv in (args.kv or []):
        if kv.startswith("val="):
            val = float(kv.split("=", 1)[1])
    if val is None:
        print("不知道该主属性的默认值，请用 val= 指定"); return 1
    subs = {k for k, _ in it[5]}
    if want in subs:
        print(f"注意: 副属性里已有 {KEY2CN.get(want, want)}，主副同属性可能不合法")
    run_ops([{"uid": args.uid, "main": {"rindex": pos, "val": val}}])
    print("main ->", want, "val", val)


def cmd_panel(args):
    tgt = os.path.join(CACHE, "tune_target_local.json")
    with open(tgt, "w", encoding="utf-8") as fh:
        json.dump({"heroId": int(args.heroId)}, fh)
    if put(tgt, "tune_target.json") != 0:
        print("推 tune_target 失败"); return 1
    r = stage(["_tune_panel"])
    if not r or "panel" not in r:
        print("no result (tick?)", r); return 1
    print(json.dumps(r["panel"], ensure_ascii=False))

def run_ops(ops):
    payload = os.path.join(CACHE, "tune_cmd_local.json")
    with open(payload, "w", encoding="utf-8") as fh:
        json.dump({"id": time.time_ns(), "ops": ops}, fh)
    if put(payload, "tune_cmd.json") != 0:
        print("推 tune_cmd 失败"); return 1
    r = stage(["_tune_apply"])
    print(json.dumps(r, ensure_ascii=False)[:800])
    return 0

def cli():
    import argparse
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd")
    p = sp.add_parser("dump"); p.set_defaults(f=cmd_dump)
    p = sp.add_parser("list"); p.add_argument("--suit"); p.add_argument("--slot", type=int); p.add_argument("--limit", type=int); p.set_defaults(f=cmd_list)
    p = sp.add_parser("show"); p.add_argument("uid"); p.set_defaults(f=cmd_show)
    p = sp.add_parser("set"); p.add_argument("uid"); p.add_argument("kv", nargs="+"); p.set_defaults(f=cmd_set)
    p = sp.add_parser("main"); p.add_argument("uid"); p.add_argument("attr"); p.add_argument("kv", nargs="*"); p.set_defaults(f=cmd_main)
    p = sp.add_parser("panel"); p.add_argument("heroId"); p.set_defaults(f=cmd_panel)
    a = ap.parse_args()
    if not a.cmd:
        ap.print_help(); return
    a.f(a)

if __name__ == "__main__":
    cli()
