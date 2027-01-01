#!/usr/bin/env python3
"""在临时 build 里使用仓库计划的副本做端到端离线验收。"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

GEN = Path(__file__).with_name("gen_items.py").resolve()
BUILD = GEN.parents[3] / "build"
POOL, PLAN = "suit_equips_plan.json", "cbg_plan.json"
WEAR, SINGLE = "keboss_equips.json", "keboss_team_plan.json"


def test(d):
    for key in (PLAN, POOL):
        shutil.copyfile(BUILD / key, d / key)
    (d / WEAR).write_text('{"heroes":{}}')
    orig = json.loads((d / PLAN).read_bytes())
    items = json.loads((d / POOL).read_bytes())["items"]
    rows, heroes = [], []
    for i in (596, 583, 372, 369, 597):
        uid = f"{i:024x}"
        rows.append([uid, i, orig["names"][str(i)], 40, 6, 1])
        heroes.append(dict(uid=uid, heroId=i, main=[6, 9, 8], suits=["招财猫", 300052],
                           rolls={"6": 3, "7": 2, "8": 3, "1": 1}))
    rows.extend([["extra", 596, rows[0][2], 1, 2, 0], ["fodder", 412, "达摩", 1, 2, 0]])
    report = dict(roster=dict(n=len(rows), heroes=rows),
                  suitnames=dict(pairs=[["300010", "招财猫"], ["300052", "荒骷髅"]]))
    (d / "report.json").write_text(json.dumps(report))
    spec = dict(name="试算·五人队", group="测试", yys=15, heroes=heroes)
    heroes[1]["suits"] = [300052, 300010] * 3
    heroes[1]["rolls"] = [{"5": 6, "3": 2, "10": 1}] * 6

    def call(*args, status=0):
        (d / "input.json").write_text(json.dumps(spec))
        cmd = [sys.executable, "-I", str(GEN), "--build", str(d)]
        if "--rollback" not in args:
            cmd.extend(["input.json", "--report", "report.json"])
        r = subprocess.run(cmd + list(args), cwd=d, text=True, capture_output=True)
        assert r.returncode == status, (args, r.stdout, r.stderr)
        return r.stdout + r.stderr

    def snap():
        return {k: (d / k).read_bytes() for k in (POOL, PLAN, WEAR, SINGLE) if (d / k).exists()}

    before = snap()
    listed = json.loads(call("--list"))
    assert len(listed) == 5 and len(listed["596"]) == 2
    assert "仅演练" in call() and snap() == before
    for key, bad in [("main", [6, 1, 9]), ("main", [6, 1, 10]),
                     ("rolls", {"5": 7, "3": 2}), ("rolls", {"6": 6, "7": 2}),
                     ("uid", "missing"), ("suits", ["未知", 300052])]:
        old = heroes[0][key]
        heroes[0][key] = bad
        call("--write", "bad", status=2)
        heroes[0][key] = old
    spec["yys"] = 999
    assert "提示" in call("--write", "bad", status=1)
    spec["yys"] = 15
    assert not (d / "bad").exists() and snap() == before
    print("PASS 名册去重、演练、非法槽位/段数/个体/套装、严格校验失败零写入")
    out = call("--write", "one")
    assert "结构错误 0，提示 0" in out
    after = snap()
    full = json.loads((d / "one" / PLAN).read_bytes())
    pool, wear, single = (json.loads(after[k]) for k in (POOL, WEAR, SINGLE))
    assert after[PLAN] == before[PLAN] and full["teams"][:-1] == orig["teams"]
    assert single["teams"] == full["teams"][-1:] and full["assign"] == orig["assign"]
    assert len(single["equips"]) == 30 and pool["items"][:-30] == items
    assert full["equips"] == {**orig["equips"], **single["equips"]}
    for i, rec in enumerate(pool["items"][-30:]):
        uid, suit, slot, idx, val, vals = rec
        assert slot == i % 6 + 1 and len(uid) == 24 and len(vals) == 11
        assert single["equips"][uid] == [suit, slot, 6, 15, idx, val, vals]
        assert uid == wear["heroes"][rows[i // 6][0]][i % 6]
        assert uid == full["teams"][-1]["equips"][i // 6][i % 6]
    assert pool["items"][-29][1:] == [300010, 2, 6, 57, [0,.03,0,0,0,0,9,.06,.12,0,0]]
    assert pool["items"][-24][-1] == [0,0,0,.06,0,.18,0,0,0,0,.04]
    print("PASS 五人新增 30 件、四文件逐位一致、原队与默认穿戴不变；结构错误 0，提示 0")
    call("--base", "one/cbg_plan.json", "--write", "two", status=2)
    call("--base", "one/cbg_plan.json", "--write", "two", "--replace")
    second = json.loads((d / "two" / PLAN).read_bytes())
    assert len(second["teams"]) == len(full["teams"]) and second["teams"][-1] != full["teams"][-1]
    call("--rollback", "one", status=2)
    call("--rollback", "two")
    assert snap() == after
    call("--rollback", "one")
    assert snap() == before
    print("PASS 重名保护、原队换装、回滚冲突检测及两次逐字节恢复")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(tmp))
