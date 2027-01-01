import os, sys, json, time

_SUPDIR = None

def _swap13(report):
    g = sys.modules.get("Globals")
    p = getattr(g, "player1", None)
    roster = getattr(p, "heroes", None)
    allh = getattr(p, "allHeroes", None)
    hd = sys.modules.get("com.HeroData")
    cls = getattr(hd, "HeroData", None)
    out = {}
    if not isinstance(roster, dict) or cls is None:
        report["swap13"] = {"bad_env": True}
        return
    cand = []
    for uid, h in list(roster.items()):
        try:
            if int(getattr(h, "heroId", 0)) == 241:
                cand.append(uid)
        except Exception:
            pass
    targets = [(601, "思金神"), (594, "梦引蝴蝶精"), (364, "阿修罗"), (379, "不见岳")]
    made = {}
    i = 0
    for hid, nm in targets:
        exists = False
        for h in roster.values():
            try:
                if int(getattr(h, "heroId", 0)) == hid:
                    exists = True; break
            except Exception:
                pass
        if exists:
            made[nm] = "exists"; continue
        if i >= len(cand):
            made[nm] = "no_cand"; continue
        uid = cand[i]; i += 1
        obj = cls({"heroUid": uid, "heroId": hid}, p)
        try:
            tpl = obj.getHeroTemplate()
            sk = tpl.get("skill") if hasattr(tpl, "get") else None
            ids = []
            for x in (sk or ()):
                try:
                    xi = int(x)
                except Exception:
                    continue
                if xi > 0 and xi not in ids:
                    ids.append(xi)
            if ids:
                obj.skillList = [[x, 5] for x in ids]
                obj.selectSkills = list(ids)
        except Exception:
            pass
        for a, v in (("_level", 40), ("_star", 6), ("_awake", 1)):
            try:
                setattr(obj, a, v)
            except Exception:
                pass
        roster[uid] = obj
        if isinstance(allh, dict):
            allh[uid] = obj
        d = {"uid": uid, "skills": str(getattr(obj, "skillList", None))}
        try:
            helper = obj.getAwakeBattleAttr()
            d["base"] = {k: str(getattr(helper, k, None)) for k in
                ("_baseAttack", "_baseDefense", "_baseMaxHp", "_baseSpeed", "_baseCritRate", "_baseCritPower")}
        except Exception as e:
            d["her"] = type(e).__name__
        made[nm] = d
    h = roster.get("13df312f118b8cf37a76614e")
    if h is not None:
        try:
            sl = getattr(h, "skillList", None)
            if isinstance(sl, list):
                h.skillList = [[it[0], 5] if isinstance(it, (list, tuple)) and len(it) >= 2 else it for it in sl]
            made["雪技能"] = str(h.skillList)
        except Exception:
            pass
    report["swap13"] = made


