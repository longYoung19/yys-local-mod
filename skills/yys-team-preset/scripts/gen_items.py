#!/usr/bin/env python3
"""用实际名册和套装表生成一队新御魂；默认只演练，不连接设备。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
CHECKER = ROOT / "docs/presets/check_presets.py"
POOL, WEAR, SINGLE, PLAN = ("suit_equips_plan.json", "keboss_equips.json",
                            "keboss_team_plan.json", "cbg_plan.json")
OUTPUTS = (POOL, WEAR, SINGLE)
FIXED = {1: (0, 486), 3: (4, 104), 5: (2, 2052)}
LEGAL = {2: {1, 5, 3, 6}, 4: {1, 5, 3, 9, 10}, 6: {1, 5, 3, 8, 7}}
# 与 build/persist_cbg.py 的 _CAPS 同序，百分比以小数保存。
STEP = (27, .03, 114, .03, 5, .03, 3, .03, .04, .04, .04)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def load(path):
    return json.loads(path.read_bytes())


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False) + "\n").encode()


def roster(report):
    data = report["roster"]
    rows = data["heroes"]
    require(rows and len(rows) == data["n"] and not data.get("e"), "名册缺失或不完整")
    owned = {}
    for uid, hid, name, level, star, awake in rows:
        if hid not in (412, 413, 411):
            owned.setdefault(hid, {})[uid] = [name, level, star, awake]
    return owned


def suit_ids(suits, pairs):
    require(isinstance(suits, list) and len(suits) in (2, 6), "suits 需 4+2 简写或逐位六项")
    result = []
    for key in suits:
        ids = {int(sid) for sid, label in pairs if key and str(key) in (str(sid), label)}
        require(len(ids) == 1, f"套装 {key!r} 缺失或重名，请核实 equip_suit")
        result.append(ids.pop())
    return result if len(result) == 6 else [result[0]] * 4 + [result[1]] * 2


def attributes(slot, main, rolls):
    if slot in FIXED:
        idx, value = FIXED[slot]
    else:
        idx = main[slot // 2 - 1]
        require(type(idx) is int and idx in LEGAL[slot], f"{slot} 号位非法主属性 {idx}")
        value = {6: 57, 8: .89}.get(idx, .55)
    require(isinstance(rolls, dict), f"{slot} 号位副属性须为对象")
    vals = [0] * 11
    for key, n in rolls.items():
        require(key in {str(i) for i in range(len(STEP))}, f"{slot} 号位未知段值 {key}")
        require(type(n) is int and 1 <= n <= 6, f"{slot} 号位单条须为 1–6 段")
        vals[int(key)] = round(STEP[int(key)] * n, 6)
    require(len(rolls) <= 4 and sum(rolls.values()) == 9, f"{slot} 号位须至多四条、共 9 段")
    return idx, value, vals


def generate(spec, report, pool, plan, replace):
    owned = roster(report)
    require("yys" in plan and "assign" in plan, "--base 应为完整 cbg_plan，不能用单队包")
    heroes = spec["heroes"]
    require(isinstance(heroes, list) and 1 <= len(heroes) <= 6, "每队 1–6 人")
    ids = [h["heroId"] for h in heroes]
    team = {k: spec[k] for k in ("name", "group", "yys")}
    require(all(isinstance(team[k], str) and team[k].strip() for k in ("name", "group")),
            "队名和分组不能为空")
    team.update(heroIds=ids, equips=[], hunling=spec.get("hunling", ""), shss_id=spec.get("shss_id"))
    same = [t for t in plan["teams"] if t["name"] == team["name"]]
    if replace:
        require(len(same) == 1 and same[0]["group"] == team["group"] and same[0]["heroIds"] == ids,
                "换装须唯一同名且分组、成员顺序完全一致")
        old = same[0]
        old.update(team)
        team = old
    else:
        require(not same, "队名已存在；重配原队请核对后使用 --replace")
        plan["teams"].append(team)

    labels = {(t["name"] + "-" + plan["names"].get(str(i), str(i)))[:20]
              for t in plan["teams"] if t is not team for i in t["heroIds"]}
    used = set(plan["equips"]) | {row[0] for row in pool["items"]}
    wear = {"heroes": {}, "names": {}}
    single = {"teams": [team], "equips": {}, "names": {}}
    for hero in heroes:
        hid, hu = hero["heroId"], hero["uid"]
        require(type(hid) is int and hu and hu in owned.get(hid, {}), f"名册无对应个体 {hid}/{hu}")
        require(hu not in wear["heroes"], "重复个体 UID")
        if len(owned[hid]) > 1:
            print(f"注意：{hid} 有多个个体，应用前核对 _byhid 首个 UID 是否为 {hu}", file=sys.stderr)
        name = owned[hid][hu][0]
        require(name and name != "?" and plan["names"].get(str(hid), name) == name,
                f"核对 {hid} 的名册与计划名称")
        label = (team["name"] + "-" + name)[:20]
        _k = 2
        while label in labels:
            label = (team["name"] + "-" + name + str(_k))[:20]
            _k += 1
        labels.add(label)
        plan["names"][str(hid)] = single["names"][str(hid)] = wear["names"][hu] = name
        if "need_ids" in plan and hid not in plan["need_ids"]:
            plan["need_ids"].append(hid)
        suits = suit_ids(hero["suits"], report["suitnames"]["pairs"])
        main = hero["main"]
        require(isinstance(main, list) and len(main) == 3, "main 依次填 2、4、6 号主属性")
        rolls = hero["rolls"]
        if isinstance(rolls, dict):
            rolls = [rolls] * 6
        require(isinstance(rolls, list) and len(rolls) == 6, "rolls 需一个对象或逐位六个对象")
        row = wear["heroes"][hu] = []
        team["equips"].append(row)
        for slot, suit in enumerate(suits, 1):
            idx, value, vals = attributes(slot, main, rolls[slot - 1])
            uid = secrets.token_hex(12)
            while uid in used:
                uid = secrets.token_hex(12)
            used.add(uid)
            row.append(uid)
            pool["items"].append([uid, suit, slot, idx, value, vals])
            item = [suit, slot, 6, 15, idx, value, vals]
            plan["equips"][uid] = single["equips"][uid] = item
    return {POOL: pool, WEAR: wear, SINGLE: single, PLAN: plan}


def check(directory, pool, name):
    subprocess.run([sys.executable, "-I", str(CHECKER), str(directory / PLAN),
                    "--team", name, "--strict", "--pool", str(pool)], check=True)


def read_current(build):
    files = {}
    for key in OUTPUTS:
        path = build / key
        require(not path.is_symlink(), f"请先确认符号链接目标：{path}")
        files[key] = path.read_bytes() if path.exists() else None
    return files


def digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def put(path, data):
    if data is None:
        if path.exists():
            path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    os.replace(tmp.name, path)


def restore(build, run):
    hashes = load(run / "hashes.json")
    current = read_current(build)
    original = {}
    for k in OUTPUTS:
        old, new = hashes[k]
        original[k] = (run / "before" / k).read_bytes() if old else None
        require(digest(original[k]) == old, f"备份损坏：{k}")
        require(digest(current[k]) in (old, new), f"后续修改冲突，先对差异：{k}")
    for k in OUTPUTS:
        if current[k] != original[k]:
            put(build / k, original[k])
    require(read_current(build) == original, "回滚复读失败")
    print("已恢复生成前三个目标文件的内容及存在状态；保留运行目录。")


def publish(build, run, before, base, files, name):
    run.mkdir()
    backup = run / "before"
    backup.mkdir()
    (backup / PLAN).write_bytes(base)
    for k, data in before.items():
        if data is not None:
            (backup / k).write_bytes(data)
    (run / PLAN).write_bytes(files[PLAN])
    hashes = {k: [digest(before[k]), digest(files[k])] for k in OUTPUTS}
    (run / "hashes.json").write_bytes(encode(hashes))
    require(read_current(build) == before, "生成期间目标有变化，未发布")
    try:
        for k in OUTPUTS:
            put(build / k, files[k])
        require(all(data == files[k] for k, data in read_current(build).items()), "复读不一致")
        check(run, build / POOL, name)
    except BaseException:
        restore(build, run)
        raise
    print("已写入", run / PLAN, *(build / k for k in OUTPUTS), sep="\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec", type=Path, nargs="?")
    p.add_argument("--report", type=Path, help="含 roster、suitnames 的 stage_out.json")
    p.add_argument("--build", type=Path, default=ROOT / "build")
    p.add_argument("--base", type=Path, help="最新完整计划；默认 BUILD/cbg_plan.json")
    p.add_argument("--replace", action="store_true", help="仅更换唯一匹配队伍的装备")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="按 heroId 汇总名册")
    mode.add_argument("--write", metavar="RUN", help="写入 BUILD 和新建的 BUILD/RUN")
    mode.add_argument("--rollback", metavar="RUN", help="按 BUILD/RUN 的备份回滚")
    args = p.parse_args()
    build = args.build.resolve()
    if args.write is not None or args.rollback is not None:
        label = args.write if args.write is not None else args.rollback
        require(label not in ("", ".", "..") and Path(label).name == label, "RUN 须为单级新目录名")
        run = build / label
        require(not run.is_symlink(), "RUN 不能是符号链接")
        if args.rollback is not None:
            return restore(build, run)
        require(not run.exists(), f"运行目录已存在：{run}")
    if not args.report:
        p.error("需要 --report")
    report = load(args.report)
    if args.list:
        print(json.dumps(roster(report), ensure_ascii=False, indent=2))
        return
    if not args.spec:
        p.error("需要 spec")
    spec = load(args.spec)
    before = read_current(build)
    base = (args.base or build / PLAN).read_bytes()
    docs = generate(spec, report, json.loads(before[POOL]), json.loads(base), args.replace)
    files = {k: encode(v) for k, v in docs.items()}
    with tempfile.TemporaryDirectory() as temp:
        scratch = Path(temp)
        for k, data in files.items():
            (scratch / k).write_bytes(data)
            require(load(scratch / k) == docs[k], f"序列化不一致：{k}")
        check(scratch, scratch / POOL, spec["name"])
    if args.write:
        publish(build, run, before, base, files, spec["name"])
    else:
        print("仅演练，未写入；正式生成会重新分配 UID。")
    print(json.dumps(docs[WEAR], ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
    except (ValueError, OSError, KeyError, TypeError, AttributeError, IndexError) as exc:
        print(f"生成/回滚失败：{exc}", file=sys.stderr)
        sys.exit(2)