def _final13(report):
    import copy, random
    g = sys.modules.get("Globals")
    if getattr(g, "_MOD_F13_DONE", False):
        report["final13"] = getattr(g, "_MOD_F13_OUT", {})
        return
    p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    inv = getattr(p, "inventory", None)
    CR, CP, AT, SP = "critRateAdditionVal", "critPowerAdditionVal", "attackAdditionRate", "speedAdditionVal"
    HR, DF = "maxHpAdditionRate", "defenseAdditionRate"
    def by_hid(hid):
        for uid, h in heroes.items():
            try:
                if int(getattr(h, "heroId", 0)) == hid:
                    return uid, h
            except Exception:
                pass
        return None, None
    out = {}
    if "13df312f118b8cf37a76614e" not in heroes:
        report["final13"] = {"no_snow": True}; return
    ids = {}
    for hid in (601, 594, 364, 379):
        uid, h = by_hid(hid)
        if uid is None:
            report["final13"] = {"missing_hid": hid}; return
        ids[hid] = uid
    snow = "13df312f118b8cf37a76614e"
    specs = {
        "雪御前": (snow, [300055]*4 + [300077]*2, [0,0,1,0,2,4],
                 [(CR,1.0)]*5 + [(CR,0.6667)] + [(SP,1.0)]*6 + [(SP,0.3333)] + [(AT,1.0)]*23 + [(CP,1.0)]*18),
        "阿修罗": (ids[364], [300083]*4 + [300052]*2, [0,0,1,0,2,4],
                 [(CR,1.0)]*6 + [(CR,0.6667)] + [(SP,1.0)]*4 + [(SP,0.6667)] + [(AT,1.0)]*16 + [(CP,1.0)]*26),
        "思金神": (ids[601], [300022]*4 + [300077]*2, [0,0,1,0,2,0],
                 [(AT,1.0)]*52 + [(CP,1.0)]*2),
        "梦引蝴蝶精": (ids[594], [300019]*4 + [300002,300003], [0,2,1,2,2,4],
                   [(CR,1.0)]*12 + [(CR,0.3333)] + [(HR,1.0)]*41),
        "不见岳": (ids[379], [300101]*6, [0,1,1,1,2,1], [(DF,1.0)]*54),
    }
    tmpl = {}
    for k, v in inv.items():
        try:
            eid = str(getattr(v, "_equipId", ""))
        except Exception:
            continue
        if eid in ("110006","120006","130006","140006","150006","160006") and eid not in tmpl:
            tmpl[eid] = k
    order = ["雪御前","阿修罗","梦引蝴蝶精","不见岳","思金神"]
    new_uids = []
    for nm in order:
        uid, suits, ridx, rolls = specs[nm]
        h = heroes.get(uid)
        eids = []
        for si in range(6):
            t = inv.get(tmpl.get(["110006","120006","130006","140006","150006","160006"][si]))
            if t is None: continue
            ne = copy.copy(t)
            nuid = "%024x" % random.getrandbits(96)
            ne._uid = nuid; ne._equipId = [110006,120006,130006,140006,150006,160006][si]
            ne._suitId = suits[si]; ne._qua = 6; ne._base_rindex = ridx[si]; ne._baseAttrRate = 1.0
            ne._exp = 0; ne._strongLevel = 0; ne._inHero = True; ne._lock = False; ne._garbage = False
            part = rolls[si*9:(si+1)*9]
            ne._rattr = [[a, r] for a, r in part]
            sums = {}
            for a, r in part: sums[a] = sums.get(a, 0.0) + r
            ne._randAttrRates = sums
            for a in ("_attrDict","_randomAttrDict","_baseAttrDict","_init_dict"):
                try: setattr(ne, a, None)
                except Exception: pass
            ne._lazy_initialized = False
            try: ne.setStrongLevel(15)
            except Exception: pass
            for a in ("_attrDict","_randomAttrDict","_baseAttrDict","_init_dict"):
                try: setattr(ne, a, None)
                except Exception: pass
            ne._lazy_initialized = False
            inv[nuid] = ne; eids.append(nuid)
        h._equips = eids
        new_uids.append(uid)
        try:
            hlp = h.getAwakeBattleAttr()
            out[nm] = {"crit": str(round((getattr(hlp,"_baseCritRate",0) or 0)+(getattr(hlp,"_critRateAdditionVal",0) or 0),4)),
                       "cp": str(getattr(hlp,"_critPowerAdditionVal",None)),
                       "atkRate": str(getattr(hlp,"_attackAdditionRate",None)),
                       "spdAdd": str(getattr(hlp,"_speedAdditionVal",None)),
                       "defRate": str(getattr(hlp,"_defenseAdditionRate",None))}
        except Exception as e:
            out[nm] = "her:"+type(e).__name__
    # 契灵
    hl = getattr(p, "hunling_logic", None) or {}
    souls = hl.get("souls") or {}
    src = souls.get("c8ac851774899487c0475cc3")
    zhnv = "%024x" % random.getrandbits(96)
    if isinstance(src, dict):
        s2 = dict(src)
        s2.update({"uid": zhnv, "id": 104, "star": 6, "lv": 20, "exp": 0, "time": int(time.time()), "marks": [22,22,22]})
        souls[zhnv] = s2
        yy = hl.get("yys_hunling") or {}
        yy["13"] = zhnv
        hl["yys_hunling"] = yy
        out["zhnv"] = zhnv
    # 队伍
    info = getattr(p, "prefab_info", None) or {}
    teams = info.get("prefab_teams"); groups = info.get("prefab_team_groups"); gl = info.get("prefab_team_group_list") or []
    if isinstance(teams, dict) and isinstance(groups, dict) and gl:
        nuid = "%024x" % random.getrandbits(96)
        teams[nuid] = {"hero_list": new_uids, "yys_id": "509f5bd423ccd218b3419003", "yys_ai_skill": 0,
                       "name": "魂十三队", "shss": "", "hunling_id": zhnv, "hero_num": 5,
                       "hero_ai_skills": [0], "last_use_time": 0}
        groups[gl[0]]["team_list"].append(nuid)
        out["team"] = nuid
    # 御魂方案
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic"); m = sys.modules.get("module.equip.EquipPrefabPanel")
        if dl is not None and m is not None:
            drawer = dl.get_drawer_field("equipDrawer"); names = dl.get_drawer_field("equipDrawerName")
            for i, uid in enumerate(new_uids):
                h = heroes.get(uid)
                drawer.append(list(getattr(h,"_equips",[]) or [])[:6]); names.append("魂13_"+order[i])
                m.addYusheEquip(uid, i, len(drawer)-1)
            m.saveYushe()
            out["yushe"] = "ok"
        else:
            out["yushe"] = "modules_not_loaded"
    except Exception as e:
        out["yushe"] = type(e).__name__
    g._MOD_F13_OUT = out; g._MOD_F13_DONE = True
    report["final13"] = out


def _sikin_down(report):
    g = sys.modules.get("Globals")
    if getattr(g, "_MOD_SKD_DONE", False):
        report["sikindown"] = getattr(g, "_MOD_SKD_OUT", {})
        return
    p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    inv = getattr(p, "inventory", None)
    uid = None
    for u, h in heroes.items():
        try:
            if int(getattr(h, "heroId", 0)) == 601:
                uid = u; break
        except Exception:
            pass
    out = {}
    if uid is not None:
        h = heroes[uid]
        AT, CP = "attackAdditionRate", "critPowerAdditionVal"
        rolls = [(AT, 1.0)] * 35 + [(CP, 1.0)] * 19
        for i, eid in enumerate((getattr(h, "_equips", []) or [])[:6]):
            e = inv.get(eid)
            if e is None: continue
            part = rolls[i * 9:(i + 1) * 9]
            e._rattr = [[a, r] for a, r in part]
            sums = {}
            for a, r in part: sums[a] = sums.get(a, 0.0) + r
            e._randAttrRates = sums
            for a2 in ("_attrDict", "_randomAttrDict", "_baseAttrDict"):
                try: setattr(e, a2, None)
                except Exception: pass
            e._lazy_initialized = False
        try:
            hlp = h.getAwakeBattleAttr()
            out = {"atkRate": str(getattr(hlp, "_attackAdditionRate", None)),
                   "cp": str(getattr(hlp, "_critPowerAdditionVal", None)),
                   "uid": uid}
        except Exception as e:
            out = {"err": type(e).__name__}
    g._MOD_SKD_OUT = out
    g._MOD_SKD_DONE = True
    report["sikindown"] = out


def _crit_rebalance2(report):
    g = sys.modules.get("Globals")
    if getattr(g, "_MOD_CRB2_DONE", False):
        report["critrebalance2"] = getattr(g, "_MOD_CRB2_OUT", {})
        return
    p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    inv = getattr(p, "inventory", None)
    if "13df312f118b8cf37a76614e" not in heroes:
        report["critrebalance2"] = "not_ready"
        return
    CR, CP, AT, SP = "critRateAdditionVal", "critPowerAdditionVal", "attackAdditionRate", "speedAdditionVal"
    uid364 = None
    for u, h in heroes.items():
        try:
            if int(getattr(h, "heroId", 0)) == 364:
                uid364 = u; break
        except Exception:
            pass
    specs = {
        "雪御前": ("13df312f118b8cf37a76614e",
                 [(CR,1.0)]*5 + [(CR,0.6667)] + [(SP,1.0)]*6 + [(SP,0.3333)] + [(AT,1.0)]*23 + [(CP,1.0)]*18),
        "阿修罗": (uid364,
                 [(CR,1.0)]*6 + [(CR,0.6667)] + [(SP,1.0)]*4 + [(SP,0.6667)] + [(AT,1.0)]*16 + [(CP,1.0)]*26),
    }
    out = {}
    for nm, (uid, rolls) in specs.items():
        h = heroes.get(uid)
        if h is None:
            out[nm] = "missing"; continue
        for i, eid in enumerate((getattr(h, "_equips", []) or [])[:6]):
            e = inv.get(eid)
            if e is None: continue
            part = rolls[i*9:(i+1)*9]
            e._rattr = [[a, r] for a, r in part]
            sums = {}
            for a, r in part: sums[a] = sums.get(a, 0.0) + r
            e._randAttrRates = sums
            for a2 in ("_attrDict", "_randomAttrDict", "_baseAttrDict"):
                try: setattr(e, a2, None)
                except Exception: pass
            e._lazy_initialized = False
        try:
            hlp = h.getAwakeBattleAttr()
            b = getattr(hlp, "_baseAttack", 0) or 0
            r = getattr(hlp, "_attackAdditionRate", 0) or 0
            v = getattr(hlp, "_attackAdditionVal", 0) or 0
            out[nm] = {"atk": round(b*(1+r)+v, 1),
                       "crit": round((getattr(hlp,"_baseCritRate",0) or 0)+(getattr(hlp,"_critRateAdditionVal",0) or 0),4),
                       "cp": round((getattr(hlp,"_baseCritPower",0) or 0)+(getattr(hlp,"_critPowerAdditionVal",0) or 0),4),
                       "spd": round((getattr(hlp,"_baseSpeed",0) or 0)+(getattr(hlp,"_speedAdditionVal",0) or 0),1)}
        except Exception as e:
            out[nm] = "err:"+type(e).__name__
    g._MOD_CRB2_OUT = out
    g._MOD_CRB2_DONE = True
    report["critrebalance2"] = out


def _auto13():
    g = sys.modules.get("Globals")
    if g is None:
        return
    p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None)
    if not heroes:
        return
    if getattr(g, "_MOD_A13_DONE", False):
        return
    try:
        if os.path.isfile(os.path.join(_SUPDIR or "/tmp", "auto_off.flag")):
            return
    except Exception:
        pass
    try:
        _swap13({})
    except Exception:
        pass
    ok = True
    for hid in (601, 594, 364, 379):
        f = False
        for h in heroes.values():
            try:
                if int(getattr(h, "heroId", 0)) == hid:
                    f = True; break
            except Exception:
                pass
        if not f:
            ok = False; break
    if not ok:
        return
    if not getattr(g, "_MOD_F13_DONE", False):
        try:
            _final13({})
        except Exception:
            pass
    if getattr(g, "_MOD_F13_DONE", False):
        try:
            setattr(g, "_MOD_SKD_DONE", False)
            _sikin_down({})
        except Exception:
            pass
        if getattr(g, "_MOD_SKD_DONE", False):
            try:
                setattr(g, "_MOD_A13_DONE", True)
            except Exception:
                pass


