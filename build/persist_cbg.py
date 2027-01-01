import os, sys, json, time, copy, random

_SUPDIR = None
_EXTRA_SWAP = [601, 594, 364, 379]
_PLAN = None
_SK = None
_YYS = None
_HL = None

_ATTRS = ["attackAdditionVal", "attackAdditionRate", "maxHpAdditionVal", "maxHpAdditionRate",
          "defenseAdditionVal", "defenseAdditionRate", "speedAdditionVal", "critRateAdditionVal",
          "critPowerAdditionVal", "debuffEnhance", "debuffResist"]
_CAPS = [27.0, 0.03, 114.0, 0.03, 5.0, 0.03, 3.0, 0.03, 0.04, 0.04, 0.04]
_RIDX = {1: {0: 0}, 2: {1: 0, 5: 1, 3: 2, 6: 3}, 3: {4: 1},
         4: {1: 0, 5: 1, 3: 2, 9: 3, 10: 4}, 5: {2: 2},
         6: {1: 0, 5: 1, 3: 2, 8: 3, 7: 4}}


def _load_json(name):
    try:
        with open(os.path.join(_SUPDIR or "", name), encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return None


def _data():
    global _PLAN, _SK, _YYS, _HL
    if _PLAN is None:
        _PLAN = _load_json("cbg_plan.json") or {}
        _SK = _PLAN.get("skills") or _load_json("cbg_skills.json") or {}
        _YYS = _PLAN.get("yys") or _load_json("cbg_yys.json") or {}
        _HL = _PLAN.get("hunlings") or _load_json("cbg_hunling.json") or {}
    return _PLAN, _SK, _YYS


def _byhid(heroes):
    m = {}
    for u, h in heroes.items():
        try:
            hid = int(getattr(h, "heroId", 0))
        except Exception:
            continue
        m.setdefault(hid, u)
    return m


def _g():
    return sys.modules.get("Globals")


def auto():
    _gh_install()
    g = _g()
    if g is None:
        return
    if getattr(g, "_CBGP_DONE", False):
        try:
            _now = time.time()
            if _now - float(getattr(g, "_CBGP_CHK_T", 0)) < 5.0:
                return
            setattr(g, "_CBGP_CHK_T", _now)
            have0 = set()
            _p0 = getattr(g, "player1", None)
            _h0s = getattr(_p0, "heroes", None) or {}
            for h0 in _h0s.values():
                try:
                    have0.add(int(getattr(h0, "heroId", 0)))
                except Exception:
                    pass
            _pl0 = _data()[0]
            miss0 = [x for x in (list(_pl0.get("swap") or []) + list(_EXTRA_SWAP)) if int(x) not in have0]
            if not miss0:
                try:
                    _inf0 = getattr(_p0, "prefab_info", None) or {}
                    _tms0 = _inf0.get("prefab_teams") or {}
                    _bh0 = {}
                    for _u0, _h00 in _h0s.items():
                        try:
                            _bh0.setdefault(int(getattr(_h00, "heroId", 0)), _u0)
                        except Exception:
                            pass
                    for tt0 in _pl0.get("teams") or []:
                        _exp = tt0.get("hunling") or ""
                        if not _exp:
                            continue
                        _uu = []
                        for _hid0 in (tt0.get("heroIds") or []):
                            _x0 = _bh0.get(int(_hid0))
                            if _x0 and _x0 not in _uu:
                                _uu.append(_x0)
                        if not _uu:
                            continue
                        for _tid0, _tv0 in _tms0.items():
                            if _tv0.get("name") == tt0.get("name") and list(_tv0.get("hero_list") or []) == _uu:
                                if _tv0.get("hunling_id") != _exp:
                                    miss0 = ["hunling"]
                                break
                except Exception:
                    pass
            if miss0:
                setattr(g, "_CBGP_DONE", False)
                setattr(g, "_CBGP_ST", "swap")
                setattr(g, "_CBGP_SW_I", 0)
                setattr(g, "_CBGP_EQ_I", 0)
                setattr(g, "_CBGP_AS_I", 0)
                setattr(g, "_CBGP_TM_I", 0)
                setattr(g, "_CBGP_CAND", None)
                setattr(g, "_CBGP_CNT", None)
                setattr(g, "_CBGP_WATCH_T", None)
        except Exception:
            pass
        if getattr(g, "_CBGP_DONE", False):
            return
    p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None)
    if not heroes:
        return
    plan, sk, yys = _data()
    if not plan:
        return
    st = getattr(g, "_CBGP_ST", None)
    if st is None:
        setattr(g, "_CBGP_ST", "swap")
        setattr(g, "_CBGP_SW_I", 0)
        setattr(g, "_CBGP_EQ_I", 0)
        setattr(g, "_CBGP_AS_I", 0)
        setattr(g, "_CBGP_TM_I", 0)
        st = "swap"
    t0 = time.time()

    if st == "swap":
        swaps = list(plan.get("swap") or []) + list(_EXTRA_SWAP)
        i = int(getattr(g, "_CBGP_SW_I", 0))
        have = set()
        for h in heroes.values():
            try:
                have.add(int(getattr(h, "heroId", 0)))
            except Exception:
                pass
        cand = getattr(g, "_CBGP_CAND", None)
        cnt = getattr(g, "_CBGP_CNT", None)
        if cand is None:
            rset = set(plan.get("r_ids") or [])
            cand = []
            cnt = {}
            for u, h in heroes.items():
                try:
                    hid = int(getattr(h, "heroId", 0))
                except Exception:
                    continue
                if hid in rset:
                    cand.append([u, hid])
                    cnt[hid] = cnt.get(hid, 0) + 1
            cand.sort(key=lambda x: x[0])
            hd = sys.modules.get("com.HeroData")
            setattr(g, "_CBGP_HD", getattr(hd, "HeroData", None))
            setattr(g, "_CBGP_CAND", cand)
            setattr(g, "_CBGP_CNT", cnt)
        need = set(plan.get("need_ids") or [])
        cls = getattr(g, "_CBGP_HD", None)
        while i < len(swaps) and time.time() - t0 < 0.08:
            tgt = int(swaps[i])
            if tgt in have:
                i += 1
                continue
            uid = None
            for k in range(len(cand)):
                u, hid = cand[k]
                if cnt.get(hid, 0) > 1 or (cnt.get(hid, 0) == 1 and hid not in need):
                    uid = u
                    cnt[hid] = cnt[hid] - 1
                    cand.pop(k)
                    break
            if uid is None:
                break
            if cls is not None and uid in heroes:
                try:
                    obj = cls({"heroUid": uid, "heroId": tgt}, p)
                    try:
                        tpl = obj.getHeroTemplate()
                        sks = tpl.get("skill") if hasattr(tpl, "get") else None
                        ids = []
                        for x in (sks or ()):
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
                    heroes[uid] = obj
                    ah = getattr(p, "allHeroes", None)
                    if isinstance(ah, dict):
                        ah[uid] = obj
                except Exception:
                    pass
            i += 1
        setattr(g, "_CBGP_SW_I", i)
        if i >= len(swaps):
            setattr(g, "_CBGP_ST", "equip")
            st = "equip"
        return

    inv = getattr(p, "inventory", None)
    if st == "equip":
        eq = plan.get("equips") or {}
        keys = list(eq.keys())
        i = int(getattr(g, "_CBGP_EQ_I", 0))
        tmpl = getattr(g, "_CBGP_TMPL", None)
        if tmpl is None:
            tmpl = {}
            for k, v in inv.items():
                try:
                    eidv = int(getattr(v, "_equipId", 0))
                except Exception:
                    continue
                if eidv in (110006, 120006, 130006, 140006, 150006, 160006):
                    tmpl.setdefault(eidv, k)
            setattr(g, "_CBGP_TMPL", tmpl)
        while i < len(keys) and time.time() - t0 < 0.08:
            eid = keys[i]
            rec = eq[eid]
            if eid in inv:
                i += 1
                continue
            suit, slot, star, lvl, bidx, bval, vals = rec
            tk = tmpl.get([110006, 120006, 130006, 140006, 150006, 160006][int(slot) - 1])
            t = inv.get(tk) if tk else None
            if t is None:
                i += 1
                continue
            try:
                ne = copy.copy(t)
                ne._uid = eid
                ne._equipId = [110006, 120006, 130006, 140006, 150006, 160006][int(slot) - 1]
                ne._suitId = int(suit)
                ne._qua = 6
                ne._strongLevel = 0
                ne._base_rindex = _RIDX[int(slot)].get(int(bidx), 0)
                ne._baseAttrRate = 1.0
                ne._exp = 0
                ne._lock = False
                ne._garbage = False
                ne._inHero = False
                pairs = []
                sums = {}
                for ai, val in enumerate(vals):
                    if val and float(val) > 0:
                        nm = _ATTRS[ai]
                        rt = float(val) / _CAPS[ai]
                        pairs.append([nm, rt])
                        sums[nm] = sums.get(nm, 0.0) + rt
                ne._rattr = pairs
                ne._randAttrRates = sums
                for a in ("_attrDict", "_randomAttrDict", "_baseAttrDict", "_init_dict"):
                    try:
                        setattr(ne, a, None)
                    except Exception:
                        pass
                ne._lazy_initialized = False
                try:
                    ne.setStrongLevel(15)
                except Exception:
                    pass
                try:
                    ne._strengthenedBaseAttrValue = float(bval)
                except Exception:
                    pass
                for a in ("_attrDict", "_randomAttrDict", "_baseAttrDict", "_init_dict"):
                    try:
                        setattr(ne, a, None)
                    except Exception:
                        pass
                ne._lazy_initialized = False
                inv[eid] = ne
            except Exception:
                pass
            i += 1
        setattr(g, "_CBGP_EQ_I", i)
        if i >= len(keys):
            setattr(g, "_CBGP_ST", "assign")
            st = "assign"
        return

    if st == "assign":
        asg = plan.get("assign") or {}
        keys = list(asg.keys())
        i = int(getattr(g, "_CBGP_AS_I", 0))
        byhid = _byhid(heroes)
        while i < len(keys) and time.time() - t0 < 0.08:
            u = byhid.get(int(keys[i]))
            h = heroes.get(u)
            eids = asg[keys[i]]
            if h is not None and eids:
                h._equips = list(eids)
            i += 1
        setattr(g, "_CBGP_AS_I", i)
        if i >= len(keys):
            setattr(g, "_CBGP_ST", "teams")
            st = "teams"
        return

    if st == "teams":
        teams = plan.get("teams") or []
        info = getattr(p, "prefab_info", None) or {}
        glist = info.get("prefab_team_group_list")
        groups = info.get("prefab_team_groups")
        tms = info.get("prefab_teams")
        if not isinstance(groups, dict) or not isinstance(tms, dict) or not isinstance(glist, list):
            return
        if not getattr(g, "_CBGP_HL_CP", False):
            try:
                hl = _data()[0] and (_HL or {})
                hlogic = getattr(p, "hunling_logic", None)
                if isinstance(hlogic, dict) and isinstance(hl, dict):
                    souls = hlogic.setdefault("souls", {})
                    for uid0, obj in hl.items():
                        if uid0 not in souls:
                            o2 = dict(obj)
                            o2.setdefault("useless", False)
                            o2.setdefault("name", "")
                            souls[uid0] = o2
                    setattr(g, "_CBGP_HL_CP", True)
            except Exception:
                pass
        if not getattr(g, "_CBGP_TM_INIT", False):
            setattr(g, "_CBGP_TM_INIT", True)
            gmap = {}
            for gid in glist:
                g0 = groups.get(gid) or {}
                gmap[g0.get("name")] = gid
            setattr(g, "_CBGP_GMAP", gmap)
        gmap = getattr(g, "_CBGP_GMAP", {})
        byhid = _byhid(heroes)
        i = int(getattr(g, "_CBGP_TM_I", 0))
        while i < len(teams) and time.time() - t0 < 0.08:
            tt = teams[i]
            uids = []
            for hid in (tt.get("heroIds") or []):
                u = byhid.get(int(hid))
                if u is not None and u not in uids:
                    uids.append(u)
            if not uids:
                i += 1
                continue
            nm0 = tt.get("name") or "队伍"
            su = set(uids)
            best = None
            bestn = -1
            for tid2, tv in tms.items():
                if tv.get("name") != nm0:
                    continue
                hl = list(tv.get("hero_list") or [])
                if hl and set(hl) <= su and len(hl) > bestn:
                    best = tid2
                    bestn = len(hl)
            if best is not None:
                tv = tms[best]
                if list(tv.get("hero_list") or []) != uids:
                    tv["hero_list"] = list(uids)
                try:
                    tv["hero_num"] = len(uids)
                    tv["hero_ai_skills"] = [0] * len(uids)
                    tv["hunling_id"] = tt.get("hunling") or ""
                    _sid = tt.get("shss_id")
                    _su = byhid.get(int(_sid)) if _sid else None
                    if _su:
                        tv["shss"] = _su
                except Exception:
                    pass
                i += 1
                continue
            gname = tt.get("group") or "默认"
            gid = gmap.get(gname)
            if gid is None:
                gid = "%024x" % random.getrandbits(96)
                gmap[gname] = gid
                groups[gid] = {"name": gname, "team_list": []}
                glist.append(gid)
            tid = "%024x" % random.getrandbits(96)
            yysu = byhid.get(int(tt.get("yys") or 10))
            _sid4 = tt.get("shss_id")
            _su4 = byhid.get(int(_sid4)) if _sid4 else None
            tms[tid] = {"hero_list": uids, "yys_id": yysu or "", "yys_ai_skill": 0,
                        "name": tt.get("name") or "队伍", "shss": _su4 or "", "hunling_id": tt.get("hunling") or "",
                        "hero_num": 5, "hero_ai_skills": [0] * len(uids), "last_use_time": 0}
            groups[gid]["team_list"].append(tid)
            i += 1
        setattr(g, "_CBGP_TM_I", i)
        if i >= len(teams):
            setattr(g, "_CBGP_ST", "yushe")
            st = "yushe"
        return

    if st == "yushe":
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        mp = sys.modules.get("module.equip.EquipPrefabPanel")
        if dl is None or mp is None:
            return
        info = getattr(p, "prefab_info", None) or {}
        tms = info.get("prefab_teams") or {}
        byhid = _byhid(heroes)
        seq = []
        for t in (plan.get("teams") or []):
            hids = t.get("heroIds") or []
            eqs = t.get("equips") or []
            for ii, hid in enumerate(hids):
                u = byhid.get(int(hid))
                if u is None:
                    continue
                if ii >= len(eqs) or not eqs[ii]:
                    continue
                seq.append((t, u, ii))
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        try:
            del d[1:]
            del nm[1:]
        except Exception:
            pass
        bound = 0
        y = dl.get_drawer_field("equipDrawerYushe")
        for arr in y:
            try:
                arr[:] = []
            except Exception:
                pass
        name2 = {}
        for tid2, tv in tms.items():
            name2.setdefault(tv.get("name"), []).append(tid2)
        for j, (t, u, ii) in enumerate(seq, start=1):
            d.append(list(t.get("equips")[ii])[:6])
            nm.append(((t.get("name") or "") + "-" + str((plan.get("names") or {}).get(str(t.get("heroIds")[ii]), "")))[:20])
            hl_team = []
            for hid in (t.get("heroIds") or []):
                uu = byhid.get(int(hid))
                if uu is not None and uu not in hl_team:
                    hl_team.append(uu)
            key = None
            for tid2 in name2.get(t.get("name") or "", []):
                tv = tms.get(tid2) or {}
                if list(tv.get("hero_list") or []) == hl_team:
                    key = tid2
                    break
            if key is None:
                cs = [tid2 for tid2, tv in tms.items() if tv.get("name") == t.get("name") and u in (tv.get("hero_list") or [])]
                if len(cs) == 1:
                    key = cs[0]
            while len(y) <= j:
                y.append([])
            if key is not None:
                y[j] = [[u, key]]
                bound += 1
        if len(y) > len(d):
            del y[len(d):]
        try:
            mp.saveYushe()
        except Exception:
            pass
        setattr(g, "_CBGP_YB_N", bound)
        setattr(g, "_CBGP_ST", "skills")
        st = "skills"
        return

    if st == "skills":
        changed = 0
        for u, h in heroes.items():
            try:
                hid = str(int(getattr(h, "heroId", 0)))
            except Exception:
                continue
            mp0 = sk.get(hid)
            if not mp0:
                continue
            mpd = {int(x[0]): int(x[1]) for x in mp0}
            sl = getattr(h, "skillList", None)
            if isinstance(sl, list) and sl:
                new = []
                ch = False
                for it in sl:
                    if isinstance(it, (list, tuple)) and len(it) >= 2:
                        sid = int(it[0]); lv = int(it[1])
                        nl = max(lv, mpd.get(sid, lv))
                        if nl != lv:
                            ch = True
                        new.append([sid, nl])
                    else:
                        new.append(it)
                if ch:
                    try:
                        h.skillList = new
                        changed += 1
                    except Exception:
                        pass
        setattr(g, "_CBGP_SK_CH", changed)
        setattr(g, "_CBGP_ST", "yys")
        st = "yys"
        return

    if st == "yys":
        out = 0
        for u, h in heroes.items():
            try:
                hid = int(getattr(h, "heroId", 0))
            except Exception:
                continue
            rec = yys.get(str(hid))
            if not rec:
                continue
            ss = rec.get("selectSkills")
            try:
                if ss:
                    h.selectSkills = list(ss)
                    out += 1
            except Exception:
                pass
        setattr(g, "_CBGP_YYS_N", out)
        setattr(g, "_CBGP_ST", "inhero")
        st = "inhero"
        return

    if st == "inhero":
        n = 0
        for eid in (plan.get("equips") or {}).keys():
            o = inv.get(eid)
            if o is not None:
                try:
                    o._inHero = False
                    n += 1
                except Exception:
                    pass
        used = set()
        for u, h in heroes.items():
            for eid in (getattr(h, "_equips", []) or []):
                used.add(eid)
        m = 0
        for eid in used:
            o = inv.get(eid)
            if o is not None:
                try:
                    o._inHero = True
                    m += 1
                except Exception:
                    pass
        setattr(g, "_CBGP_INHERO", [n, m])
        setattr(g, "_CBGP_ST", "done")
        setattr(g, "_CBGP_DONE", True)


def watch():
    _gh_install()
    g = _g()
    if g is None:
        return
    try:
        _wn = time.time()
        if _wn - float(getattr(g, "_CBGP_WCHK_T", 0)) < 1.0:
            return
        setattr(g, "_CBGP_WCHK_T", _wn)
    except Exception:
        pass
    if not getattr(g, "_CBGP_DONE", False):
        return
    p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    info = getattr(p, "prefab_info", None) or {}
    tms = info.get("prefab_teams") or {}
    dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
    mp = sys.modules.get("module.equip.EquipPrefabPanel")
    if dl is None or mp is None:
        return
    drawer = dl.get_drawer_field("equipDrawer")
    best_tid = None
    best_t = 0
    for tid, tv in tms.items():
        try:
            t = float(tv.get("last_use_time") or 0)
        except Exception:
            t = 0
        if t > best_t:
            best_t = t
            best_tid = tid
    if best_tid is None:
        return
    seen = getattr(g, "_CBGP_WATCH_T", None)
    if seen is not None and best_t <= float(seen):
        return
    setattr(g, "_CBGP_WATCH_T", best_t)
    tv = tms.get(best_tid) or {}
    for u in (tv.get("hero_list") or []):
        try:
            box = mp.getEquipYusheIdx(u, best_tid)
        except Exception:
            box = None
        if isinstance(box, int) and 0 <= box < len(drawer):
            e = list(drawer[box])[:6]
            h = heroes.get(u)
            if h is not None and e:
                old = getattr(h, "_equips", []) or []
                inv = getattr(p, "inventory", None) or {}
                for oe in old:
                    o = inv.get(oe)
                    if o is not None:
                        try:
                            o._inHero = False
                        except Exception:
                            pass
                for ne in e:
                    o = inv.get(ne)
                    if o is not None:
                        try:
                            o._inHero = True
                        except Exception:
                            pass
                h._equips = e


def _diag(report):
    g = _g()
    report["cbgp"] = {"st": getattr(g, "_CBGP_ST", None), "done": getattr(g, "_CBGP_DONE", None),
                      "sw": getattr(g, "_CBGP_SW_I", None), "eq": getattr(g, "_CBGP_EQ_I", None),
                      "as": getattr(g, "_CBGP_AS_I", None), "tm": getattr(g, "_CBGP_TM_I", None),
                      "yb": getattr(g, "_CBGP_YB_N", None), "sk": getattr(g, "_CBGP_SK_CH", None),
                      "yys": getattr(g, "_CBGP_YYS_N", None), "inhero": getattr(g, "_CBGP_INHERO", None),
                      "watch_t": getattr(g, "_CBGP_WATCH_T", None)}


def _diag2(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    plan, sk, yys = _data()
    have = set()
    for u, h in heroes.items():
        try: have.add(int(getattr(h, "heroId", 0)))
        except Exception: pass
    swap = [int(x) for x in (plan.get("swap") or [])]
    miss = [x for x in swap if x not in have]
    info = getattr(p, "prefab_info", None) or {}
    tms = info.get("prefab_teams") or {}
    rows = []
    for tid, tv in tms.items():
        rows.append([tv.get("name"), len(tv.get("hero_list") or []), str(tv.get("hero_list"))[:120]])
    out = {"nheroes": len(heroes), "swap_missing": miss[:20], "swap_missing_n": len(miss),
           "teams": rows[:30]}
    report["diag2"] = out


def _diag3(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    byhid = _byhid(heroes)
    out = {}
    for hid in (379, 601, 594, 364, 591, 556, 579):
        u = byhid.get(hid)
        h = heroes.get(u)
        if h is None: out[str(hid)] = None; continue
        out[str(hid)] = {"uid": u, "level": getattr(h, "_level", None), "star": getattr(h, "_star", None),
                         "awake": getattr(h, "_awake", None),
                         "skills": str(getattr(h, "skillList", None))[:80],
                         "equips": str(getattr(h, "_equips", None))[:80]}
    # how many team hero_list entries resolve to a hero whose heroId is in the team's plan list?
    report["diag3"] = out


def _diag4(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    info = getattr(p, "prefab_info", None) or {}
    tms = info.get("prefab_teams") or {}
    dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
    mp = sys.modules.get("module.equip.EquipPrefabPanel")
    out = {}
    for tid, tv in tms.items():
        if tv.get("name") != "【魂王】18s":
            continue
        rows = []
        for u in (tv.get("hero_list") or []):
            h = heroes.get(u)
            if h is None:
                rows.append([u, "missing"]); continue
            try: box = mp.getEquipYusheIdx(u, tid)
            except Exception: box = "err"
            de = None
            try:
                d = dl.get_drawer_field("equipDrawer")
                if isinstance(box, int) and 0 <= box < len(d): de = list(d[box])
            except Exception: pass
            rows.append({"hid": getattr(h, "heroId", None), "skills": str(getattr(h, "skillList", None))[:60],
                         "cur": str(getattr(h, "_equips", None))[:90], "box": box,
                         "scheme": str(de)[:90], "same": str(getattr(h, "_equips", None)) == str(de)})
        out[tid] = {"t": tv.get("last_use_time"), "rows": rows}
    out["watch_t"] = getattr(g, "_CBGP_WATCH_T", None)
    report["diag4"] = out


def _diag5(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    info = getattr(p, "prefab_info", None) or {}
    tms = info.get("prefab_teams") or {}
    out = []
    for tid, tv in tms.items():
        if tv.get("name") != "【魂王】18s":
            continue
        for u in (tv.get("hero_list") or []):
            h = heroes.get(u)
            if h is None: continue
            d = {"hid": getattr(h, "heroId", None)}
            try:
                hp = h.getAwakeBattleAttr()
                for k in ("_baseAttack", "_attackAdditionRate", "_attackAdditionVal", "_baseMaxHp", "_maxHpAdditionVal", "_maxHpAdditionRate",
                          "_baseDefense", "_defenseAdditionVal", "_defenseAdditionRate", "_baseSpeed", "_speedAdditionVal",
                          "_baseCritRate", "_critRateAdditionVal", "_baseCritPower", "_critPowerAdditionVal",
                          "_debuffEnhance", "_debuffResist"):
                    d[k] = str(getattr(hp, k, None))
            except Exception as e:
                d["err"] = type(e).__name__
            out.append(d)
    report["diag5"] = out


def _diag6(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    out = {}
    for u, h in heroes.items():
        try: hid = int(getattr(h, "heroId", 0))
        except Exception: continue
        if hid != 10: continue
        d = {}
        try:
            hp = h.getAwakeBattleAttr()
            for k in ("_baseAttack", "_attackAdditionRate", "_attackAdditionVal", "_baseMaxHp", "_maxHpAdditionVal", "_maxHpAdditionRate"):
                d[k] = str(getattr(hp, k, None))
        except Exception as e: d["err"] = type(e).__name__
        d["skillList"] = str(getattr(h, "skillList", None))[:200]
        d["selectSkills"] = str(getattr(h, "selectSkills", None))[:80]
        # search attributes containing 'yul' or 'ling'
        d["attrs"] = [k for k in dir(h) if "ling" in k.lower() or "yul" in k.lower()][:20]
        out[u] = d
        break
    report["diag6"] = out


def _diag7(report):
    out = {}
    for mn, mod in list(sys.modules.items()):
        d = getattr(mod, "DATA_EQUIP_SUIT", None)
        if d is None: continue
        out["mod"] = mn
        for sid in (300048, 300077, 300086, 300019, 300026, 300093, 300010, 300011, 300022, 300052):
            v = None
            try:
                v = d.get(sid) if hasattr(d, "get") else d[sid]
            except Exception:
                pass
            out[str(sid)] = str(v)[:400]
        break
    report["diag7"] = out


def _diag8(report):
    d = getattr(sys.modules.get("DynamicConfigData"), "DATA_EQUIP_SUIT", None)
    out = {"type": type(d).__name__}
    try:
        ks = list(d.keys())[:10] if hasattr(d, "keys") else None
        out["keys"] = [str(k)[:60] for k in (ks or [])]
        if ks:
            v = d.get(ks[0]) if hasattr(d, "get") else d[ks[0]]
            out["sample"] = str(v)[:300]
        for k in ("300048", 300048):
            try:
                out["k_" + str(k)] = str(d.get(k))[:200]
            except Exception as e: out["err"] = str(e)[:50]
    except Exception as e:
        out["e"] = type(e).__name__
    report["diag8"] = out


def _diag9(report):
    m = sys.modules.get("module.equip.EquipPrefabPanel")
    d = getattr(m, "EQUIP_SUIT", None) if m is not None else None
    out = {"type": type(d).__name__ if d is not None else None}
    try:
        for sid in (300048, 300077, 300086, 300019, 300026, 300093, 300010, 300011, 300022, 300052):
            v = None
            try:
                if hasattr(d, "get"): v = d.get(sid)
                elif hasattr(d, "__getitem__"): v = d[sid]
                elif hasattr(d, "getVal"): v = d.getVal(sid)
            except Exception: pass
            out[str(sid)] = str(v)[:200]
    except Exception as e:
        out["e"] = type(e).__name__
    report["diag9"] = out


def _diag10(report):
    out = {}
    m = sys.modules.get("com.data.cdata.equip_suit")
    out["mod"] = str(m)[:80] if m is not None else None
    if m is not None:
        out["dir"] = [k for k in dir(m) if not k.startswith("_")][:40]
    dcd = getattr(sys.modules.get("DynamicConfigData"), "DATA_EQUIP_SUIT", None)
    out["dcd_type"] = type(dcd).__name__ if dcd is not None else None
    if dcd is not None:
        out["dcd_dir"] = [k for k in dir(dcd) if not k.startswith("_")][:30]
        try:
            v = dcd.get_val(300048) if hasattr(dcd, "get_val") else None
            out["v"] = str(v)[:200]
        except Exception as e: out["e1"] = str(e)[:60]
    report["diag10"] = out


def _diag11(report):
    out = {}
    m = sys.modules.get("com.data.cdata.equip_suit")
    if m is None: report["diag11"] = "nomod"; return
    for nm in ("data", "info", "bindict"):
        v = getattr(m, nm, None)
        if v is None: continue
        try:
            for sid in (300048, 300077, 300086):
                got = None
                try:
                    got = v.get(sid)
                except Exception:
                    try: got = v[sid]
                    except Exception: pass
                if got is not None:
                    out[nm + "_" + str(sid)] = str(got)[:400]
        except Exception as e:
            out[nm + "_err"] = type(e).__name__
    report["diag11"] = out


def _diag12(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    own = {}
    for u, h in heroes.items():
        for e in (getattr(h, "_equips", []) or []):
            own.setdefault(e, []).append(str(getattr(h, "heroId", None)))
    dups = {k[:8]: v for k, v in own.items() if len(v) > 1}
    report["diag12"] = {"dup_n": len(dups), "dups": list(dups.items())[:20],
                        "equip_cnt": len(own)}


def _diag13(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:3000]:
                co = getattr(v, "__code__", None)
                if co is None: continue
                for c in (co.co_consts or ()):
                    if isinstance(c, str) and ("印记" in c):
                        hits.append([mn, k, c[:60]]); break
                if len(hits) > 20: break
        except Exception: continue
        if len(hits) > 20: break
    names = [m for m in sys.modules.keys() if "liudao" in m.lower() or "yinji" in m.lower() or "mark" in m.lower()][:20]
    report["diag13"] = {"hits": hits[:20], "mods": names}


def _diag14(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    out = {}
    for u, h in heroes.items():
        try: hid = int(getattr(h, "heroId", 0))
        except Exception: continue
        if hid in (10, 591):
            d = {}
            for k in dir(h):
                if "effect" in k.lower() or "special" in k.lower():
                    try: d[k] = str(getattr(h, k))[:200]
                    except Exception: pass
            out[str(hid)] = d
    # player-level lists
    pl = {}
    for k in dir(p):
        if "hunling" in k.lower() or "yul" in k.lower():
            try: pl[k] = str(getattr(p, k))[:200]
            except Exception: pass
    out["player"] = pl
    report["diag14"] = out


def _diag15(report):
    m = sys.modules.get("com.data.cdata.equip_suit")
    d = getattr(m, "data", None) if m is not None else None
    out = {}
    for sid in (300048, 300077, 300086, 300019, 300026, 300022, 300052, 300093, 300010, 300011):
        try:
            v = d.get(sid) if hasattr(d, "get") else None
            if v is not None:
                out[str(sid)] = {"name": v.get("suit_n"), "num": v.get("suit_num"),
                                 "attr": str(v.get("suit_attr_list"))[:200],
                                 "desc": str(v.get("suitAttrDesc"))[:300]}
        except Exception: pass
    report["diag15"] = out


def _diag16(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {"attrs": [], "glob": []}
    for k in dir(p):
        if "hunling" in k.lower():
            try:
                v = getattr(p, k)
                if callable(v) and not isinstance(v, (list, dict)):
                    continue
                out["attrs"].append([k, type(v).__name__, str(v)[:300]])
            except Exception: pass
    for k in dir(g):
        if "hunling" in k.lower():
            try: out["glob"].append([k, str(getattr(g, k))[:200]])
            except Exception: pass
    report["diag16"] = out


def _diag17(report):
    g = _g(); p = getattr(g, "player1", None)
    hl = getattr(p, "hunling_logic", None) or {}
    out = {"keys": list(hl.keys())}
    souls = hl.get("souls") or {}
    out["souls_n"] = len(souls)
    for k in list(souls.keys())[:2]:
        out["s_" + k[:6]] = str(souls[k])[:400]
    out["yys_hunling"] = str(hl.get("yys_hunling"))[:300]
    report["diag17"] = out


def _diag18(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    out = {}
    for u, h in heroes.items():
        try: hid = int(getattr(h, "heroId", 0))
        except Exception: continue
        if hid in (10, 11, 12, 13, 15, 16, 900, 901, 902, 903, 904, 905, 906, 907, 908, 909, 910):
            out[str(hid)] = {"uid": u, "star": getattr(h, "_star", None), "level": getattr(h, "_level", None),
                             "skills": str(getattr(h, "skillList", None))[:120]}
    report["diag18"] = out


def _diag19(report):
    g = _g(); p = getattr(g, "player1", None)
    info = getattr(p, "prefab_info", None) or {}
    tms = info.get("prefab_teams") or {}
    hl = getattr(p, "hunling_logic", None) or {}
    souls = hl.get("souls") or {}
    out = {"souls_n": len(souls), "has_6a04": "6a042e4d8d4cfca38d8114d4" in souls, "teams": []}
    for tid, tv in tms.items():
        if tv.get("name") in ("【魂王】18s", "虚无20s", "【魂土】13S契灵司机"):
            out["teams"].append([tid[:8], tv.get("name"), tv.get("hunling_id"), tv.get("shss")])
    try:
        out["yys_n"] = len(_data()[2] or {})
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0)) == 10:
                    out["yys10_sel"] = str(getattr(h, "selectSkills", None))
                    break
            except Exception: continue
    except Exception as e:
        out["yys_err"] = type(e).__name__
    report["diag19"] = out


def _reset_all(report):
    g = _g()
    if g is None:
        report["reset"] = "no g"; return
    for k, v in (("_CBGP_DONE", False), ("_CBGP_ST", "swap"), ("_CBGP_SW_I", 0), ("_CBGP_EQ_I", 0),
                 ("_CBGP_AS_I", 0), ("_CBGP_TM_I", 0), ("_CBGP_CAND", None), ("_CBGP_CNT", None),
                 ("_CBGP_WATCH_T", None), ("_CBGP_HL_CP", False), ("_CBGP_CHK_T", 0)):
        try:
            setattr(g, k, v)
        except Exception:
            pass
    report["reset"] = True


def _dumpbase(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    plan, sk, yys = _data()
    need = set()
    for t in (plan.get("teams") or []):
        for h in (t.get("heroIds") or []):
            need.add(int(h))
    byhid = {}
    for u, h in heroes.items():
        try: byhid.setdefault(int(getattr(h, "heroId", 0)), h)
        except Exception: pass
    out = {}
    for hid in need:
        h = byhid.get(hid)
        if h is None: continue
        try:
            hp = h.getAwakeBattleAttr()
            out[str(hid)] = {
                "crit": str(getattr(hp, "_baseCritRate", None)),
                "critPower": str(getattr(hp, "_baseCritPower", None)),
                "attack": str(getattr(hp, "_baseAttack", None)),
                "maxHp": str(getattr(hp, "_baseMaxHp", None)),
                "defense": str(getattr(hp, "_baseDefense", None)),
                "speed": str(getattr(hp, "_baseSpeed", None)),
                "name": (plan.get("names") or {}).get(str(hid), ""),
            }
        except Exception as e:
            out[str(hid)] = {"err": type(e).__name__}
    try:
        with open(os.path.join(_SUPDIR or "", "cbg_base.json"), "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False)
        report["dumpbase"] = {"n": len(out)}
    except Exception as e:
        report["dumpbase"] = {"err": type(e).__name__}


def _search_text(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:2000]:
                co = getattr(v, "__code__", None)
                if co is None:
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items()):
                            c2 = getattr(vv, "__code__", None)
                            if c2 is not None:
                                for c in (c2.co_consts or ()):
                                    if isinstance(c, str) and "属性调整" in c:
                                        hits.append([mn + "." + k, kk, c[:80]]); break
                    continue
                for c in (co.co_consts or ()):
                    if isinstance(c, str) and "属性调整" in c:
                        hits.append([mn, k, c[:80]]); break
        except Exception: continue
        if len(hits) > 30: break
    g = _g(); p = getattr(g, "player1", None)
    report["searchtext"] = {"hits": hits[:30], "nheroes": len(getattr(p, "heroes", None) or {}) if p is not None else -1,
                            "pmode": str(getattr(p, "name", None))[:30] if p is not None else None}


def _ui_now(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    out = {}
    try:
        m = getattr(u, "_uiInstMap", None) or {}
        out["ui"] = [str(k) for k in m.keys()]
        out["buf"] = [str(x) for x in (getattr(u, "_uiBuffer", None) or [])][:20]
    except Exception as e:
        out["err"] = type(e).__name__
    try:
        out["toast"] = str(getattr(g, "COMMON_UI_LAST_STR", None))
        out["toast_t"] = str(getattr(g, "COMMON_UI_LAST_TIME", None))
    except Exception: pass
    report["uinow"] = out


def _tower_probe(report):
    out = {"hits": [], "attrs": []}
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1500]:
                co = getattr(v, "__code__", None)
                if co is not None:
                    for c in (co.co_consts or ()):
                        if isinstance(c, str) and ("爬塔" in c):
                            out["hits"].append([mn, k, c[:60]]); break
                elif isinstance(v, type):
                    for kk, vv in list(vars(v).items()):
                        c2 = getattr(vv, "__code__", None)
                        if c2 is not None:
                            for c in (c2.co_consts or ()):
                                if isinstance(c, str) and ("爬塔" in c):
                                    out["hits"].append([mn + "." + k, kk, c[:60]]); break
        except Exception: continue
        if len(out["hits"]) > 25: break
    g = _g(); p = getattr(g, "player1", None)
    try:
        for k in dir(p):
            kl = k.lower()
            if any(w in kl for w in ("activity", "act", "tower", "爬")):
                v = getattr(p, k)
                if callable(v) and not isinstance(v, (list, dict)):
                    continue
                out["attrs"].append([k, type(v).__name__, str(v)[:200]])
    except Exception as e:
        out["err"] = type(e).__name__
    out["attrs"] = out["attrs"][:40]
    report["tower"] = out


def _tower2(report):
    out = {}
    for mn in ("module_new.ten_anniversary_shichangji.TenAnni2026Logic",
               "module_new.splyj.SplyjLogic",
               "module.splyj.SplyjLogic",
               "avatarmembers.SPMianLingQiMember.SPMianLingQiMember",
               "avatarmembers.SpringFestival2026Member.SpringFestival2026Member",
               "module.yznact.YZNLogic"):
        m = sys.modules.get(mn)
        if m is None:
            out[mn] = "NOT LOADED"; continue
        d = {"fns": [k for k in vars(m).keys() if callable(getattr(m,k,None))][:40]}
        for k, v in list(vars(m).items()):
            if k.startswith("__") or callable(v): continue
            s2 = str(v)
            if len(s2) < 300:
                d[k] = s2
        out[mn] = d
    g = _g(); p = getattr(g, "player1", None)
    try:
        out["p_attrs2"] = {k: str(getattr(p, k))[:200] for k in dir(p)
                           if any(w in k.lower() for w in ("tower", "shichang", "splyj", "mianling", "new_year")) and not callable(getattr(p, k))}
    except Exception as e:
        out["p_err"] = type(e).__name__
    report["tower2"] = out


def _tower3(report):
    import inspect
    out = {}
    for mn, fns in (
        ("module_new.splyj.SplyjLogic", ("is_tower_open", "get_tower_comp", "get_activity", "get_activity_day", "check_activity_register", "check_activity_open", "is_shop_open", "check_day_tower_box_open", "get_tower_battle_id")),
        ("module_new.ten_anniversary_shichangji.TenAnni2026Logic", ("get_activity", "get_activity_day", "get_tower_comp", "get_tower_battle_id", "get_tower_challenge_cost", "check_activity_register", "get_today_tower_box_id", "get_tower_preview_reward_id")),
    ):
        m = sys.modules.get(mn)
        if m is None:
            out[mn] = "no module"; continue
        d = {}
        for fn in fns:
            f = getattr(m, fn, None)
            if f is None: d[fn] = "missing"; continue
            try:
                sig = str(inspect.signature(f))
            except Exception:
                sig = "?"
            try:
                if "(" in sig and sig != "()":
                    try:
                        v = f(None) if sig.count(",") == 0 else None
                    except Exception:
                        v = f()
                else:
                    v = f()
                d[fn] = "sig" + sig + " => " + str(v)[:200]
            except Exception as e:
                d[fn] = "sig" + sig + " ERR " + type(e).__name__ + " " + str(e)[:80]
        out[mn] = d
    report["tower3"] = out


def _tower4(report):
    m = sys.modules.get("module_new.ten_anniversary_shichangji.TenAnni2026Logic")
    if m is None: report["tower4"]="missing"; return
    out = {}
    for k, v in vars(m).items():
        co = getattr(v, "__code__", None)
        if co is None: continue
        if "tower" in k.lower() or "battle" in k.lower():
            out[k] = {"doc": str(co.co_consts[0])[:200] if co.co_consts else "",
                      "args": [str(x) for x in co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]][:12],
                      "names": [str(x) for x in co.co_names][:25]}
    report["tower4"] = out


def _tower5(report):
    m = sys.modules.get("module_new.ten_anniversary_shichangji.TenAnni2026Logic")
    if m is None: report["tower5"]="missing"; return
    names = [k for k in vars(m).keys() if callable(getattr(m,k,None))]
    report["tower5"] = names


def _tower6(report):
    m = sys.modules.get("module_new.ten_anniversary_shichangji.TenAnni2026Logic")
    if m is None: report["tower6"]="missing"; return
    out = {}
    for k, v in vars(m).items():
        s2 = str(v)
        if "auto" in s2.lower() or "自动" in s2:
            out[k] = s2[:200]
    # also const module attrs
    for k2 in ("TenAnni2026Const", "AutoKey"):
        v = getattr(m, k2, None)
        if v is not None:
            out["const_" + k2] = [x for x in dir(v) if "auto" in x.lower() or "tower" in x.lower()][:30]
    report["tower6"] = out


def _tower7(report):
    m = sys.modules.get("module_new.ten_anniversary_shichangji.TenAnni2026Logic")
    out = {}
    if m is None: report["tower7"]="missing"; return
    for fn in ("is_tower_open", "is_tower_use_act_ticket", "is_tower_hard", "is_tower_use_five_ticket",
               "get_tower_diff_type", "get_tower_challenge_cost", "get_tower_sakuramochi_cost",
               "check_tower_select_yuhun_pop_state", "get_today_tower_box_id", "get_tower_fight_lock_key",
               "get_activity_day", "is_boss_open", "is_grow_open", "is_sign_open"):
        f = getattr(m, fn, None)
        if f is None: out[fn]="missing"; continue
        try:
            if fn == "is_tower_open": v = f(False)
            elif fn == "is_tower_hard": v = f(False)
            else: v = f()
            out[fn] = str(v)[:200]
        except Exception as e:
            out[fn] = "ERR " + type(e).__name__ + " " + str(e)[:80]
    try:
        ak = getattr(m.TenAnni2026Const, "AutoKey", None)
        out["AutoKey_dir"] = [x for x in dir(ak) if not x.startswith("_")][:30] if ak is not None else None
    except Exception: pass
    g = _g(); p = getattr(g, "player1", None)
    try:
        out["activity_info_keys"] = list((getattr(p, "activity_info", None) or {}).keys())[:5]
    except Exception: pass
    report["tower7"] = out


def _tower8(report):
    hits = {}
    for mn, mod in list(sys.modules.items()):
        dd = getattr(mod, "__dict__", None)
        if not isinstance(dd, dict): continue
        for k, v in list(dd.items()):
            if not callable(v) or getattr(v, "__code__", None) is None:
                continue
            kl = k.lower()
            if ("tower" in kl) and (kl.startswith("is_") or kl.startswith("check_") or kl.startswith("get_tower_stage")):
                if mn.startswith(("persist_cbg", "__", "sys", "os", "json")): continue
                try:
                    try:
                        r = v()
                    except TypeError:
                        r = v(False)
                    hits.setdefault(mn, {})[k] = str(r)[:120]
                except Exception as e:
                    hits.setdefault(mn, {})[k] = "ERR " + type(e).__name__
    report["tower8"] = hits


def _actlist(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    ai = getattr(p, "activity_info", None) or {}
    out["activity_info"] = {str(k): str(v)[:200] for k, v in list(ai.items())[:10]}
    # try activity names
    try:
        aem = sys.modules.get("module.activity.ActivityEventSystem") or sys.modules.get("ActivityEventSystem")
        out["aem"] = str(aem)[:80]
    except Exception: pass
    # search config data for activity names
    for mn, mod in list(sys.modules.items()):
        d = getattr(mod, "DATA_ACTIVITY", None)
        if d is not None:
            out["data_activity_mod"] = mn
            try:
                for k in ("1553", "12254"):
                    try:
                        v = d.get(int(k))
                    except Exception:
                        v = d.get(k)
                    out["a_" + k] = str(v)[:400]
            except Exception as e:
                out["err"] = str(e)[:100]
            break
    report["actlist"] = out


def _tower9(report):
    m = sys.modules.get("module_new.ten_anniversary_shichangji.TenAnni2026Logic")
    out = {}
    try:
        a = m.get_activity()
        out["activity_vars"] = {k: str(v)[:150] for k, v in vars(a).items()} if a is not None else None
    except Exception as e:
        out["err"] = type(e).__name__ + str(e)[:80]
    try:
        out["open_true"] = str(m.is_tower_open(True))[:100]
    except Exception as e:
        out["err2"] = type(e).__name__
    # check via check_activity_open
    try:
        cc = getattr(m, "check_activity_open", None)
        out["cc"] = str(cc) if cc else None
        if cc:
            import inspect; out["ccsig"] = str(inspect.signature(cc))
    except Exception: pass
    report["tower9"] = out


def _tower10(report):
    out = {}
    for mn in list(sys.modules.keys()):
        ml = mn.lower()
        if ("bjy" in ml) or ("mianling" in ml) or ("newyear" in ml) or ("spring" in ml) or ("activity" in ml and "recent" in ml):
            out.setdefault("mods", []).append(mn)
    out["mods"] = out.get("mods", [])[:40]
    # try known members
    for mn2 in ("avatarmembers.BJYMember.BJYMember", "avatarmembers.BJYMember", "module.bjy.BJYLogic"):
        m = sys.modules.get(mn2)
        if m is not None:
            out[mn2] = [k for k in dir(m) if not k.startswith("_")][:60]
    report["tower10"] = out


def _tower11(report):
    m = sys.modules.get("module_new.ten_anniversary_shichangji.TenAnni2026Logic")
    out = {}
    if m is not None:
        for fn, args in (("is_tower_open", (False,)), ("is_tower_open", (True,)), ("is_tower_use_act_ticket", ()),
                         ("is_tower_hard", (False,)), ("get_tower_battle_id", ()), ("get_tower_challenge_cost", ()),
                         ("get_activity_day", ()), ("check_tower_select_yuhun_pop_state", ()),
                         ("get_tower_sakuramochi_cost", ()), ("is_tower_use_five_ticket", ())):
            f = getattr(m, fn, None)
            if f is None: continue
            try:
                v = f(*args)
                out[fn + str(args)] = str(v)[:150]
            except Exception as e:
                out[fn + str(args)] = "ERR " + type(e).__name__
    g = _g(); p = getattr(g, "player1", None)
    u = getattr(g, "uiMgr", None)
    try: out["ui"] = [str(k) for k in (getattr(u, "_uiInstMap", None) or {}).keys()]
    except Exception: pass
    try: out["toast"] = str(getattr(g, "COMMON_UI_LAST_STR", None)) + " @" + str(getattr(g, "COMMON_UI_LAST_TIME", None))
    except Exception: pass
    report["tower11"] = out


def _battle_now(report):
    g = _g()
    out = {}
    for k in dir(g):
        kl = k.lower()
        if "battle" in kl or "combat" in kl:
            try:
                v = getattr(g, k)
                if isinstance(v, (str, int, float, bool)) or v is None:
                    out[k] = str(v)[:120]
                else:
                    out[k] = type(v).__name__
            except Exception: pass
    sm = sys.modules.get("SceneManager") or sys.modules.get("sceneManager")
    try:
        out["scenemgr"] = str(sm)[:80]
    except Exception: pass
    # try scene manager current
    for cand in (getattr(g, "sceneMgr", None), getattr(g, "scene_manager", None)):
        if cand is not None:
            out["scene_type"] = type(cand).__name__
            for a in dir(cand):
                if "current" in a.lower() or "scene" in a.lower():
                    try:
                        v = getattr(cand, a)
                        if not callable(v): out["scene_" + a] = str(v)[:120]
                    except Exception: pass
    report["battle_now"] = out



def _find9703(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1200]:
                if v == 9703 or v == 9699:
                    hits.append([mn, k, "VAL " + str(v)])
                try:
                    co = getattr(v, "__code__", None)
                except Exception:
                    co = None
                if co is not None and hasattr(co, "co_consts"):
                    try:
                        for c in (co.co_consts or ()):
                            if c == 9703 or c == 9699 or c == "9703" or c == "9699":
                                hits.append([mn, k, str(c)]); break
                    except Exception: pass
                if isinstance(v, type):
                    try:
                        for kk, vv in list(vars(v).items())[:200]:
                            c2 = None
                            try: c2 = getattr(vv, "__code__", None)
                            except Exception: pass
                            if c2 is not None and hasattr(c2, "co_consts"):
                                for c in (c2.co_consts or ()):
                                    if c == 9703 or c == 9699:
                                        hits.append([mn + "." + k, kk, str(c)]); break
                    except Exception: pass
        except Exception:
            continue
        if len(hits) > 25: break
    report["f9703"] = hits[:30]


def _bm9703(report):
    m = sys.modules.get("com.data.cdata.normal_battle_develop_skill_new")
    out = {}
    if m is None:
        report["bm"]="missing"; return
    dd = getattr(m, "data", None) or getattr(m, "info", None) or getattr(m, "bindict", None)
    out["type"] = type(dd).__name__ if dd is not None else None
    try:
        if hasattr(dd, "items"):
            for k, v in list(dd.items())[:2000]:
                sv = str(v)
                if "9703" in sv or str(k) == "9703":
                    out["hit_" + str(k)[:30]] = sv[:500]
    except Exception as e:
        out["err"] = str(e)[:80]
    report["bm"] = out


def _find_item_txt(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1500]:
                sv = str(v)
                if "笼梦花" in sv:
                    hits.append([mn, k, sv[:120]])
        except Exception: continue
    report["findtxt"] = hits[:30]


def _teamtype_now(report):
    g = _g()
    out = {}
    for k in dir(g):
        kl = k.lower()
        if "team" in kl or "battletype" in kl:
            try:
                v = getattr(g, k)
                if isinstance(v, (str, int, float, bool)) or v is None:
                    out[k] = str(v)[:120]
                else:
                    out[k] = type(v).__name__ + " " + str(v)[:120]
            except Exception: pass
    report["teamtype"] = out


def _tt9703(report):
    out = []
    for mn in list(sys.modules.keys()):
        if not mn.startswith("module.team_types."): continue
        m = sys.modules[mn]
        try:
            for k, v in vars(m).items():
                if k.startswith("__"): continue
                if v == 9703 or v == "9703":
                    out.append([mn, k])
            for k in dir(m):
                if k.startswith("__"): continue
                try:
                    v = getattr(m, k)
                except Exception: continue
                if isinstance(v, type) and getattr(v, "teamtype", None) == 9703:
                    out.append([mn + "." + k, "class teamtype"])
        except Exception: continue
    report["tt9703"] = out[:20]


def _ksm_look(report):
    out = {"mods": [m for m in sys.modules.keys() if "ksm" in m.lower() or "KSM" in m][:30]}
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    for nm in ("SSRKSMMainPanel", "SSRKSMMazePanel"):
        inst = insts.get(nm)
        if inst is None: out[nm] = "no inst"; continue
        cls = type(inst)
        out[nm + "_cls_mod"] = str(getattr(cls, "__module__", None))
        fns = [k for k in dir(inst) if not k.startswith("_") and callable(getattr(inst, k, None))][:60]
        out[nm + "_fns"] = fns
        data = {}
        for k, v in vars(inst).items():
            if k.startswith("__"): continue
            sv = str(v)
            if len(sv) < 200: data[k] = sv
        out[nm + "_vars"] = data
    report["ksm"] = out


def _ksm2(report):
    out = {}
    for mn in ("avatarmembers.KSMMazeMember", "module.ssr_ksm.tower", "module.ssr_ksm.SSRKSMLogic", "module.assist.KSMTowerAssist"):
        m = sys.modules.get(mn)
        if m is None: out[mn] = "not loaded"; continue
        fns = [k for k in dir(m) if not k.startswith("_") and callable(getattr(m, k, None))]
        out[mn] = fns[:120]
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    inst = insts.get("SSRKSMMazePanel")
    if inst is not None:
        out["MazePanel_fns"] = [k for k in dir(inst) if not k.startswith("_") and callable(getattr(inst, k, None))][:80]
        out["MazePanel_vars"] = {k: str(v)[:120] for k, v in vars(inst).items() if not k.startswith("__") and len(str(v)) < 200}
    report["ksm2"] = out


def _ksm3(report):
    out = {"mods": sorted([m for m in sys.modules.keys() if "ssr_ksm" in m.lower() or "ksm" in m.lower()])[:60]}
    m = sys.modules.get("module.ssr_ksm.SSRKSMLogic")
    if m is not None:
        fns = [k for k in dir(m) if not k.startswith("_") and callable(getattr(m, k, None))]
        out["logic_n"] = len(fns)
        out["logic_auto_maze"] = [k for k in fns if any(w in k.lower() for w in ("maze", "auto", "tower", "battle", "fight", "start", "floor"))]
    m2 = sys.modules.get("module.ssr_ksm.activity.SSRKSMActivity")
    if m2 is not None:
        out["act_cls"] = [k for k in dir(m2) if not k.startswith("_")][:60]
    report["ksm3"] = out


def _ksm4(report):
    out = {}
    for mn in ("module.ssr_ksm.maze.MazeLogic", "module.ssr_ksm.maze.MazeGame", "module.ssr_ksm.maze.MazeBattleLogic", "module.ssr_ksm.maze.MazeAutoUI", "module.ssr_ksm.maze.MazeRole", "module.ssr_ksm.maze.MazeInputComp"):
        m = sys.modules.get(mn)
        if m is None: out[mn] = "not loaded"; continue
        fns = [k for k in dir(m) if not k.startswith("_")]
        out[mn] = fns[:120]
    report["ksm4"] = out


def _ksm5(report):
    out = {}
    spec = (("module.ssr_ksm.maze.MazeGame", "MazeGame"), ("module.ssr_ksm.maze.MazeBattleLogic", "MazeBattleLogic"),
            ("module.ssr_ksm.maze.MazeAutoUI", "MazeAutoUI"), ("avatarmembers.SSRKsmMember", "SSRKsmMember"))
    for mn, cn in spec:
        m = sys.modules.get(mn); c = getattr(m, cn, None) if m is not None else None
        if c is None: out[cn] = "missing"; continue
        out[cn] = [k for k in dir(c) if not k.startswith("_")][:120]
    g = _g()
    out["g_maze"] = [k for k in dir(g) if "maze" in k.lower() or "ksm" in k.lower()][:40]
    out["g_maze_vals"] = {k: str(getattr(g, k))[:150] for k in out["g_maze"] if not callable(getattr(g, k))}
    report["ksm5"] = out


def _ksm6(report):
    import inspect
    out = {}
    m = sys.modules.get("module.ssr_ksm.maze.MazeAutoUI")
    c = getattr(m, "MazeAutoUI", None)
    if c is not None:
        for k in ("on_click_auto", "check_can_start", "run_count_down", "stop"):
            f = getattr(c, k, None)
            if f is None: continue
            co = getattr(f, "__code__", None)
            out["AutoUI_" + k] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]) if co else None,
                                  "names": [str(x) for x in (co.co_names if co else ())][:40],
                                  "consts": [str(x)[:80] for x in (co.co_consts if co else ())][:15]}
    mb = sys.modules.get("module.ssr_ksm.maze.MazeBattleLogic")
    if mb is not None:
        for k in ("can_start_cell_fight", "start_fight", "stop_maze_auto", "on_fight_request", "on_work_battle_end", "on_pass_fight_end"):
            f = getattr(mb, k, None)
            co = getattr(f, "__code__", None)
            if co is None: continue
            out["MB_" + k] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                              "names": [str(x) for x in co.co_names][:40],
                              "consts": [str(x)[:80] for x in co.co_consts][:12]}
    report["ksm6"] = out


def _assist_look(report):
    out = {}
    m = sys.modules.get("ui.autoassist")
    out["mod"] = "yes" if m is not None else None
    am = sys.modules.get("ui.autoassist.AssistMgr")
    if am is not None:
        out["mods"] = [k for k in dir(am) if not k.startswith("_")][:60]
        c = getattr(am, "AssistMgr", None)
        if c is not None:
            out["cls"] = [k for k in dir(c) if not k.startswith("_")][:80]
        inst = getattr(c, "instance", None) if c is not None else None
        out["inst_type"] = type(inst).__name__ if inst is not None else None
        if inst is not None:
            out["inst_vars"] = {k: str(v)[:120] for k, v in vars(inst).items() if not k.startswith("__") and len(str(v)) < 200}
            for fn in ("isOpen", "open", "close", "canStart", "getState"):
                f = getattr(inst, fn, None)
                if f is None: continue
                try:
                    out["call_" + fn] = str(f()) if fn in ("isOpen",) else str(f)
                except Exception as e:
                    out["call_" + fn] = "ERR " + type(e).__name__ + " " + str(e)[:80]
    report["assistlook"] = out


def _assist2(report):
    out = {}
    am = sys.modules.get("ui.autoassist.AssistMgr")
    c = getattr(am, "AssistMgr", None)
    inst = None
    try: inst = c.instance()
    except Exception as e: out["e1"] = type(e).__name__ + str(e)[:80]
    out["inst_type"] = type(inst).__name__ if inst is not None else None
    if inst is not None:
        out["methods"] = [k for k in dir(inst) if not k.startswith("_")][:80]
        try: out["isOpen_KSM"] = str(inst.isOpen(c.KSM_MAZE))
        except Exception as e: out["isOpen_err"] = type(e).__name__ + str(e)[:60]
        try:
            for k in ("SINGLE_MAZE",):
                if hasattr(c, k): out["open_" + k] = str(inst.isOpen(getattr(c, k)))
        except Exception: pass
    report["assist2"] = out


def _find_attr(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in dd.items():
                if k == "KSM_MAZE": hits.append([mn, "module", str(v)[:60]])
                if isinstance(v, type):
                    for kk in vars(v):
                        if kk == "KSM_MAZE": hits.append([mn + "." + k, "classattr", str(vars(v)[kk])[:60]])
        except Exception: continue
    report["findattr"] = hits[:20]


def _assist3(report):
    out = {}
    am = sys.modules.get("ui.autoassist.AssistMgr")
    c = getattr(am, "AssistMgr", None)
    inst = c.instance()
    try: out["isOpen_191"] = str(inst.isOpen(191))
    except Exception as e: out["e"] = type(e).__name__ + str(e)[:60]
    out["fns"] = [k for k in dir(inst) if callable(getattr(inst, k, None)) and not k.startswith("_")][:80]
    try:
        out["can_start"] = str(inst.canStart(191))
    except Exception as e: out["e2"] = type(e).__name__ + str(e)[:60]
    report["assist3"] = out


def _assist4(report):
    out = {}
    am = sys.modules.get("ui.autoassist.AssistMgr")
    c = getattr(am, "AssistMgr", None)
    inst = c.instance()
    fns = [k for k in dir(inst) if callable(getattr(inst, k, None)) and not k.startswith("_")]
    out["fns_open"] = [k for k in fns if any(w in k.lower() for w in ("open", "start", "toggle", "set", "assist", "run", "switch"))][:60]
    report["assist4"] = out


def _assist5(report):
    import inspect
    out = {}
    am = sys.modules.get("ui.autoassist.AssistMgr")
    c = getattr(am, "AssistMgr", None)
    inst = c.instance()
    for fn in ("open", "add_assist", "close", "isOpen", "checkState", "fetchCurrState"):
        f = getattr(inst, fn, None)
        if f is None: continue
        try:
            out[fn + "_sig"] = str(inspect.signature(f))
        except Exception: pass
        co = getattr(f, "__code__", None)
        if co is not None:
            out[fn + "_doc"] = (co.co_consts[0] if co.co_consts and isinstance(co.co_consts[0], str) else "")
            out[fn + "_names"] = [str(x) for x in co.co_names][:20]
    report["assist5"] = out


def _maze_ui(report):
    out = {}
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    p = insts.get("SSRKSMMazePanel")
    if p is None:
        out["p"] = "none"
    else:
        fns = [k for k in dir(p) if callable(getattr(p, k, None)) and not k.startswith("_")]
        out["auto_fns"] = [k for k in fns if any(w in k.lower() for w in ("auto", "fight", "move", "cell", "click"))][:60]
        # components
        out["comps"] = [k for k in vars(p) if "comp" in k.lower()][:30]
        for k in out["comps"][:10]:
            try: out["c_" + k] = type(getattr(p, k)).__name__
            except Exception: pass
    report["mazeui"] = out


def _maze_ui2(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["mazeui2"] = "none"; return
    fns = [k for k in dir(p) if callable(getattr(p, k, None)) and not k.startswith("_")]
    out["auto"] = [k for k in fns if "auto" in k.lower()]
    out["assist"] = [k for k in fns if "assist" in k.lower()]
    out["fight"] = [k for k in fns if "fight" in k.lower()]
    try: out["is_auto_open"] = str(p.is_auto_open())
    except Exception as e: out["is_auto_open_err"] = type(e).__name__
    try: out["can_start_auto"] = str(p.can_start_auto())
    except Exception as e: out["can_start_auto_err"] = type(e).__name__
    report["mazeui2"] = out


def _maze_ui3(report):
    import inspect
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["mazeui3"]="none"; return
    for fn in ("update_maze_auto", "check_autoplay_action", "on_click_assist", "can_start_auto", "is_auto_open", "on_auto_state_changed"):
        f = getattr(p, fn, None)
        if f is None: continue
        try: out[fn + "_sig"] = str(inspect.signature(f))
        except Exception: pass
        co = getattr(f, "__code__", None)
        if co is not None:
            out[fn + "_names"] = [str(x) for x in co.co_names][:25]
            out[fn + "_doc"] = (co.co_consts[0] if co.co_consts and isinstance(co.co_consts[0], str) else "")
    report["mazeui3"] = out


def _maze_vars(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    if p is None: report["mazevars"]="none"; return
    vs = vars(p)
    out = {"keys": [k for k in vs.keys() if any(w in k.lower() for w in ("auto", "maze", "game", "assist", "map"))]}
    for k in out["keys"][:20]:
        v = vs[k]
        out[k] = type(v).__name__ + " " + str(v)[:150]
    report["mazevars"] = out


def _auto_comp(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["autocomp"]="none"; return
    ma = getattr(p, "maze_auto", None)
    out["ma_type"] = type(ma).__name__
    comp = getattr(ma, "component", None) if ma is not None else None
    out["comp_type"] = type(comp).__name__ if comp is not None else None
    if comp is not None:
        out["comp_methods"] = [k for k in dir(comp) if not k.startswith("_")][:60]
        out["comp_vars"] = {k: str(v)[:100] for k, v in vars(comp).items() if not k.startswith("__") and len(str(v)) < 200}
        f = getattr(comp, "on_click_auto", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out["on_click_auto_names"] = [str(x) for x in co.co_names][:30]
    # map info summary
    mi = getattr(p, "map_info", None) or {}
    mp = mi.get("map") if isinstance(mi, dict) else None
    if isinstance(mp, dict):
        out["floor"] = mp.get("floor"); out["map_id"] = mp.get("map_id")
        cells = mp.get("cells") or {}
        from collections import Counter
        out["cell_states"] = dict(Counter(str(c.get("state")) for c in cells.values() if isinstance(c, dict)))
        out["cell_work_types"] = dict(Counter(str(c.get("work_type")) for c in cells.values() if isinstance(c, dict)))
        for key, c in list(cells.items())[:40]:
            if isinstance(c, dict) and c.get("state") not in (0,):
                pass
        out["sample"] = list(cells.items())[:5]
    report["autocomp"] = out


def _maze_auto_on(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["mazeon"] = "panel none"; return
    ma = getattr(p, "maze_auto", None)
    out["before"] = str(p.is_auto_open()) if hasattr(p, "is_auto_open") else None
    try:
        ma.on_click_auto(None)
        out["called"] = True
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:100]
    try:
        out["after"] = str(p.is_auto_open())
    except Exception as e2:
        out["after_err"] = type(e2).__name__
    report["mazeon"] = out


def _maze_watch(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None:
        out["panel"] = "closed"
        out["ui"] = [str(k) for k in (getattr(u, "_uiInstMap", None) or {}).keys()]
    else:
        try: out["auto_open"] = str(p.is_auto_open())
        except Exception: pass
        mi = getattr(p, "map_info", None) or {}
        mp = mi.get("map") if isinstance(mi, dict) else None
        if isinstance(mp, dict):
            out["floor"] = mp.get("floor")
            c = mp.get("cells") or {}
            from collections import Counter
            out["states"] = dict(Counter(str(x.get("state")) for x in c.values() if isinstance(x, dict)))
        out["toast"] = str(getattr(g, "COMMON_UI_LAST_STR", None))
    report["mazewatch"] = out


def _prepare_look(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    out = {}
    for nm in ("PanelPrepare", "PanelCombat"):
        it = insts.get(nm)
        if it is None: out[nm] = "none"; continue
        cls = type(it)
        out[nm + "_mod"] = getattr(cls, "__module__", None)
        out[nm + "_fns"] = [k for k in dir(it) if callable(getattr(it, k, None)) and not k.startswith("_")][:40]
        vs = {}
        for k, v in vars(it).items():
            if k.startswith("__"): continue
            sv = str(v)
            if len(sv) < 120: vs[k] = sv
        out[nm + "_vars"] = vs
    report["prep"] = out


def _prepare2(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    it = (getattr(u, "_uiInstMap", None) or {}).get("PanelPrepare")
    out = {}
    if it is None: report["prep2"]="none"; return
    fns = [k for k in dir(it) if callable(getattr(it, k, None)) and not k.startswith("_")]
    out["rel"] = [k for k in fns if any(w in k.lower() for w in ("ready", "fight", "start", "auto", "countdown", "confirm", "click"))][:40]
    vs = vars(it)
    out["rel_vars"] = {k: str(v)[:100] for k, v in vs.items() if any(w in k.lower() for w in ("ready", "fight", "auto", "count", "confirm", "time"))}
    report["prep2"] = out


def _prepare3(report):
    import inspect
    g = _g(); u = getattr(g, "uiMgr", None)
    it = (getattr(u, "_uiInstMap", None) or {}).get("PanelPrepare")
    out = {}
    if it is None: report["prep3"]="none"; return
    for fn in ("onPlayerReady", "beginFight", "callAllReady", "checkAllReady", "getAutoStart", "start", "timerStart"):
        f = getattr(it, fn, None)
        if f is None: continue
        try: out[fn + "_sig"] = str(inspect.signature(f))
        except Exception: pass
        co = getattr(f, "__code__", None)
        if co is not None:
            out[fn + "_names"] = [str(x) for x in co.co_names][:20]
    try: out["getAutoStart()"] = str(it.getAutoStart())
    except Exception as e: out["autostart_err"] = type(e).__name__ + str(e)[:60]
    report["prep3"] = out


def _ready_try(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    it = (getattr(u, "_uiInstMap", None) or {}).get("PanelPrepare")
    out = {}
    if it is None: report["readytry"]="no PanelPrepare"; return
    try:
        r = it.callAllReady(None, 0, None)
        out["called"] = str(r)[:100]
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:100]
    report["readytry"] = out


def _prepare_go(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    it = (getattr(u, "_uiInstMap", None) or {}).get("PanelPrepare")
    out = {}
    if it is None: report["prepgo"]="no panel"; return
    for fn in ("beginFight", "start"):
        f = getattr(it, fn, None)
        if f is None: continue
        try:
            out[fn] = str(f())[:80]
        except Exception as e:
            out[fn + "_err"] = type(e).__name__ + ":" + str(e)[:80]
    report["prepgo"] = out


def _assist6(report):
    out = {}
    am = sys.modules.get("ui.autoassist.AssistMgr")
    c = getattr(am, "AssistMgr", None)
    inst = c.instance()
    try: out["isOpen_191"] = str(inst.isOpen(191))
    except Exception as e: out["e"] = type(e).__name__
    f = getattr(inst, "add_assist", None)
    co = getattr(f, "__code__", None)
    if co is not None:
        out["add_assist_names"] = [str(x) for x in co.co_names][:30]
        out["add_assist_consts"] = [str(x)[:80] for x in co.co_consts][:10]
    f2 = getattr(inst, "isOpenAssist", None)
    out["has_isOpenAssist"] = f2 is not None
    for k in ("open", "isOpen", "open_assist", "openAssist", "start_assist", "do_open", "fetchCurrState"):
        f3 = getattr(inst, k, None)
        if f3 is None: continue
        co3 = getattr(f3, "__code__", None)
        if co3: out["names_" + k] = [str(x) for x in co3.co_names][:15]
    report["assist6"] = out


def _ccui_const(report):
    out = {}
    for mn in list(sys.modules.keys()):
        if mn.endswith("ccui") or mn == "ccui":
            m = sys.modules[mn]
            out[mn] = str(getattr(m, "TOUCH_EVENT_ENDED", None))
            break
    try:
        ccui = sys.modules.get("ccui") or sys.modules.get("cocos2d.ccui")
        out["getattr"] = str(getattr(ccui, "TOUCH_EVENT_ENDED", None))
    except Exception: pass
    g = _g()
    out["has_ccui"] = str(getattr(g, "ccui", None) is not None)
    report["ccuiconst"] = out


def _maze_step(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    out = {"ui": list(insts.keys())[:12]}
    if "PanelPrepare" in insts:
        it = insts["PanelPrepare"]
        try:
            ccui = sys.modules.get("ccui")
            it.callAllReady(None, getattr(ccui, "TOUCH_EVENT_ENDED", 2), None)
            out["ready_called"] = True
        except Exception as e:
            out["ready_err"] = type(e).__name__ + ":" + str(e)[:60]
    elif "SSRKSMMazePanel" in insts:
        p = insts["SSRKSMMazePanel"]
        try:
            if not p.is_auto_open():
                p.maze_auto.on_click_auto(None)
                out["auto_toggled"] = True
            else:
                out["auto_running"] = True
        except Exception as e:
            out["auto_err"] = type(e).__name__ + ":" + str(e)[:60]
    elif "PanelReward" in insts:
        out["reward"] = True
    report["mazestep"] = out


def maze_tick():
    try:
        g = _g()
        if g is None: return
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        if "PanelPrepare" in insts:
            it = insts["PanelPrepare"]
            try:
                ccui = sys.modules.get("ccui")
                it.callAllReady(None, getattr(ccui, "TOUCH_EVENT_ENDED", 2), None)
            except Exception:
                pass
        elif "SSRKSMMazePanel" in insts:
            p = insts["SSRKSMMazePanel"]
            try:
                if not p.is_auto_open():
                    p.maze_auto.on_click_auto(None)
            except Exception:
                pass
    except Exception:
        pass


def _ksm_rpc(report):
    g = _g(); p = getattr(g, "player1", None)
    names = [k for k in dir(p) if ("maze" in k.lower() or "ksm" in k.lower())]
    report["ksmrpc"] = names[:120]


def _ksm_req(report):
    import inspect
    out = {}
    mb = sys.modules.get("module.ssr_ksm.maze.MazeBattleLogic")
    f = getattr(mb, "start_fight", None)
    co = getattr(f, "__code__", None)
    if co:
        out["start_fight_names"] = [str(x) for x in co.co_names]
        out["start_fight_consts"] = [str(x)[:60] for x in co.co_consts][:30]
    g = _g(); p = getattr(g, "player1", None)
    for nm in ("ksm_maze_logic_play_work_fight", "ksm_maze_logic_get_map_info", "ksm_maze_logic_play_use_fan_work", "ksm_maze_logic_active_trigger_event", "ksm_maze_logic_active_trigger_reward_events", "ksm_maze_logic_use_prop"):
        fn = getattr(p, nm, None)
        if fn is None: continue
        try: out[nm + "_sig"] = str(inspect.signature(fn))
        except Exception as e: out[nm + "_sig"] = "err"
        doc = getattr(fn, "__doc__", None)
        out[nm + "_doc"] = str(doc)[:200]
    report["ksmreq"] = out


def _maze_logic_look(report):
    out = {}
    ml = sys.modules.get("module.ssr_ksm.maze.MazeLogic")
    for fn in ("get_cell_action", "get_cell_fight_data", "is_locked_cell", "get_floor_reward"):
        f = getattr(ml, fn, None)
        co = getattr(f, "__code__", None)
        if co is None: continue
        out[fn] = {"args": list(co.co_varnames[:co.co_argcount]), "names": [str(x) for x in co.co_names][:30], "consts": [str(x)[:60] for x in co.co_consts][:15]}
    # activity value dict
    try:
        g = _g(); p = getattr(g, "player1", None)
        m = sys.modules.get("module.ssr_ksm.SSRKSMLogic")
        act = m.get_activity()
        out["act_attrs"] = [k for k in dir(act) if not k.startswith("_")][:60]
        for k in ("value", "values", "data", "maze_data"):
            if hasattr(act, k):
                out["act_" + k] = str(getattr(act, k))[:400]
    except Exception as e:
        out["act_err"] = type(e).__name__ + str(e)[:80]
    report["mazelogiclook"] = out


def _act_vals(report):
    out = {}
    m = sys.modules.get("module.ssr_ksm.SSRKSMLogic")
    act = m.get_activity()
    out["has_get_value"] = hasattr(act, "get_value")
    try:
        import inspect
        out["get_value_sig"] = str(inspect.signature(act.get_value))
    except Exception: pass
    vs = getattr(act, "__dict__", None) or {}
    out["dict_keys"] = [k for k in vs.keys() if "maze" in k.lower() or "value" in k.lower() or "map" in k.lower()]
    try:
        out["comps"] = [str(k) for k in (getattr(act, "comps", None) or {})][:20]
    except Exception: pass
    try:
        comps = getattr(act, "comps", None) or {}
        for k in comps:
            v = comps[k]
            out["comp_" + str(k)] = type(v).__name__
            nm = [a for a in dir(v) if not a.startswith("_")][:40]
            out["compfns_" + str(k)] = nm
    except Exception: pass
    report["actvals"] = out


def _maze_map2(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    out = {"ui": list(insts.keys())[:10]}
    p = insts.get("SSRKSMMazePanel")
    if p is None:
        report["mazemap2"] = out; return
    try: out["auto"] = str(p.is_auto_open())
    except Exception: pass
    mi = getattr(p, "map_info", None) or {}
    mp = mi.get("map") if isinstance(mi, dict) else None
    if isinstance(mp, dict):
        out["floor"] = mp.get("floor"); out["map_id"] = mp.get("map_id")
        ml = sys.modules.get("module.ssr_ksm.maze.MazeLogic")
        rows = []
        from collections import Counter
        acts = Counter()
        for k, c in (mp.get("cells") or {}).items():
            if not isinstance(c, dict): continue
            try: act = ml.get_cell_action(c)
            except Exception: act = "err"
            acts[str(act)] += 1
            rows.append([c.get("x"), c.get("y"), c.get("state"), c.get("work_type"), c.get("work_id"), c.get("event_type"), str(act)])
        out["acts"] = dict(acts)
        out["rows"] = rows[:60]
    report["mazemap2"] = out


def _stop_and_probe(report):
    out = {}
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    # stop auto if panel exists
    p = insts.get("SSRKSMMazePanel")
    if p is not None:
        try:
            ma = getattr(p, "maze_auto", None)
            if ma is not None:
                try: ma.stop()
                except Exception as e: out["stop_err"] = type(e).__name__
            out["after_stop"] = str(p.is_auto_open())
        except Exception as e: out["e2"] = type(e).__name__
    # search strings map_info among ksm modules
    hits = []
    for mn in list(sys.modules.keys()):
        if "ssr_ksm" not in mn.lower(): continue
        m = sys.modules.get(mn)
        try:
            for k, v in vars(m).items():
                co = getattr(v, "__code__", None)
                if co is not None:
                    if "map_info" in co.co_consts: hits.append([mn, k, "const"])
        except Exception: continue
    out["mapinfo_str"] = hits[:20]
    report["stopnp"] = out


def _map_adapter(report):
    import inspect
    out = {}
    m = sys.modules.get("module.ssr_ksm.maze.MazeMapAdapter")
    if m is not None:
        out["fns"] = [k for k in dir(m) if not k.startswith("_")][:60]
        f = getattr(m, "build_render_map_data", None)
        if f is not None:
            try: out["sig"] = str(inspect.signature(f))
            except Exception: pass
            co = getattr(f, "__code__", None)
            out["names"] = [str(x) for x in co.co_names][:40]
            out["consts"] = [str(x)[:80] for x in co.co_consts][:20]
    ml = sys.modules.get("module.ssr_ksm.maze.MazeLogic")
    if ml is not None:
        for fn in ("build_render_map_data", "merge_cells_data"):
            f2 = getattr(ml, fn, None)
            if f2 is None: continue
            co = getattr(f2, "__code__", None)
            try: out[fn + "_sig"] = str(inspect.signature(f2))
            except Exception: pass
            out[fn + "_names"] = [str(x) for x in co.co_names][:30]
            out[fn + "_consts"] = [str(x)[:60] for x in co.co_consts][:20]
    report["mapadapter"] = out


def _stop_auto(report):
    out = {}
    mb = sys.modules.get("module.ssr_ksm.maze.MazeBattleLogic")
    if mb is not None:
        f = getattr(mb, "stop_maze_auto", None)
        try:
            f(); out["stopped"] = True
        except Exception as e: out["err"] = type(e).__name__ + str(e)[:60]
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    out["ui"] = list(insts.keys())[:8]
    report["stopauto"] = out


def _try_fight_rpc(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        r = p.ksm_maze_logic_play_work_fight(7, 2)
        out["ret"] = str(r)[:200]
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:120]
    report["tryfight"] = out


def _fan_look(report):
    out = {}
    for mn, mod in sys.modules.items():
        if "ssr_ksm" not in mn.lower(): continue
        try:
            for k, v in vars(mod).items():
                kl = k.lower()
                if "fan" in kl or "prop" in kl:
                    co = getattr(v, "__code__", None)
                    d = {"kind": "fn" if co else type(v).__name__}
                    if co is not None:
                        d["names"] = [str(x) for x in co.co_names][:25]
                        d["consts"] = [str(x)[:60] for x in co.co_consts][:15]
                    out[mn + "." + k] = d
        except Exception: continue
    report["fanlook"] = out


def _fan2(report):
    out = {}
    c = sys.modules.get("module.ssr_ksm.SSRKSMConst")
    mp = getattr(c, "MazeProps", None)
    if mp is not None:
        out["MazeProps"] = {k: str(v)[:60] for k, v in vars(mp).items() if not k.startswith("_")}
    # who calls play_use_fan_work
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1500]:
                co = getattr(v, "__code__", None)
                if co is not None and any("play_use_fan_work" in str(x) for x in (co.co_names or ())):
                    hits.append([mn, k])
                if isinstance(v, type):
                    for kk, vv in list(vars(v).items())[:200]:
                        c2 = getattr(vv, "__code__", None)
                        if c2 is not None and any("play_use_fan_work" in str(x) for x in (c2.co_names or ())):
                            hits.append([mn + "." + k, kk])
        except Exception: continue
    out["callers"] = hits[:20]
    g = _g(); p = getattr(g, "player1", None)
    try:
        fid = getattr(mp, "FAN_ID", None) if mp is not None else None
        out["FAN_ID"] = str(fid)
        if fid is not None:
            try: out["fan_owned"] = str(p.getCurrency(fid))
            except Exception as e: out["fan_owned_err"] = type(e).__name__ + str(e)[:50]
    except Exception: pass
    report["fan2"] = out


def _fan3(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["fan3"]="no panel"; return
    f = getattr(p, "on_touch_cell", None)
    co = getattr(f, "__code__", None)
    if co is not None:
        out["names"] = [str(x) for x in co.co_names][:40]
        out["consts"] = [str(x)[:60] for x in co.co_consts][:20]
        out["args"] = list(co.co_varnames[:co.co_argcount])
    for k in dir(p):
        if "fan" in k.lower():
            out.setdefault("fanattrs", []).append(k)
    out["choosing_fan"] = str(getattr(p, "choosing_fan", None))
    report["fan3"] = out


def _reward_look(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    out = {}
    for nm in insts.keys():
        if "reward" in nm.lower() or "drop" in nm.lower():
            it = insts[nm]
            out[nm] = {"type": type(it).__name__,
                       "fns": [k for k in dir(it) if callable(getattr(it, k, None)) and not k.startswith("_")][:40],
                       "vars": {k: str(v)[:80] for k, v in vars(it).items() if not k.startswith("__") and len(str(v)) < 120}}
    report["rewardlook"] = out


def _reward2(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    out = {}
    it = insts.get("PanelReward")
    if it is None: report["reward2"]="none"; return
    fns = [k for k in dir(it) if callable(getattr(it, k, None)) and not k.startswith("_")]
    out["rel"] = [k for k in fns if any(w in k.lower() for w in ("close", "confirm", "ok", "next", "sure", "click", "exit"))][:30]
    report["reward2"] = out


def _close_reward(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None: report["closereward"]="none"; return
    for fn in ("onCloseBtnClick", "close"):
        f = getattr(it, fn, None)
        if f is None: continue
        try:
            f(); out[fn] = "ok"
        except Exception as e:
            out[fn] = type(e).__name__ + ":" + str(e)[:60]
        break
    report["closereward"] = out


def _close_reward2(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None: report["closereward2"]="none"; return
    for fn in ("close", "closePanel", "doUICloseAction", "closePanelDelay"):
        f = getattr(it, fn, None)
        if f is None: continue
        try:
            f() if fn != "closePanelDelay" else f(0)
            out[fn] = "ok"; break
        except Exception as e:
            out[fn] = type(e).__name__ + ":" + str(e)[:80]
    report["closereward2"] = out


def _fan4(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["fan4"]="no panel"; return
    for fn in ("on_touch_cell", "on_click_fan", "finish_fan_use", "on_use_fan_cb"):
        f = getattr(p, fn, None)
        if f is None: continue
        co = getattr(f, "__code__", None)
        if co is None: continue
        out[fn] = {"args": list(co.co_varnames[:co.co_argcount]),
                   "names": [str(x) for x in co.co_names],
                   "consts": [str(x)[:50] for x in co.co_consts][:20]}
    report["fan4"] = out


def _fan_try(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["fantry"]="no panel"; return
    try:
        out["fan_remaining"] = str(getattr(p, "fan_uses_remaining", None))
        p.on_click_fan(None)
        out["choosing_fan"] = str(p.choosing_fan)
    except Exception as e:
        out["click_err"] = type(e).__name__ + ":" + str(e)[:80]
    try:
        r = p.on_touch_cell((7, 2), False)
        out["touch"] = str(r)[:80]
    except Exception as e:
        out["touch_err"] = type(e).__name__ + ":" + str(e)[:80]
    out["toast"] = str(getattr(g, "COMMON_UI_LAST_STR", None))
    report["fantry"] = out


def _fan_try2(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["fantry2"]="no panel"; return
    out["choosing_fan"] = str(getattr(p, "choosing_fan", None))
    out["fan_uses_remaining"] = str(getattr(p, "fan_uses_remaining", None))
    # try work_type 2 / 4 cells from map
    mi = getattr(p, "map_info", None) or {}
    mp = mi.get("map") if isinstance(mi, dict) else None
    cand = []
    if isinstance(mp, dict):
        for k, c in (mp.get("cells") or {}).items():
            if isinstance(c, dict) and c.get("work_type") in (2, 4) and c.get("state") == 1:
                cand.append((c.get("x"), c.get("y"), c.get("work_type")))
    out["cand"] = cand[:5]
    for (x, y, wt) in cand[:2]:
        try:
            p.on_touch_cell((x, y), False)
            out["tried_" + str(wt)] = str(x) + "," + str(y)
        except Exception as e:
            out["err"] = type(e).__name__
    out["toast"] = str(getattr(g, "COMMON_UI_LAST_STR", None))
    report["fantry2"] = out


def _fan_try3(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    p = (getattr(u, "_uiInstMap", None) or {}).get("SSRKSMMazePanel")
    out = {}
    if p is None: report["fantry3"]="no panel"; return
    out["choosing_fan"] = str(getattr(p, "choosing_fan", None))
    out["fan_rem"] = str(getattr(p, "fan_uses_remaining", None))
    try:
        p.on_touch_cell((6, 3), False)
        out["touch"] = "ok"
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:80]
    out["toast"] = str(getattr(g, "COMMON_UI_LAST_STR", None))
    report["fantry3"] = out


# ===== restored maze (KSM 寻梦) direct-RPC automation (from earlier session) =====

def _mz_deep(v, d=8):
    try:
        if v is None or isinstance(v, (bool, int, float)):
            return v
        if isinstance(v, str):
            return v[:200]
        if d <= 0:
            return "<" + type(v).__name__ + ">"
        if isinstance(v, dict):
            return {str(k)[:30]: _mz_deep(x, d - 1) for k, x in list(v.items())[:300]}
        if isinstance(v, (list, tuple)):
            return [_mz_deep(x, d - 1) for x in list(v)[:300]]
    except Exception:
        pass
    return "<" + type(v).__name__ + ">"


def _mz_hooks(g):
    try:
        if getattr(g, "_MZ_W", False):
            return
        rp = sys.modules.get("common.rpcdecorator")
        rcls = getattr(rp, "RpcMethod", None)
        if rcls is None:
            return
        _orig = rcls.call
        def _c(self_r, *a, **kw):
            try:
                for x in a:
                    if isinstance(x, dict):
                        try:
                            d0 = _mz_deep(x)
                            setattr(g, "_T_LAST", d0)
                            lg = getattr(g, "_T_LOG", None)
                            if isinstance(lg, list):
                                lg.append(d0)
                                if len(lg) > 30: del lg[:10]
                        except Exception: pass
                if getattr(g, "_MZ_SWALLOW", False):
                    for x in a:
                        if isinstance(x, dict) and ("battleparams" in x or ("teaminfo" in x and x.get("re") == 0)):
                            setattr(g, "_MZ_REPLY", True)
                            try: setattr(g, "_T_REPLY", True)
                            except Exception: pass
                            try: setattr(g, "_T_BID", _mz_deep(x))
                            except Exception: pass
                            return None
                for x in a:
                    if isinstance(x, dict):
                        inf = x.get("info")
                        if isinstance(inf, dict) and isinstance(inf.get("map"), dict):
                            setattr(g, "_MZ_MAP", _mz_deep(inf.get("map")))
            except Exception:
                pass
            return _orig(self_r, *a, **kw)
        rcls.call = _c
        setattr(g, "_MZ_W", True)
    except Exception:
        pass


def _mz_send(p, name, params):
    try:
        p.callServerMethod(name, params, iscache=False)
    except Exception:
        pass


def mz_tick():
    try:
        g = _g()
        if g is None: return
        try: setattr(g, "_MZ_TICKS", int(getattr(g, "_MZ_TICKS", 0)) + 1)
        except Exception: pass
        if not getattr(g, "_MZ_ON", False):
            return
        p = getattr(g, "player1", None)
        if p is None:
            return
        _mz_hooks(g)
        st = getattr(g, "_MZ_ST", None) or "get_map"
        ph = getattr(g, "_MZ_PH", "ready")
        t = time.time()
        if st == "get_map":
            if int(getattr(g, "_MZ_PASS", 0)) >= int(getattr(g, "_MZ_MAXF", 6)):
                setattr(g, "_MZ_ST", "done")
                return
            setattr(g, "_MZ_MAP", None)
            setattr(g, "_MZ_SENT", False)
            _mz_send(p, "ksm_maze_logic.get_map_info", {})
            setattr(g, "_MZ_T", t)
            setattr(g, "_MZ_ST", "wait_map")
            return
        if st == "wait_map":
            m = getattr(g, "_MZ_MAP", None)
            if isinstance(m, dict) or t - getattr(g, "_MZ_T", 0) > 1.0:
                if not isinstance(m, dict):
                    setattr(g, "_MZ_ST", "done")
                    return
                cells = [k for k, v in (m.get("cells") or {}).items()
                         if isinstance(v, dict) and v.get("state") == 1]
                setattr(g, "_MZ_CELLS", cells)
                setattr(g, "_MZ_IDX", 0)
                setattr(g, "_MZ_FLOOR", m.get("floor"))
                if not cells:
                    setattr(g, "_MZ_ST", "done")
                    return
                setattr(g, "_MZ_ST", "clearing")
                setattr(g, "_MZ_PH", "ready")
                setattr(g, "_MZ_PASS", int(getattr(g, "_MZ_PASS", 0)) + 1)
            return
        if st == "clearing":
            cells = getattr(g, "_MZ_CELLS", []) or []
            idx = int(getattr(g, "_MZ_IDX", 0))
            if idx >= len(cells):
                setattr(g, "_MZ_ST", "get_map")
                return
            c = cells[idx]
            try:
                x, y = [int(v) for v in str(c).split("_")]
            except Exception:
                setattr(g, "_MZ_IDX", idx + 1)
                return
            if ph == "ready":
                setattr(g, "_MZ_REPLY", False)
                setattr(g, "_MZ_SWALLOW", True)
                _mz_send(p, "ksm_maze_logic.play_work_fight", {"x": x, "y": y})
                setattr(g, "_MZ_PH", "started")
                setattr(g, "_MZ_T", t)
            elif ph == "started":
                if getattr(g, "_MZ_REPLY", False) or t - getattr(g, "_MZ_T", 0) > 0.8:
                    tmpl = {"mode": 9703, "battle_id": 0, "is_win": True,
                            "begin_time": time.time() - 30, "total_time": time.time(),
                            "detail": {"battleMode": 9703, "battleParam": None, "battle_id": 0,
                                       "round": 1, "total_damage": 2000000,
                                       "total_battle_time": 10, "real_battle_time": 5}}
                    _mz_send(p, "on_client_battle_end", tmpl)
                    _mz_send(p, "query_show_reward", {"cmd": 998})
                    _mz_send(p, "ksm_maze_logic.active_trigger_event", {"x": x, "y": y})
                    idx2 = idx + 1
                    try:
                        burst = int(getattr(g, "_MZ_BURST", 1)) - 1
                    except Exception:
                        burst = 0
                    while burst > 0 and idx2 < len(cells):
                        try:
                            bx, by = [int(v) for v in str(cells[idx2]).split("_")]
                        except Exception:
                            break
                        _mz_send(p, "ksm_maze_logic.play_work_fight", {"x": bx, "y": by})
                        _mz_send(p, "on_client_battle_end", tmpl)
                        _mz_send(p, "query_show_reward", {"cmd": 998})
                        _mz_send(p, "ksm_maze_logic.active_trigger_event", {"x": bx, "y": by})
                        idx2 += 1
                        burst -= 1
                    setattr(g, "_MZ_IDX", idx2)
                    if idx2 < len(cells):
                        try:
                            nx, ny = [int(v) for v in str(cells[idx2]).split("_")]
                        except Exception:
                            nx = ny = None
                        if nx is not None:
                            setattr(g, "_MZ_REPLY", False)
                            setattr(g, "_MZ_SWALLOW", True)
                            _mz_send(p, "ksm_maze_logic.play_work_fight", {"x": nx, "y": ny})
                            setattr(g, "_MZ_PH", "started")
                            setattr(g, "_MZ_T", t)
                            return
                    setattr(g, "_MZ_PH", "ready")
                    setattr(g, "_MZ_ST", "get_map")
            return
    except Exception:
        pass


def _mz_start(report):
    g = _g()
    if g is None:
        report["mzstart"] = "no g"; return
    _mz_hooks(g)
    for k, v in (("_MZ_ON", True), ("_MZ_ST", None), ("_MZ_PH", "ready"), ("_MZ_PASS", 0),
                 ("_MZ_MAXF", 6), ("_MZ_CELLS", []), ("_MZ_IDX", 0), ("_MZ_MAP", None),
                 ("_MZ_SWALLOW", False), ("_MZ_REPLY", False)):
        try: setattr(g, k, v)
        except Exception: pass
    report["mzstart"] = "on"


def _mz_stop(report):
    g = _g()
    if g is None:
        report["mzstop"] = "no g"; return
    try: setattr(g, "_MZ_ON", False); setattr(g, "_MZ_ST", None); setattr(g, "_MZ_SWALLOW", False)
    except Exception: pass
    report["mzstop"] = "off"


def _mz_info(report):
    g = _g()
    report["mzinfo"] = {k: str(getattr(g, k, None))[:120] for k in
                        ("_MZ_ON", "_MZ_ST", "_MZ_PH", "_MZ_PASS", "_MZ_IDX", "_MZ_FLOOR", "_MZ_REPLY", "_MZ_TICKS")}


def _mz_burst4(report):
    g = _g()
    try: setattr(g, "_MZ_BURST", 4)
    except Exception: pass
    report["mzburst"] = getattr(g, "_MZ_BURST", None)


def _mz_burst_cfg(report):
    g = _g()
    cfg = _load_json("mz_cfg.json") or {}
    try:
        b = int(cfg.get("burst", 4))
    except Exception:
        b = 4
    try: setattr(g, "_MZ_BURST", b)
    except Exception: pass
    try:
        mf = int(cfg.get("maxf", 50))
        setattr(g, "_MZ_MAXF", mf)
    except Exception:
        pass
    report["mzcfg"] = b


def _mz_cur(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        out["stamina"] = str(p.getCurrency(261203))
    except Exception as e:
        out["e"] = type(e).__name__
    try:
        out["toast"] = str(getattr(g, "COMMON_UI_LAST_STR", None))
    except Exception: pass
    out["_MZ_REPLY"] = getattr(g, "_MZ_REPLY", None)
    report["mzcur"] = out


def _mz_stam_look(report):
    out = {"hits": []}
    for mn, mod in list(sys.modules.items()):
        if "ssr_ksm" not in mn.lower(): continue
        try:
            for k, v in vars(mod).items():
                kl = k.lower()
                if any(w in kl for w in ("stamina", "strength", "ticket", "ticket", "energy")):
                    co = getattr(v, "__code__", None)
                    out["hits"].append([mn, k, ("fn" if co else type(v).__name__), str(v)[:80]])
        except Exception: continue
    report["mzstam"] = out["hits"][:40]


def _mz_ticket(report):
    out = {}
    m = sys.modules.get("module.ssr_ksm.SSRKSMLogic")
    if m is not None:
        for fn in ("check_manual_maze_ticket", "offer_maze_ticket_buy"):
            f = getattr(m, fn, None)
            co = getattr(f, "__code__", None)
            if co:
                out[fn] = {"names": [str(x) for x in co.co_names][:30], "consts": [str(x)[:60] for x in co.co_consts][:15]}
        c = None
        for k in ("SSRKSMConst",):
            c = getattr(m, k, None)
        if c is not None:
            out["const"] = [k for k in dir(c) if not k.startswith("_")][:60]
    report["mzticket"] = out


def _srv_cur(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        cm = sys.modules.get("com.const")
        cid = getattr(cm, "CurrencyId", None)
        if cid is not None:
            names = [k for k in dir(cid) if not k.startswith("_")]
            out["cur_names"] = names[:60]
            for k in names:
                v = getattr(cid, k)
                if isinstance(v, int) and ("JADE" in k.upper() or "HUNYU" in k.upper() or "SOUL" in k.upper() or "STRENGTH" in k.upper() or "STAMINA" in k.upper()):
                    try: out[k] = [v, str(p.getCurrency(v))]
                    except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + str(e)[:60]
    report["srvcur"] = out


def _srv_cur2(report):
    out = []
    for mn, mod in list(sys.modules.items()):
        if "const" not in mn.lower(): continue
        try:
            for k, v in vars(mod).items():
                if "urrency" in k:
                    out.append([mn, k, type(v).__name__, str(v)[:80]])
        except Exception: continue
    report["srvcur2"] = out[:20]


def _srv_cur3(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        ct = sys.modules.get("com.const").CurrencyType
        names = [k for k in dir(ct) if not k.startswith("_")][:80]
        out["names"] = names
        for k in names:
            v = getattr(ct, k)
            if isinstance(v, int):
                try: out[k] = str(p.getCurrency(v))
                except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + str(e)[:60]
    report["srvcur3"] = out


def _srv_cur4(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        ct = sys.modules.get("com.const").CurrencyType
        for k in dir(ct):
            if k.startswith("_"): continue
            v = getattr(ct, k)
            if isinstance(v, int) and any(w in k.upper() for w in ("JADE", "YU", "GOU", "SOUL")):
                try: out[k] = [v, str(p.getCurrency(v))]
                except Exception: pass
    except Exception as e: out["e"] = str(e)[:50]
    report["srvcur4"] = out


def _srv_jade(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    for k in dir(p):
        kl = k.lower()
        if any(w in kl for w in ("jade", "gouyu", "souljade", "hunyu", "magatama")):
            try:
                v = getattr(p, k)
                if callable(v) and not isinstance(v, (int, float, str, dict, list)): continue
                out[k] = str(v)[:100]
            except Exception: pass
    for i in (1, 2, 3):
        try: out["getCurrency_%d" % i] = str(p.getCurrency(i))
        except Exception: pass
    report["srvjade"] = out


def _srv_curall(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    fns = [k for k in dir(p) if "currency" in k.lower() or "money" in k.lower()]
    out["fns"] = fns[:30]
    for fn in ("getAllCurrency", "get_currency_dict", "getCurrencyDict"):
        f = getattr(p, fn, None)
        if f is None: continue
        try:
            v = f()
            out[fn] = str(v)[:500]
        except Exception as e: out[fn + "err"] = type(e).__name__ + str(e)[:40]
    report["srvcurall"] = out


def _srv_cur5(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        c = getattr(p, "currency", None)
        out["type"] = type(c).__name__
        if isinstance(c, dict):
            ks = list(c.keys())[:20]
            out["sample"] = {str(k): str(c[k])[:40] for k in ks}
            out["n"] = len(c)
    except Exception as e: out["e"] = type(e).__name__ + str(e)[:40]
    report["srvcur5"] = out


def _srv_ctnames(report):
    out=[]
    try:
        ct = sys.modules.get("com.const").CurrencyType
        out = [k for k in dir(ct) if not k.startswith("_")]
    except Exception as e:
        out = ["err " + type(e).__name__]
    report["ctnames"] = out


# ===== authorized private-server validation tests (minimal, one request at a time) =====

def _cur_snap():
    try:
        p = getattr(_g(), "player1", None)
        return dict(getattr(p, "currency", {}) or {})
    except Exception:
        return {}


def _cur_diff(a, b):
    out = {}
    try:
        for k in set(a) | set(b):
            try:
                d = int(b.get(k, 0)) - int(a.get(k, 0))
            except Exception:
                d = 0
            if d:
                out[str(k)] = d
    except Exception:
        pass
    return out


def _srv_tmpl(bid=0):
    return {"mode": 9703, "battle_id": bid, "is_win": True,
            "begin_time": time.time() - 30, "total_time": time.time(),
            "detail": {"battleMode": 9703, "battleParam": None, "battle_id": bid,
                       "round": 1, "total_damage": 2000000,
                       "total_battle_time": 10, "real_battle_time": 5}}


def srv_tick():
    try:
        g = _g()
        if g is None:
            return
        st = getattr(g, "_T_ST", None)
        if st is None:
            return
        p = getattr(g, "player1", None)
        _mz_hooks(g)
        t = time.time()
        if st == "pick":
            u = getattr(g, "uiMgr", None)
            insts = getattr(u, "_uiInstMap", None) or {}
            panel = insts.get("SSRKSMMazePanel")
            x = y = None
            if panel is not None:
                mi = getattr(panel, "map_info", None) or {}
                mp = mi.get("map") if isinstance(mi, dict) else None
                if isinstance(mp, dict):
                    for k, c in (mp.get("cells") or {}).items():
                        if isinstance(c, dict) and c.get("state") == 1 and c.get("work_type") in (1, 2):
                            x, y = c.get("x"), c.get("y")
                            break
            if x is None:
                setattr(g, "_T_OUT", {"err": "no cell"})
                setattr(g, "_T_ST", None)
                return
            setattr(g, "_T_XY", [x, y])
            setattr(g, "_T_C0", _cur_snap())
            setattr(g, "_T_REPLY", False)
            setattr(g, "_MZ_SWALLOW", True)
            _mz_send(p, "ksm_maze_logic.play_work_fight", {"x": x, "y": y})
            setattr(g, "_T_ST", "f_reply")
            setattr(g, "_T_T", t)
            return
        if st == "f_reply":
            if getattr(g, "_T_REPLY", False) or t - getattr(g, "_T_T", 0) > 1.5:
                last = getattr(g, "_T_LAST", None)
                bid = 0
                if isinstance(last, dict):
                    bp = last.get("battleparams")
                    if isinstance(bp, dict) and bp.get("battle_id") is not None:
                        bid = bp.get("battle_id")
                    elif last.get("battle_id") is not None:
                        bid = last.get("battle_id")
                setattr(g, "_T_BID0", bid)
                setattr(g, "_T_FIGHT_REPLY", last)
                c1 = _cur_snap()
                setattr(g, "_T_C1", c1)
                setattr(g, "_T_D_FIGHT", _cur_diff(getattr(g, "_T_C0", {}), c1))
                _mz_send(p, "on_client_battle_end", _srv_tmpl(bid))
                setattr(g, "_T_ST", "end1")
                setattr(g, "_T_T", t)
            return
        if st == "end1":
            if t - getattr(g, "_T_T", 0) > 0.8:
                c2 = _cur_snap()
                setattr(g, "_T_C2", c2)
                setattr(g, "_T_D_END1", _cur_diff(getattr(g, "_T_C1", {}), c2))
                _mz_send(p, "on_client_battle_end", _srv_tmpl(getattr(g, "_T_BID0", 0)))
                setattr(g, "_T_ST", "end2")
                setattr(g, "_T_T", t)
            return
        if st == "end2":
            if t - getattr(g, "_T_T", 0) > 0.8:
                c3 = _cur_snap()
                setattr(g, "_T_C3", c3)
                setattr(g, "_T_D_END2", _cur_diff(getattr(g, "_T_C2", {}), c3))
                x, y = getattr(g, "_T_XY")
                _mz_send(p, "ksm_maze_logic.active_trigger_event", {"x": x, "y": y})
                setattr(g, "_T_ST", "trig")
                setattr(g, "_T_T", t)
            return
        if st == "trig":
            if t - getattr(g, "_T_T", 0) > 0.6:
                c4 = _cur_snap()
                setattr(g, "_T_D_TRIG", _cur_diff(getattr(g, "_T_C3", {}), c4))
                setattr(g, "_MZ_SWALLOW", False)
                setattr(g, "_MZ_MAP", None)
                _mz_send(p, "ksm_maze_logic.get_map_info", {})
                setattr(g, "_T_ST", "map")
                setattr(g, "_T_T", t)
            return
        if st == "map":
            m = getattr(g, "_MZ_MAP", None)
            if isinstance(m, dict) or t - getattr(g, "_T_T", 0) > 1.5:
                res = {}
                x, y = getattr(g, "_T_XY")
                if isinstance(m, dict):
                    res["cell_after"] = (m.get("cells") or {}).get("%s_%s" % (x, y))
                    res["floor"] = m.get("floor")
                res.update({"xy": getattr(g, "_T_XY"), "bid": getattr(g, "_T_BID0"),
                            "fight_reply": getattr(g, "_T_FIGHT_REPLY"),
                            "d_fight": getattr(g, "_T_D_FIGHT"),
                            "d_end1": getattr(g, "_T_D_END1"),
                            "d_end2": getattr(g, "_T_D_END2"),
                            "d_trig": getattr(g, "_T_D_TRIG")})
                setattr(g, "_T_OUT", res)
                setattr(g, "_T_ST", None)
            return
    except Exception as e:
        try:
            setattr(_g(), "_T_OUT", {"err": type(e).__name__ + ":" + str(e)[:100]})
            setattr(_g(), "_T_ST", None)
        except Exception:
            pass


def _srv_t_start(report):
    g = _g()
    for k, v in (("_T_ST", "pick"), ("_T_OUT", None), ("_T_LAST", None),
                 ("_T_REPLY", False), ("_T_BID0", 0)):
        try: setattr(g, k, v)
        except Exception: pass
    report["srvstart"] = "on"


def _srv_t_result(report):
    report["srvt"] = getattr(_g(), "_T_OUT", None)


def _open_maze(report):
    g = _g()
    m = sys.modules.get("module.ssr_ksm.SSRKSMLogic")
    out = {}
    try:
        f = getattr(m, "open_maze", None)
        out["called"] = str(f())[:80] if f else "missing"
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:80]
    u = getattr(g, "uiMgr", None)
    out["ui"] = [str(k) for k in (getattr(u, "_uiInstMap", None) or {}).keys()]
    report["openmaze"] = out


def _find_hun12(report):
    mods = [m for m in sys.modules.keys() if any(w in m.lower() for w in ("hun", "rune", "yuhun", "huntwelve"))][:40]
    out = {"mods": mods[:40]}
    p = getattr(_g(), "player1", None)
    names = [k for k in dir(p) if ("hun" in k.lower() or "rune" in k.lower())][:60]
    out["p"] = names[:60]
    report["hun12"] = out


def _rune_api(report):
    import inspect
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    for nm in [k for k in dir(p) if "dungeon_rune" in k.lower()]:
        f = getattr(p, nm, None)
        try: out[nm] = str(inspect.signature(f))
        except Exception: out[nm] = "?"
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1200]:
                co = getattr(v, "__code__", None)
                if co is not None and any("dungeon_rune_attack" in str(x) for x in (co.co_names or ())):
                    hits.append([mn, k])
        except Exception: continue
    out["callers"] = hits[:15]
    report["runeapi"] = out


def _rune_mods(report):
    out = {"mods": [m for m in sys.modules.keys() if ("rune" in m.lower() or "dungeon" in m.lower())][:60]}
    report["runemods"] = out


def _rune2(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    dm = sys.modules.get("avatarmembers.DungeonMember")
    if dm is not None:
        out["dm"] = [k for k in dir(dm) if not k.startswith("_")][:60]
    try:
        dr = sys.modules.get("com.data.cdata.dungeon_rune")
        dd = getattr(dr, "data", None) or getattr(dr, "info", None) or getattr(dr, "bin_data", None)
        out["dr_type"] = type(dd).__name__
        s2 = str(dd)
        out["dr_head"] = s2[:600]
    except Exception as e:
        out["dr_err"] = type(e).__name__ + str(e)[:60]
    for k in ("dungeon_rune_attack", "dungeon_rune_attack_result"):
        f = getattr(p, k, None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out[k + "_names"] = [str(x) for x in co.co_names][:20]
    report["rune2"] = out


def _rune3(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    for k in ("dungeon_rune_attack", "dungeon_rune_attack_result"):
        f = getattr(p, k, None)
        co = getattr(f, "__code__", None)
        if co is None: continue
        out[k] = {"consts": [str(x)[:80] for x in co.co_consts if not hasattr(x, "co_code")][:20],
                  "names": [str(x) for x in co.co_names][:20]}
    report["rune3"] = out


def _rune4(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        dr = sys.modules.get("com.data.cdata.dungeon_rune")
        dd = getattr(dr, "bin_data", None) or getattr(dr, "data", None) or getattr(dr, "info", None)
        ks = list(dd.keys()) if hasattr(dd, "keys") else None
        out["keys"] = [str(k)[:40] for k in (ks or [])][:30]
        for k in (ks or [])[:5]:
            try: out["v_" + str(k)[:20]] = str(dd.get(k) if hasattr(dd, "get") else dd[k])[:200]
            except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + str(e)[:60]
    try:
        out["floor_num"] = str(getattr(p, "dungeon_rune_floor_num", None))
    except Exception: pass
    report["rune4"] = out


def _rune5(report):
    out = {}
    try:
        dr = sys.modules.get("com.data.cdata.dungeon_rune")
        dd = getattr(dr, "bin_data", None) or getattr(dr, "data", None) or getattr(dr, "info", None)
        for k in ("11", "12", "13", "101", "102", "103", "1001", "1002", "1003", "1004", "2001", "2002", "2003", "2004", "2005"):
            try:
                v = dd.get(k) if hasattr(dd, "get") else dd[k]
                if v is not None:
                    out[k] = {"floor_num": v.get("floor_num") if hasattr(v, "get") else None,
                              "name": str(v.get("name", ""))[:30] if hasattr(v, "get") else None}
            except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + str(e)[:60]
    report["rune5"] = out


def _rune6(report):
    out = {}
    try:
        dr = sys.modules.get("com.data.cdata.dungeon_rune")
        dd = getattr(dr, "bin_data", None) or getattr(dr, "data", None) or getattr(dr, "info", None)
        ks = list(dd.keys())
        for k in ks:
            try:
                v = dd.get(k) if hasattr(dd, "get") else dd[k]
                fn = v.get("floor_num") if hasattr(v, "get") else None
                out[str(k)] = fn
            except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + str(e)[:60]
    report["rune6"] = out


def _rune7(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1200]:
                co = getattr(v, "__code__", None)
                if co is not None and any("dungeon_rune_attack_result" in str(x) for x in (co.co_names or ())):
                    hits.append([mn, k])
                if isinstance(v, type):
                    for kk, vv in list(vars(v).items())[:200]:
                        c2 = getattr(vv, "__code__", None)
                        if c2 is not None and any("dungeon_rune_attack_result" in str(x) for x in (c2.co_names or ())):
                            hits.append([mn + "." + k, kk])
        except Exception: continue
    report["rune7"] = hits[:20]


def _rune8(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    for k in ("dungeon_rune_attack", "dungeon_rune_attack_result"):
        f = getattr(p, k, None)
        co = getattr(f, "__code__", None)
        if co is None: continue
        out[k] = {"varnames": [str(x) for x in co.co_varnames[:20]],
                  "consts": [str(x)[:60] for x in co.co_consts if not hasattr(x, "co_code")][:30],
                  "names": [str(x) for x in co.co_names][:30],
                  "doc": (co.co_consts[0] if co.co_consts and isinstance(co.co_consts[0], str) else "")}
    report["rune8"] = out


def _rune9(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1200]:
                co = getattr(v, "__code__", None)
                if co is not None and any(isinstance(c, str) and "dungeon_rune_attack_result" in c for c in (co.co_consts or ())):
                    hits.append([mn, k])
        except Exception: continue
    report["rune9"] = hits[:20]


def _rune10(report):
    out = {}
    m = sys.modules.get("scenemembers.RuneFbScene")
    if m is not None:
        out["cls"] = [k for k in dir(m) if not k.startswith("_")][:60]
        for k in dir(m):
            if "result" in k.lower() or "win" in k.lower() or "end" in k.lower():
                out["hit_" + k] = str(type(getattr(m, k, None)).__name__)
    report["rune10"] = out


def _rune11(report):
    out = {}
    m = sys.modules.get("scenemembers.RuneFbScene")
    c = getattr(m, "RuneFbScene", None)
    if c is not None:
        out["methods"] = [k for k in dir(c) if not k.startswith("_")][:80]
        for k in out["methods"]:
            if any(w in k.lower() for w in ("result", "win", "end", "reward")):
                f = getattr(c, k, None)
                co = getattr(f, "__code__", None)
                if co is not None:
                    out["m_" + k] = {"names": [str(x) for x in co.co_names][:25], "consts": [str(x)[:60] for x in co.co_consts][:12]}
    report["rune11"] = out


def _rune12(report):
    m = sys.modules.get("scenemembers.RuneFbScene")
    c = getattr(m, "RuneFbScene", None)
    f = getattr(c, "callServerFinishBattle", None) if c else None
    co = getattr(f, "__code__", None)
    out = {}
    if co is not None:
        out = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
               "names": [str(x) for x in co.co_names][:30],
               "consts": [str(x)[:70] for x in co.co_consts][:20]}
    report["rune12"] = out


def _rune13(report):
    out = {}
    m = sys.modules.get("mapworld.map_new.RuneLevelLogic")
    if m is None:
        out["mod"] = "not loaded"
        out["cand"] = [k for k in sys.modules if "RuneLevelLogic" in k][:10]
    else:
        out["fns"] = [k for k in dir(m) if not k.startswith("_")][:60]
        for k in out["fns"]:
            if any(w in k.lower() for w in ("finish", "battle", "result", "attack")):
                f = getattr(m, k)
                co = getattr(f, "__code__", None)
                if co is not None:
                    out["m_" + k] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                                     "names": [str(x) for x in co.co_names][:25],
                                     "consts": [str(x)[:60] for x in co.co_consts][:15]}
    report["rune13"] = out


def _rune14(report):
    m = sys.modules.get("mapworld.map_new.RuneLevelLogic")
    f = getattr(m, "call_when_battle_finish", None)
    co = getattr(f, "__code__", None)
    out = {}
    if co is not None:
        out = {"varnames": [str(x) for x in co.co_varnames],
               "names": [str(x) for x in co.co_names],
               "consts": [repr(c)[:120] for c in co.co_consts][:20]}
    report["rune14"] = out


def _rune_test(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        info = getattr(p, "prefab_info", None) or {}
        tms = info.get("prefab_teams") or {}
        heroes = []
        for tid, tv in tms.items():
            if tv.get("name") == "【魂王】18s":
                heroes = list(tv.get("hero_list") or [])
                break
        out["heroes"] = heroes
        setattr(g, "_RT_C0", _cur_snap())
        setattr(g, "_T_LAST", None)
        r = p.dungeon_rune_attack_result(102, True, heroes)
        out["ret"] = str(r)[:120]
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:120]
    report["runetest"] = out


def _rune_test2(report):
    g = _g()
    out = {"diff": _cur_diff(getattr(g, "_RT_C0", {}), _cur_snap()),
           "last": getattr(g, "_T_LAST", None)}
    report["runetest2"] = out


def _rune_test3(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    u = getattr(g, "uiMgr", None)
    out["ui_before"] = [str(k) for k in (getattr(u, "_uiInstMap", None) or {}).keys()][:10]
    try:
        setattr(g, "_T_LAST", None)
        r = p.dungeon_rune_attack(102)
        out["ret"] = str(r)[:120]
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:120]
    out["ui_after"] = [str(k) for k in (getattr(u, "_uiInstMap", None) or {}).keys()][:12]
    out["last"] = getattr(g, "_T_LAST", None)
    report["runetest3"] = out


def _rune_test4(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    u = getattr(g, "uiMgr", None)
    out["ui"] = [str(k) for k in (getattr(u, "_uiInstMap", None) or {}).keys()][:12]
    info = getattr(p, "prefab_info", None) or {}
    tms = info.get("prefab_teams") or {}
    heroes = []
    for tid, tv in tms.items():
        if tv.get("name") == "【魂王】18s":
            heroes = list(tv.get("hero_list") or []); break
    out["heroes"] = len(heroes)
    setattr(g, "_RT_C0", _cur_snap())
    setattr(g, "_T_LAST", None)
    try:
        r = p.dungeon_rune_attack_result(102, True, heroes)
        out["ret"] = str(r)[:100]
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:100]
    out["last"] = getattr(g, "_T_LAST", None)
    report["runetest4"] = out


def _rune_rec(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        if not getattr(g, "_RR_W", False):
            setattr(g, "_RR_W", True)
            setattr(g, "_RR_LOG", [])
            orig = p.callServerMethodDeprecated
            def _w(name, params=None, *a, **kw):
                try:
                    nm = str(name)
                    if "dungeon_rune" in nm:
                        lg = getattr(g, "_RR_LOG")
                        if len(lg) < 50:
                            lg.append([round(time.time(), 2), nm, str(params)[:400]])
                except Exception:
                    pass
                return orig(name, params, *a, **kw)
            setattr(p, "callServerMethodDeprecated", _w)
            out["wrapped"] = True
        out["log"] = getattr(g, "_RR_LOG", None)
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:80]
    report["runerec"] = out


def _rune_ready(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    out = {"ui": list(insts.keys())[:12]}
    it = insts.get("PanelPrepare")
    if it is None:
        report["runeready"] = out; return
    try:
        ccui = sys.modules.get("ccui")
        it.callAllReady(None, getattr(ccui, "TOUCH_EVENT_ENDED", 2), None)
        out["called"] = True
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:80]
    report["runeready"] = out


def _rune_rec2(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        if not getattr(g, "_RR2_W", False):
            setattr(g, "_RR2_W", True)
            setattr(g, "_RR2_LOG", [])
            cls = type(p)
            orig = getattr(cls, "dungeon_rune_attack_result")
            def _w(self, *a, **kw):
                try:
                    lg = getattr(g, "_RR2_LOG")
                    if len(lg) < 50:
                        lg.append(str(a)[:600] + " kw=" + str(kw)[:200])
                except Exception:
                    pass
                return orig(self, *a, **kw)
            setattr(cls, "dungeon_rune_attack_result", _w)
            out["wrapped"] = True
        out["log"] = getattr(g, "_RR2_LOG", None)
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:80]
    report["runerec2"] = out


def _rune_replay(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    heroes = list(getattr(g, "_RR2_LOG") and [] or [])
    # rebuild heroes from last captured payload text
    log = getattr(g, "_RR2_LOG", []) or []
    args = None
    if log:
        try:
            t = log[-1]
            import ast as _ast
            args = _ast.literal_eval(t.split(" kw=")[0])
        except Exception as e:
            out["parse_err"] = type(e).__name__ + str(e)[:60]
    out["args_ok"] = bool(args)
    if args and len(args) == 3:
        d_id, res, hs = args[0], args[1], args[2]
        setattr(g, "_RT_C0", _cur_snap())
        setattr(g, "_T_LAST", None)
        try:
            r = p.dungeon_rune_attack_result(d_id, res, hs)
            out["sent"] = [d_id, res, len(hs)]
        except Exception as e:
            out["err"] = type(e).__name__ + ":" + str(e)[:100]
    report["runereplay"] = out


def rune_tick():
    g = _g()
    if g is None:
        return
    st = getattr(g, "_RU_ST", None)
    if st is None:
        return
    t = time.time()
    try:
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        p = getattr(g, "player1", None)
        if st == "1":
            log = getattr(g, "_RR2_LOG", []) or []
            if not log:
                setattr(g, "_RU_OUT", {"err": "no captured args"}); setattr(g, "_RU_ST", None); return
            try:
                import ast as _ast
                args = _ast.literal_eval(log[-1].split(" kw=")[0])
            except Exception as e:
                setattr(g, "_RU_OUT", {"err": "parse " + type(e).__name__}); setattr(g, "_RU_ST", None); return
            setattr(g, "_RU_ARGS", args)
            try:
                p.dungeon_rune_attack(102)
            except Exception as e:
                setattr(g, "_RU_OUT", {"err": type(e).__name__ + str(e)[:60]}); setattr(g, "_RU_ST", None); return
            setattr(g, "_RU_ST", "2"); setattr(g, "_RU_T", t)
            return
        if st == "2":
            if ("PanelCombat" in insts) or t - getattr(g, "_RU_T", 0) > 3.0:
                args = getattr(g, "_RU_ARGS")
                try:
                    p.dungeon_rune_attack_result(args[0], args[1], args[2])
                    sent = True
                except Exception as e:
                    sent = type(e).__name__ + ":" + str(e)[:60]
                setattr(g, "_RU_OUT", {"sent_at_combat": sent, "ui_at_send": list(insts.keys())[:8]})
                setattr(g, "_RU_ST", "3"); setattr(g, "_RU_T", t)
            return
        if st == "3":
            if t - getattr(g, "_RU_T", 0) > 3.0:
                out = getattr(g, "_RU_OUT", {}) or {}
                out["ui_3s_after"] = list(insts.keys())[:10]
                setattr(g, "_RU_OUT", out)
                setattr(g, "_RU_ST", None)
            return
    except Exception as e:
        try: setattr(g, "_RU_OUT", {"err": type(e).__name__ + ":" + str(e)[:80]}); setattr(g, "_RU_ST", None)
        except Exception: pass


def _rune_abort_start(report):
    g = _g()
    try: setattr(g, "_RU_ST", "1"); setattr(g, "_RU_OUT", None)
    except Exception: pass
    report["runeabort"] = "started"


def _rune_abort_result(report):
    report["runeabort"] = getattr(_g(), "_RU_OUT", None)


def _tlog_clear(g):
    try: setattr(g, "_T_LOG", [])
    except Exception: pass


def _tlog_report(report):
    g = _g()
    lg = getattr(g, "_T_LOG", None)
    report["tlog"] = (lg or [])[-5:]


def _rune_heroes(g):
    g_ = g
    log = getattr(g_, "_RR2_LOG", []) or []
    if log:
        try:
            import ast as _ast
            a = _ast.literal_eval(log[0].split(" kw=")[0])
            return a[2]
        except Exception:
            pass
    return []


def _rt_iswin_false(report):
    g = _g(); p = getattr(g, "player1", None)
    hs = _rune_heroes(g)
    _tlog_clear(g)
    setattr(g, "_RT_C0", _cur_snap())
    try:
        r = p.dungeon_rune_attack_result(102, {"iswin": False}, hs)
        report["rt"] = {"test": "iswin_false", "heroes": len(hs), "ret": str(r)[:60]}
    except Exception as e:
        report["rt"] = {"err": type(e).__name__ + ":" + str(e)[:80]}


def _rt_did_999(report):
    g = _g(); p = getattr(g, "player1", None)
    hs = _rune_heroes(g)
    _tlog_clear(g)
    setattr(g, "_RT_C0", _cur_snap())
    try:
        r = p.dungeon_rune_attack_result(999, {"iswin": True}, hs)
        report["rt"] = {"test": "did_999", "ret": str(r)[:60]}
    except Exception as e:
        report["rt"] = {"err": type(e).__name__ + ":" + str(e)[:80]}


def _rt_did_0(report):
    g = _g(); p = getattr(g, "player1", None)
    hs = _rune_heroes(g)
    _tlog_clear(g)
    setattr(g, "_RT_C0", _cur_snap())
    try:
        r = p.dungeon_rune_attack_result(0, {"iswin": True}, hs)
        report["rt"] = {"test": "did_0", "ret": str(r)[:60]}
    except Exception as e:
        report["rt"] = {"err": type(e).__name__ + ":" + str(e)[:80]}


def _rt_multi(report):
    g = _g(); p = getattr(g, "player1", None)
    hs = _rune_heroes(g)
    _tlog_clear(g)
    setattr(g, "_RT_C0", _cur_snap())
    out = {}
    try:
        out["a1"] = str(p.dungeon_rune_attack(102))[:40]
        out["a2"] = str(p.dungeon_rune_attack(102))[:40]
        out["r1"] = str(p.dungeon_rune_attack_result(102, {"iswin": True}, hs))[:40]
        out["r2"] = str(p.dungeon_rune_attack_result(102, {"iswin": True}, hs))[:40]
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:80]
    report["rt"] = {"test": "multi", "out": out}


def _yao_search(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1500]:
                sv = str(v)[:200]
                if "曜之阁" in sv:
                    hits.append([mn, k, sv[:80]])
        except Exception: continue
    mods = [m for m in sys.modules.keys() if any(w in m.lower() for w in ("yao", "yaozhi", "yaozhige"))][:20]
    report["yao"] = {"hits": hits[:20], "mods": mods}


def _yao_data(report):
    out = {}
    for mn in ("module.shop.yzg_const", "ui.shop.skill_effect_new.data.static.yzg_item_static_data"):
        m = sys.modules.get(mn)
        if m is None: out[mn] = "not loaded"; continue
        out[mn] = [k for k in dir(m) if not k.startswith("_")][:60]
    # find yzg config modules
    out["yzg_mods"] = [m for m in sys.modules.keys() if "yzg" in m.lower()][:20]
    report["yaodata"] = out


def _yao_items(report):
    out = {}
    m = sys.modules.get("ui.shop.skill_effect_new.data.static.yzg_item_static_data")
    if m is not None:
        for nm in ("DATA_YAO_ITEM_SHOP", "DATA_YAO_QIWU_SHOP", "DATA_YAO_SHOP"):
            d = getattr(m, nm, None)
            try:
                dd = d.data if hasattr(d, "data") else d
                out[nm] = "type=" + type(dd).__name__ + " n=" + str(len(dd) if hasattr(dd, "__len__") else "?")
            except Exception as e:
                out[nm] = "err " + type(e).__name__
    # search skin data for heroId 13
    try:
        sk = sys.modules.get("com.data.cdata.skin")
        dd = getattr(sk, "data", None)
        out["skin_type"] = type(dd).__name__
        try:
            h = dd[13]
            out["skin13"] = str(h)[:600]
        except Exception as e:
            out["skin13_err"] = type(e).__name__ + str(e)[:60]
    except Exception as e:
        out["sk_err"] = type(e).__name__
    report["yaoitems"] = out


def _yao_items2(report):
    out = {}
    try:
        sk = sys.modules.get("com.data.cdata.skin").data[13]
        out["names"] = [str(x) for x in (sk.get("name") or [])]
        out["skin"] = [str(x) for x in (sk.get("skin") or [])]
        out["item"] = [str(x) for x in (sk.get("item") or [])]
        out["way"] = [str(x)[:40] for x in (sk.get("way") or [])]
    except Exception as e:
        out["e1"] = type(e).__name__ + str(e)[:80]
    try:
        m = sys.modules.get("ui.shop.skill_effect_new.data.static.yzg_item_static_data")
        d = getattr(m, "DATA_YAO_SHOP", None)
        dd = d.data if hasattr(d, "data") else d
        rows = []
        for k, v in dd.items():
            sv = str(v)
            if "博雅" in sv or "zhujue04" in sv or "4104" in sv:
                rows.append([str(k), sv[:150]])
        out["yao_hits"] = rows[:20]
    except Exception as e:
        out["e2"] = type(e).__name__ + str(e)[:80]
    report["yaoitems2"] = out


def _yao_items3(report):
    out = {}
    try:
        m = sys.modules.get("ui.shop.skill_effect_new.data.static.yzg_item_static_data")
        d = getattr(m, "DATA_YAO_SHOP", None)
        dd = d.data if hasattr(d, "data") else d
        rows = []
        for k, v in dd.items():
            sv = str(v)
            if "'hero_id': 13" in sv or "923007" in sv or "923011" in sv:
                rows.append([str(k), sv[:200]])
        out["hits13"] = rows[:30]
    except Exception as e:
        out["e"] = type(e).__name__ + str(e)[:60]
    g = _g(); p = getattr(g, "player1", None)
    try:
        out["p_yzg"] = [k for k in dir(p) if "yzg" in k.lower() or "yaozhi" in k.lower()][:20]
    except Exception: pass
    report["yaoitems3"] = out


def _yao_mods(report):
    mods = [m for m in sys.modules.keys() if ("skill_effect_new" in m or "yzg" in m.lower() or "yaozhige" in m.lower() or "yao_shop" in m.lower())]
    report["yaomods"] = mods[:40]
    # find ownership-ish functions
    fn_hits = []
    for mn in mods[:40]:
        m = sys.modules.get(mn)
        if m is None: continue
        for k in dir(m):
            if k.startswith("_"): continue
            kl = k.lower()
            if any(w in kl for w in ("own", "have", "is_unlock", "is_lock", "bought", "bought", "is_get")):
                fn_hits.append([mn, k])
    report["yaomods2"] = fn_hits[:30]


def _yao_shop_look(report):
    out = {}
    for mn in ("ui.shop.skill_effect_new.data.dynamic.shop_panel_dynamic_data", "ui.shop.skill_effect_new.data.static.yzg_item_static_data", "com.data.cdata.yao_shop"):
        m = sys.modules.get(mn)
        if m is None: out[mn] = "missing"; continue
        out[mn] = [k for k in dir(m) if not k.startswith("_")][:50]
    report["yaoshop"] = out


def _skin_state(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    names = [k for k in dir(p) if "skin" in k.lower()][:40]
    out["skin_attrs"] = names
    for k in names:
        try:
            v = getattr(p, k)
            if isinstance(v, (dict, list, set, int, str)):
                out[k] = str(v)[:200]
        except Exception: pass
    report["skinstatus"] = out


def _skin_state2(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    names = [k for k in dir(p) if any(w in k.lower() for w in ("own_skin", "skin_own", "skin_list", "skin_ids", "have_skin", "skins", "converted_skin"))]
    out["names"] = names
    for k in names:
        try: out[k] = str(getattr(p, k))[:300]
        except Exception: pass
    # hero 13
    try:
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0)) == 13:
                    out["hero13"] = {"uid": u,
                                     "skinid": str(getattr(h, "skinid", None)),
                                     "skin_list": str(getattr(h, "skinList", None))[:200],
                                     "attrs": [k for k in dir(h) if "skin" in k.lower()][:15]}
                    break
            except Exception: pass
    except Exception: pass
    report["skinstatus2"] = out


def _skin_funcs(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:800]:
                if isinstance(v, type):
                    continue
                kl = str(k).lower()
                if ("skin" in kl) and any(w in kl for w in ("own", "have", "unlock", "is_", "check")):
                    hits.append([mn, k])
        except Exception: continue
    report["skinfns"] = hits[:40]


def _skin_check_look(report):
    h = sys.modules.get("com.utils.helpers")
    out = {}
    for fn in ("checkSkin", "is_skin_item"):
        f = getattr(h, fn, None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out[fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                       "names": [str(x) for x in co.co_names][:30],
                       "consts": [str(x)[:60] for x in co.co_consts][:15]}
    report["skincheck"] = out


def _skin_own_check(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    cur = getattr(p, "currency", {}) or {}
    for cid in (410413, 410412, 410411, 410410):
        out[str(cid)] = str(cur.get(cid))
        out["c_" + str(cid)] = str(cur.get(str(cid)))
    # count how many 41xx skins owned
    try:
        owned = [k for k in cur if isinstance(k, str) and k.isdigit() and 410000 <= int(k) < 420000 and cur.get(k)]
        out["owned_41x_sample"] = owned[:10]
        out["owned_41x_n"] = len(owned)
    except Exception as e:
        out["e"] = type(e).__name__
    report["skinown"] = out


def _find_skin_store(report):
    g = _g(); p = getattr(g, "player1", None)
    hits = []
    try:
        for k, v in vars(p).items():
            try:
                sv = str(v)
                if "410401" in sv or "410413" in sv:
                    hits.append([k, type(v).__name__, sv[:150]])
            except Exception: pass
    except Exception as e:
        hits.append(["err", type(e).__name__, str(e)[:80]])
    report["skinstore"] = hits[:15]


def _skin_change_look(report):
    h = sys.modules.get("com.utils.helpers")
    out = {}
    for fn in ("hero_change_skin",):
        f = getattr(h, fn, None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out[fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                       "names": [str(x) for x in co.co_names][:30],
                       "consts": [str(x)[:60] for x in co.co_consts][:15]}
    report["skinchg"] = out


def _skin_names_all(report):
    g = _g(); p = getattr(g, "player1", None)
    ns = [k for k in dir(p) if "skin" in k.lower()]
    report["skinnames"] = ns


def _shopdyn_look(report):
    m = sys.modules.get("ui.shop.skill_effect_new.data.dynamic.shop_panel_dynamic_data")
    out = {}
    c = getattr(m, "ShopPanelDynamicData", None) if m else None
    if c is not None:
        out["cls"] = [k for k in dir(c) if not k.startswith("_")][:60]
        for k in out["cls"]:
            if any(w in k.lower() for w in ("own", "have", "get", "buy", "unlock")):
                f = getattr(c, k, None)
                co = getattr(f, "__code__", None)
                if co is not None:
                    out["m_" + k] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                                     "names": [str(x) for x in co.co_names][:20]}
    report["shopdyn"] = out


def _yzg_own_look(report):
    m = sys.modules.get("ui.shop.skill_effect_new.data.dynamic.shop_panel_dynamic_data")
    c = getattr(m, "ShopPanelDynamicData", None) if m else None
    out = {}
    if c is None: report["yzgown"] = "no cls"; return
    for k in ("has_hero_all", "is_yzg_sold_out", "get_yzg_shop_data"):
        f = getattr(c, k, None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out[k] = {"names": [str(x) for x in co.co_names][:30],
                      "consts": [str(x)[:60] for x in co.co_consts][:15]}
    report["yzgown"] = out


def _shopmgr_look(report):
    m = sys.modules.get("ui.ShopManager")
    if m is None:
        out = "not loaded"
    else:
        c = getattr(m, "ShopManager", None)
        out = {"module": [k for k in dir(m) if not k.startswith("_")][:40],
               "cls": [k for k in dir(c) if not k.startswith("_")][:90] if c else None}
    report["shopmgr"] = out


def _shopmgr2(report):
    m = sys.modules.get("ui.ShopManager")
    out = {}
    c = getattr(m, "ShopManager", None) if m else None
    if c is None: report["shopmgr2"]="no"; return
    for k in ("getNormalShopItemRemainNum",):
        f = getattr(c, k, None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out[k] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                      "names": [str(x) for x in co.co_names][:25],
                      "consts": [str(x)[:60] for x in co.co_consts][:15]}
    inst = None
    try: inst = c.getInstance()
    except Exception as e: out["e"] = type(e).__name__
    if inst is not None:
        vs = {kk: str(vv)[:100] for kk, vv in vars(inst).items() if not kk.startswith("__") and len(str(vv)) < 200}
        out["inst_vars"] = vs
    report["shopmgr2"] = out


def _find_skin_owned(report):
    g = _g(); p = getattr(g, "player1", None)
    hits = []
    try:
        for k, v in vars(p).items():
            try:
                sv = str(v)
                if "zhujue04" in sv:
                    hits.append([k, type(v).__name__, sv[:200]])
            except Exception: pass
    except Exception as e:
        hits.append(["err", type(e).__name__, str(e)[:80]])
    # also look at heroes' dict keys
    out = {"hits": hits[:10]}
    try:
        h13 = None
        for u, h in (getattr(p, "heroes", None) or {}).items():
            if int(getattr(h, "heroId", 0)) == 13:
                h13 = h; break
        if h13 is not None:
            out["h13_vars"] = [k for k in vars(h13).keys()][:60]
            out["h13_skin"] = str(getattr(h13, "skinid", None)) + " / " + str(getattr(h13, "skinList", None))
    except Exception as e:
        out["e2"] = type(e).__name__
    report["skinowned"] = out


def _skillequip_look(report):
    m = sys.modules.get("ui.shop.skill_effect_new.SkillEffectEquipConfirmPanel")
    out = {}
    if m is None: report["equip"]="no module"; return
    c = getattr(m, "SkillEffectEquipConfirmPanel", None)
    if c is not None:
        out["cls"] = [k for k in dir(c) if not k.startswith("_")][:60]
        for k in out["cls"]:
            if any(w in k.lower() for w in ("confirm", "equip", "wear", "use", "click")):
                f = getattr(c, k, None)
                co = getattr(f, "__code__", None)
                if co is not None:
                    out["m_" + k] = {"names": [str(x) for x in co.co_names][:20],
                                     "consts": [str(x)[:50] for x in co.co_consts][:10]}
    report["equip"] = out


def _skilleffect_fns(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:600]:
                co = getattr(v, "__code__", None)
                if co is not None and any("skill_effect" in str(x).lower() for x in (co.co_names or ())):
                    hits.append([mn, k])
        except Exception: continue
    report["skilleffectfns"] = hits[:30]


def _pvp_look(report):
    g = _g(); u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    out = {"ui": list(insts.keys())[:12]}
    it = insts.get("PanelReward")
    if it is not None:
        out["reward_cls"] = type(it).__name__
        vs = {}
        for k, v in vars(it).items():
            if k.startswith("__"): continue
            sv = str(v)
            if len(sv) < 150: vs[k] = sv
        out["reward_vars"] = vs
        fns = [k for k in dir(it) if callable(getattr(it, k, None)) and not k.startswith("_")]
        out["reward_fns"] = [k for k in fns if any(w in k.lower() for w in ("close", "confirm", "next", "sure", "ok"))][:20]
    out["toast"] = str(getattr(g, "COMMON_UI_LAST_STR", None))
    out["mz_swallow"] = getattr(g, "_MZ_SWALLOW", None)
    report["pvplook"] = out




def _battle_engine_look(report):
    g = _g()
    out = {}
    le = getattr(g, "localBattleEngine", None)
    out["engine"] = type(le).__name__ if le is not None else None
    out["battleMode"] = str(getattr(g, "battleMode", None))
    out["preBattleMode"] = str(getattr(g, "preBattleMode", None))
    sc = getattr(getattr(g, "sceneMgr", None), "gameScene", None)
    out["scene"] = type(sc).__name__ if sc is not None else None
    out["scene_mod"] = getattr(type(sc), "__module__", None) if sc is not None else None
    u = getattr(g, "uiMgr", None)
    out["ui"] = [str(k) for k in (getattr(u, "_uiInstMap", None) or {}).keys()][:12]
    report["battlelook"] = out


def _bm35(report):
    out = {}
    g = _g()
    bm = None
    for mn, mod in list(sys.modules.items()):
        if not mn.endswith("const") and "const" not in mn.lower(): continue
        c = getattr(mod, "BattleMode", None)
        if c is not None: bm = c; out["mod"] = mn; break
    if bm is not None:
        for k in dir(bm):
            if k.startswith("_"): continue
            v = getattr(bm, k)
            if v in (35, 1010) or "DOUJI" in k.upper() or "PVP" in k.upper():
                out[k] = str(v)
    report["bm35"] = out


def _pvp_rpc(report):
    g = _g(); p = getattr(g, "player1", None)
    ns = [k for k in dir(p) if any(w in k.lower() for w in ("pvp", "douji", "doufa", "battle_end", "battle_result"))]
    report["pvprpc"] = ns[:60]


def _pvp_scene_search(report):
    mods = [m for m in sys.modules.keys() if any(w in m.lower() for w in ("pvp", "douji", "doufa", "duel"))][:40]
    eng = [m for m in sys.modules.keys() if "engine" in m.lower() and any(w in m.lower() for w in ("pvp","douji","battle"))][:20]
    report["pvpscene"] = {"mods": mods, "eng": eng}


def _battle_scenes(report):
    mods = [m for m in sys.modules.keys() if "battlescene" in m.lower() or ("scene" in m.lower() and "pvp" in m.lower())]
    report["battlescenes"] = mods[:40]
    g = _g()
    out = {}
    for k in dir(g):
        if "battleengine" in k.lower() or "localbattle" in k.lower():
            try: out[k] = type(getattr(g, k)).__name__
            except Exception: pass
    report["battleengines"] = out


def _pvp_scene_base(report):
    out = {}
    for mn in ("scenemembers.PvpSceneBase", "scenemembers.DouFaPvpScene", "scenemembers.FriendPvpScene"):
        m = sys.modules.get(mn)
        if m is None: continue
        c = None
        for k in dir(m):
            if k.endswith("Scene") or k.endswith("Base"):
                v = getattr(m, k)
                if isinstance(v, type): c = v; break
        if c is None: continue
        fns = [k for k in dir(c) if callable(getattr(c, k, None)) and not k.startswith("_")]
        out[mn] = {"cls": c.__name__, "pick": [k for k in fns if any(w in k.lower() for w in ("finish", "battle_end", "result", "local", "server", "callserver"))][:20]}
    report["pvpscenebase"] = out


def _suit_mods(report):
    ms = [m for m in sys.modules.keys() if any(w in m.lower() for w in ("equip", "suit", "yuhun", "soul_"))][:60]
    report["suitmods"] = ms


def _suit_data(report):
    out = {}
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        dd = None
        for a in ("data", "bin_data", "info"):
            v = getattr(m, a, None)
            if v is not None:
                dd = v; out["attr"] = a; break
        out["type"] = type(dd).__name__
        out["len"] = len(dd) if dd is not None else None
        ks = list(dd.keys())[:5] if hasattr(dd, "keys") else None
        out["keys5"] = [str(k) for k in (ks or [])]
        if ks:
            out["sample"] = {str(k): str(dd.get(k) if hasattr(dd, "get") else dd[k])[:300] for k in ks[:2]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["suitdata"] = out


def _suit_list(report):
    out = []
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        dd = getattr(m, "data")
        for k, v in dd.items():
            row = {}
            for f in ("suit_n", "suit_num", "suit_attr_list", "suitAttrDesc", "type", "suit_type", "suit_card_list"):
                try: row[f] = v.get(f)
                except Exception: pass
            out.append([str(k), [str(x)[:80] for x in (row.get("suit_attr_list") or [])], str(row.get("suit_n"))[:30], str(row.get("suit_num")), str(row.get("type", row.get("suit_type", "")))[:20]])
    except Exception as e:
        out.append(["err", type(e).__name__ + str(e)[:60]])
    report["suitlist"] = out


def _suit_full(report):
    out = {}
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        dd = getattr(m, "data")
        for k in ("300010",):
            v = dd.get(k)
            out[k] = {kk: str(vv)[:500] for kk, vv in v.items()}
        for k, v in dd.items():
            if "破势" in str(v.get("suit_n", "")):
                out["poshi"] = k
                out["poshi_v"] = {kk: str(vv)[:500] for kk, vv in v.items()}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["suitfull"] = out


def _suit_full2(report):
    out = {}
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        dd = getattr(m, "data")
        for k, v in dd.items():
            ks = str(k)
            if ks == "300010":
                out["zaocai"] = {kk: str(vv)[:600] for kk, vv in v.items()}
            if "破势" in str(v.get("suit_n", "")):
                out["poshi_id"] = ks
                out["poshi"] = {kk: str(vv)[:600] for kk, vv in v.items()}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["suitfull2"] = out


def _equip_cdata(report):
    ms = [m for m in sys.modules.keys() if m.startswith("com.data.cdata") and any(w in m.lower() for w in ("equip", "yuhun", "soul", "weapon", "fuhun"))]
    report["equipcdata"] = ms


def _equip_tables(report):
    out = {}
    for mn in ("com.data.cdata.equip_init", "com.data.cdata.equip_attr", "com.data.cdata.equip_upgrade", "com.data.cdata.equip_fold"):
        try:
            m = sys.modules.get(mn)
            dd = getattr(m, "data", None)
            if dd is None:
                out[mn] = "no data"; continue
            ks = list(dd.keys())
            out[mn] = {"n": len(ks), "k5": [str(k)[:30] for k in ks[:6]],
                       "samples": {}}
            for k in ks[:2]:
                try: out[mn]["samples"][str(k)] = str(dd.get(k) if hasattr(dd, "get") else dd[k])[:600]
                except Exception as e: out[mn]["samples"][str(k)] = "err"
        except Exception as e:
            out[mn] = "ERR " + type(e).__name__
    report["equiptables"] = out


def _yuhun_sel(report):
    out = {}
    try:
        m = sys.modules.get("com.data.cdata.global_yuhun_select_config")
        dd = getattr(m, "data", None)
        out["type"] = type(dd).__name__
        out["n"] = len(dd) if dd is not None else None
        ks = list(dd.keys())[:5] if hasattr(dd, "keys") else []
        out["k5"] = [str(k)[:40] for k in ks]
        for k in ks[:2]:
            try: out["s_" + str(k)[:20]] = str(dd.get(k) if hasattr(dd, "get") else dd[k])[:800]
            except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + str(e)[:60]
    report["yuhunsel"] = out


def _suit_desc_all(report):
    out = []
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        dd = getattr(m, "data")
        for k, v in dd.items():
            name = str(v.get("suit_n", ""))
            sa = v.get("suit_attr_list") or ()
            fl = any(x for x in sa)
            if not fl:
                out.append([str(k), name, str(v.get("suit_num")), str(v.get("suitAttrDesc"))[:260],
                            str(v.get("way"))[:120], str(v.get("type"))])
    except Exception as e:
        out.append(["err", type(e).__name__])
    report["suitdesc"] = out


def _suit_6pc(report):
    out = []
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        dd = getattr(m, "data")
        for k, v in dd.items():
            if int(str(k)) >= 300100:
                out.append([str(k), str(v.get("suit_n")), str(v.get("suit_num")), str(v.get("suit_attr_list"))[:200],
                            str(v.get("suitAttrDesc"))[:200], str(v.get("type"))])
    except Exception as e:
        out.append(["err", type(e).__name__ + str(e)[:50]])
    report["suit6"] = out


def _yuhun_recommend(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        if "yuhun" not in mn.lower() and "equip" not in mn.lower(): continue
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:500]:
                kl = str(k).lower()
                if any(w in kl for w in ("recommend", "suggest", "preset", "advice")):
                    hits.append([mn, k])
        except Exception: continue
    report["yuhunrec"] = hits[:30]


def _eq_sample(report):
    g = _g(); p = getattr(g, "player1", None)
    inv = getattr(p, "inventory", None) or {}
    out = {}
    n = 0
    for k, v in inv.items():
        try:
            if int(getattr(v, "_qua", 0)) != 6: continue
            if int(getattr(v, "_strongLevel", 0)) != 15: continue
            out[str(k)] = {"equipId": getattr(v, "_equipId", None), "suitId": getattr(v, "_suitId", None),
                           "qua": getattr(v, "_qua", None), "lvl": getattr(v, "_strongLevel", None),
                           "base_rindex": getattr(v, "_base_rindex", None),
                           "baseAttrRate": getattr(v, "_baseAttrRate", None),
                           "strengthenedBaseAttrValue": str(getattr(v, "_strengthenedBaseAttrValue", None))[:60],
                           "rattr": str(getattr(v, "_rattr", None))[:200],
                           "randAttrRates": str(getattr(v, "_randAttrRates", None))[:200],
                           "attrs": str(vars(v).keys())[:400]}
            n += 1
            if n >= 2: break
        except Exception: pass
    out["inv_n"] = len(inv)
    report["eqsample"] = out


def _eq_sample2(report):
    g = _g(); p = getattr(g, "player1", None)
    inv = getattr(p, "inventory", None) or {}
    out = {}
    for k, v in list(inv.items())[:1]:
        try:
            out["type"] = type(v).__name__
            out["vars"] = {kk: str(vv)[:80] for kk, vv in vars(v).items() if not kk.startswith("__")}
            out["dir"] = [x for x in dir(v) if not x.startswith("__")][:120]
        except Exception as e:
            out["e"] = type(e).__name__ + str(e)[:60]
    # count by qua-ish attr
    from collections import Counter
    c = Counter()
    for k, v in list(inv.items())[:50]:
        try:
            c[str(getattr(v, "_qua", "NA"))] += 1
        except Exception: pass
    out["qua_counter"] = dict(c)
    report["eqsample2"] = out


def _eq_sample3(report):
    g = _g(); p = getattr(g, "player1", None)
    inv = getattr(p, "inventory", None) or {}
    out = {}
    for k, v in list(inv.items())[:1]:
        try:
            ns = [x for x in dir(v) if not x.startswith("__")]
            out["type"] = type(v).__name__
            out["dir"] = ns
            out["vals"] = {}
            for x in ns:
                if x.startswith("_") and not x.startswith("__"):
                    try: out["vals"][x] = str(getattr(v, x))[:100]
                    except Exception: pass
        except Exception as e:
            out["e"] = type(e).__name__ + str(e)[:60]
    report["eqsample3"] = out


def _eq_levels(report):
    g = _g(); p = getattr(g, "player1", None)
    inv = getattr(p, "inventory", None) or {}
    from collections import Counter
    c = Counter(); c2 = Counter()
    for k, v in inv.items():
        try:
            c[str(getattr(v, "_strongLevel", "NA"))] += 1
            c2[str(getattr(v, "_equipId", "NA"))] += 1
        except Exception: pass
    report["eqlevels"] = {"lvl": dict(c), "equipid_top": c2.most_common(12)}


# ===== add 4 maxed sets for every 御魂 suit (plan: suit_equips_plan.json) =====
_SN_BASEIDS = (110006, 120006, 130006, 140006, 150006, 160006)


def _suitnew_tick():
    try:
        g = _g()
        if g is None:
            return
        if getattr(g, "_SN_DONE", False):
            return
        p = getattr(g, "player1", None)
        inv = getattr(p, "inventory", None)
        if inv is None:
            return
        plan = _load_json("suit_equips_plan.json")
        items = (plan or {}).get("items") or []
        if not items:
            return
        tmpl = getattr(g, "_SN_TMPL", None)
        if not isinstance(tmpl, dict):
            tmpl = {}
            for k, v in inv.items():
                try:
                    eidv = int(getattr(v, "_equipId", 0))
                except Exception:
                    continue
                if eidv in _SN_BASEIDS:
                    tmpl.setdefault(eidv, k)
            setattr(g, "_SN_TMPL", tmpl)
        i = int(getattr(g, "_SN_I", 0))
        t0 = time.time()
        while i < len(items) and time.time() - t0 < 0.08:
            rec = items[i]
            eid, suit, slot, bidx, bval, vals = rec
            i += 1
            if eid in inv:
                continue
            tk = tmpl.get(_SN_BASEIDS[int(slot) - 1])
            t = inv.get(tk) if tk else None
            try:
                if t is None:
                    em = sys.modules.get("com.Equip")
                    ecls = getattr(em, "Equip", None)
                    if ecls is None:
                        continue
                    ne = ecls(eid, _SN_BASEIDS[int(slot) - 1])
                else:
                    ne = copy.copy(t)
                ne._uid = eid
                ne._equipId = _SN_BASEIDS[int(slot) - 1]
                ne._suitId = int(suit)
                ne._qua = 6
                ne._strongLevel = 0
                ne._base_rindex = _RIDX[int(slot)].get(int(bidx), 0)
                ne._baseAttrRate = 1.0
                ne._exp = 0
                ne._lock = False
                ne._garbage = False
                ne._inHero = False
                pairs = []
                sums = {}
                for ai, val in enumerate(vals):
                    if val and float(val) > 0:
                        nm = _ATTRS[ai]
                        rt = float(val) / _CAPS[ai]
                        pairs.append([nm, rt])
                        sums[nm] = sums.get(nm, 0.0) + rt
                ne._rattr = pairs
                ne._randAttrRates = sums
                for a in ("_attrDict", "_randomAttrDict", "_baseAttrDict", "_init_dict"):
                    try: setattr(ne, a, None)
                    except Exception: pass
                ne._lazy_initialized = False
                try: ne.setStrongLevel(15)
                except Exception: pass
                try: ne._strengthenedBaseAttrValue = float(bval)
                except Exception: pass
                for a in ("_attrDict", "_randomAttrDict", "_baseAttrDict", "_init_dict"):
                    try: setattr(ne, a, None)
                    except Exception: pass
                ne._lazy_initialized = False
                inv[eid] = ne
            except Exception:
                continue
        setattr(g, "_SN_I", i)
        if i >= len(items):
            setattr(g, "_SN_DONE", True)
    except Exception:
        pass


def _suitnew_start(report):
    g = _g()
    try:
        setattr(g, "_SN_I", 0)
        setattr(g, "_SN_DONE", False)
        setattr(g, "_SN_TMPL", None)
        report["suitnew"] = "start"
    except Exception:
        report["suitnew"] = "err"


def _suitnew_stat(report):
    g = _g()
    p = getattr(g, "player1", None)
    inv = getattr(p, "inventory", None) or {}
    report["suitnew"] = {"i": getattr(g, "_SN_I", None), "done": getattr(g, "_SN_DONE", None),
                         "inv": len(inv)}


def _suitnew_check(report):
    g = _g(); p = getattr(g, "player1", None)
    inv = getattr(p, "inventory", None) or {}
    plan = _load_json("suit_equips_plan.json") or {}
    items = plan.get("items") or []
    out = {"n": len(items), "samples": []}
    for rec in items[:12]:
        eid = rec[0]
        e = inv.get(eid)
        if e is None:
            out["samples"].append([eid, "missing"]); continue
        try:
            out["samples"].append({"uid": eid, "suit": getattr(e, "_suitId", None),
                                    "lvl": getattr(e, "_strongLevel", None),
                                    "base": str(e.baseAttrName) if hasattr(e, "baseAttrName") else None,
                                    "baseVal": str(e.baseAttrValue)[:60] if hasattr(e, "baseAttrValue") else None,
                                    "attrs": str(e.getAttrDict())[:200] if hasattr(e, "getAttrDict") else None})
        except Exception as ex:
            out["samples"].append([eid, "err " + type(ex).__name__])
    report["suitnewcheck"] = out


def _team_dump(report):
    g = _g(); p = getattr(g, "player1", None)
    info = getattr(p, "prefab_info", None) or {}
    tms = info.get("prefab_teams") or {}
    glist = info.get("prefab_team_group_list") or []
    groups = info.get("prefab_team_groups") or {}
    out = {"n": len(tms), "glist": [str(x) for x in glist][:30],
           "groups": {str(k): (v.get("name") if isinstance(v, dict) else str(v)[:40]) for k, v in list(groups.items())[:30]},
           "teams": []}
    for tid, tv in tms.items():
        try:
            out["teams"].append({"id": str(tid), "name": str(tv.get("name")),
                                  "hero_list": list(tv.get("hero_list") or []),
                                  "hero_num": tv.get("hero_num"),
                                  "group": str(tv.get("group", tv.get("group_id", "")))[:30],
                                  "last_use_time": tv.get("last_use_time"),
                                  "hunling_id": str(tv.get("hunling_id", "")),
                                  "shss": str(tv.get("shss", "")),
                                  "keys": list(tv.keys())[:30]})
        except Exception as e:
            out["teams"].append({"id": str(tid), "err": type(e).__name__})
    report["teamdump"] = out


def _pr_dump(report):
    g = _g()
    u = getattr(g, "uiMgr", None)
    insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None:
        report["prdump"] = "no panel"; return
    try:
        vs = {}
        for k, v in vars(it).items():
            if k.startswith("__"): continue
            sv = str(v)
            if len(sv) < 200: vs[k] = sv
        out["vars"] = vs
    except Exception as e:
        out["e"] = type(e).__name__
    out["fns"] = [k for k in dir(it) if callable(getattr(it, k, None)) and not k.startswith("_")][:40]
    out["attrs2"] = [k for k in dir(it) if "reward" in k.lower() or "data" in k.lower() or "confirm" in k.lower()][:30]
    report["prdump"] = out


def _pr_code(report):
    g = _g()
    u = getattr(g, "uiMgr", None); insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None: report["prcode"]="none"; return
    c = type(it)
    out["cls"] = c.__name__ + " @ " + str(getattr(c, "__module__", ""))
    for fn in ("checkFinishBattle", "callServerFinishBattle", "check_auto_quit", "can_guide_yard_btn", "onCloseBtnClick"):
        f = getattr(c, fn, None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out[fn] = {"names": [str(x) for x in co.co_names][:25], "consts": [str(x)[:60] for x in co.co_consts][:12]}
    comp = getattr(it, "pvpRewardComp", None)
    if comp is not None:
        try:
            out["comp_cls"] = type(comp).__name__
            out["comp_vars"] = {k: str(v)[:120] for k, v in vars(comp).items() if not k.startswith("__")}
        except Exception: pass
    report["prcode"] = out


def _pr_state(report):
    g = _g()
    u = getattr(g, "uiMgr", None); insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None: report["prstate"]="none"; return
    c = type(it)
    out["cur"] = getattr(it, "_curState", None)
    out["cls_attrs"] = [k for k in dir(c) if not k.startswith("_") and any(w in k.lower() for w in ("state", "show", "drop", "exp"))][:40]
    out["cls_priv"] = [k for k in dir(c) if k.startswith("_") and any(w in k.lower() for w in ("state", "show", "drop"))][:40]
    out["has_showstates"] = [k for k in dir(c) if "showDrop" in k or "showExp" in k]
    gm = getattr(g, "battleMode", None)
    out["battleMode"] = str(gm)
    sc = getattr(g, "currGameScene", None) or getattr(g, "gameScene", None)
    out["scene"] = type(sc).__name__ if sc is not None else None
    out["myCampId"] = str(getattr(sc, "myCampId", None)) if sc is not None else None
    report["prstate"] = out


def _pvp_finish_code(report):
    out = {}
    for mn in ("scenemembers.PvpSceneBase", "scenemembers.DouFaPvpScene"):
        m = sys.modules.get(mn)
        if m is None: out[mn]="none"; continue
        c = None
        for k in dir(m):
            v = getattr(m, k)
            if isinstance(v, type) and ("Scene" in k or "Base" in k):
                c = v; break
        if c is None: continue
        f = getattr(c, "callServerFinishBattle", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out[mn] = {"names": [str(x) for x in co.co_names][:30], "consts": [str(x)[:60] for x in co.co_consts][:15]}
    report["pvpfincode"] = out


def _pr_methods(report):
    g = _g(); u = getattr(g, "uiMgr", None); insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None: report["prmeth"]="none"; return
    c = type(it)
    out["all"] = [k for k in dir(c) if not k.startswith("_")][:120]
    for fn in ("enterState", "enterStateShowDrops"):
        f = getattr(c, fn, None); co = getattr(f, "__code__", None)
        if co is not None:
            out[fn] = {"names": [str(x) for x in co.co_names][:30], "consts": [str(x)[:60] for x in co.co_consts][:15]}
    report["prmeth"] = out


def _pr_more(report):
    g = _g(); u = getattr(g, "uiMgr", None); insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None: report["prmore"]="none"; return
    for k in ("_curState", "stateReflectList", "finishChecked", "expInfoList", "dropItemList",
              "pvpScore", "pvpHonour", "pvpHonourMax", "pvpMsjHonour"):
        try: out[k] = str(getattr(it, k, None))[:200]
        except Exception: pass
    for fn in ("enterStateShowDrops", "enterStateShowExp", "enterStateShowMvp"):
        f = getattr(type(it), fn, None); co = getattr(f, "__code__", None)
        if co is not None:
            out[fn] = {"names": [str(x) for x in co.co_names][:25], "consts": [str(x)[:50] for x in co.co_consts][:10]}
    report["prmore"] = out


def _pr_tryclose(report):
    g = _g(); u = getattr(g, "uiMgr", None); insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None: report["prtry"]="none"; return
    try:
        ccui = sys.modules.get("ccui")
        it.onCloseBtnClick(None, getattr(ccui, "TOUCH_EVENT_ENDED", 2), None)
        out["called"] = True
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:120]
    try: out["ui"] = list((getattr(u, "_uiInstMap", None) or {}).keys())[:8]
    except Exception: pass
    report["prtry"] = out


def _pr_close2(report):
    g = _g(); u = getattr(g, "uiMgr", None); insts = getattr(u, "_uiInstMap", None) or {}
    it = insts.get("PanelReward")
    out = {}
    if it is None: report["prclose"]="none"; return
    try:
        it.close()
        out["called"] = True
    except Exception as e:
        out["err"] = type(e).__name__ + ":" + str(e)[:120]
    try: out["ui"] = list((getattr(u, "_uiInstMap", None) or {}).keys())[:8]
    except Exception: pass
    report["prclose"] = out


def _rlog_hook(report):
    g = _g()
    if getattr(g, "_RLOG_W", False):
        report["rlog"] = "already"
        return
    rp = sys.modules.get("common.rpcdecorator")
    rcls = getattr(rp, "RpcMethod", None)
    if rcls is None:
        report["rlog"] = "no cls"; return
    _orig = rcls.call
    try: setattr(g, "_RLOG", [])
    except Exception: pass
    def _c(s, *a, **kw):
        try:
            lg = getattr(g, "_RLOG", None)
            if isinstance(lg, list) and len(lg) < 400:
                nm = ""
                for attr in ("name", "__name__", "rpc_name", "method_name"):
                    try:
                        v = getattr(s, attr, None)
                        if v:
                            nm = str(v); break
                    except Exception: pass
                if not nm:
                    try:
                        nm = str(getattr(s, "__dict__", {}))[:120]
                    except Exception:
                        nm = type(s).__name__
                args = []
                for x in a:
                    if isinstance(x, dict):
                        args.append(("dict:" + ",".join(list(x.keys())[:8])))
                    else:
                        args.append(str(x)[:60])
                lg.append([round(time.time(), 2), str(nm)[:120], args[:4]])
        except Exception:
            pass
        return _orig(s, *a, **kw)
    rcls.call = _c
    setattr(g, "_RLOG_W", True)
    report["rlog"] = "on"


def _rlog_read(report):
    g = _g()
    report["rlog"] = (getattr(g, "_RLOG", None) or [])[-80:]


def _pvp_cb_code(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    for fn in ("on_sync_pvp_result", "open_rewardPanel"):
        f = getattr(p, fn, None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out[fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                       "names": [str(x) for x in co.co_names][:30],
                       "consts": [str(x)[:70] for x in co.co_consts][:20]}
    report["pvpcb"] = out


def _pvp_cb_code2(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    for fn in ("on_sync_pvp_result", "open_rewardPanel"):
        f = getattr(p, fn, None)
        impl = None
        try:
            impl = f.__dict__.get("func") if f is not None else None
        except Exception:
            impl = getattr(f, "func", None)
        co = getattr(impl, "__code__", None)
        if co is not None:
            out[fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                       "names": [str(x) for x in co.co_names][:35],
                       "consts": [str(x)[:70] for x in co.co_consts][:20]}
        else:
            out[fn] = "no impl " + type(f).__name__
    report["pvpcb2"] = out


def _find_pvp_impl(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:1000]:
                if k in ("on_sync_pvp_result", "open_rewardPanel") and callable(v):
                    co = getattr(v, "__code__", None)
                    if co is not None:
                        hits.append([mn, k, str(v)[:120], [str(x) for x in co.co_names][:25]])
                if isinstance(v, type) and hasattr(v, k if False else "on_sync_pvp_result"):
                    for kk, vv in list(vars(v).items())[:200]:
                        if kk in ("on_sync_pvp_result", "open_rewardPanel") and callable(vv):
                            co = getattr(vv, "__code__", None)
                            if co is not None:
                                hits.append([mn + "." + k, kk, str(vv)[:120], [str(x) for x in co.co_names][:25]])
        except Exception: continue
    report["pvpimpl"] = hits[:12]


def _map_sure_look(report):
    g = _g(); u = getattr(g, "uiMgr", None); insts = getattr(u, "_uiInstMap", None) or {}
    out = {"ui": list(insts.keys())[:10]}
    it = insts.get("MapSureWindow")
    if it is not None:
        out["cls"] = type(it).__name__
        out["mod"] = type(it).__module__
        try:
            vs = {k: str(v)[:100] for k, v in vars(it).items() if not k.startswith("__") and len(str(v)) < 150}
            out["vars"] = vs
        except Exception: pass
        fns = [k for k in dir(it) if not k.startswith("_")][:60]
        out["fns"] = fns
    report["mapsure"] = out


def _mapsure_find(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:800]:
                if "MapSure" in str(k) or "MapSure" in str(v)[:80]:
                    hits.append([mn, k, type(v).__name__, str(v)[:80]])
        except Exception: continue
    report["mapsurefind"] = hits[:15]


def _pr_autoheal():
    try:
        g = _g()
        if g is None:
            return
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        it = insts.get("PanelReward")
        now = time.time()
        # capture MapSureWindow text/vars (once per instance) for diagnosis
        ms = insts.get("MapSureWindow")
        if ms is not None:
            try:
                seen = getattr(g, "_MS_LOG", None)
                if not isinstance(seen, list):
                    seen = []; setattr(g, "_MS_LOG", seen)
                key = str(id(ms))
                if not any(str(x[0]) == key for x in seen) and len(seen) < 5:
                    vs = {}
                    for k, v in vars(ms).items():
                        if k.startswith("__"): continue
                        sv = str(v)
                        if len(sv) < 200: vs[k] = sv
                    seen.append([key, round(now, 2), vs])
            except Exception:
                pass
        if it is None:
            setattr(g, "_PRH_SINCE", None)
            return
        try:
            st = str(getattr(it, "_curState", ""))
            fin = bool(getattr(it, "finishChecked", False))
            ps = int(getattr(it, "pvpScore", 0) or 0)
            ph = int(getattr(it, "pvpHonour", 0) or 0)
            dl = getattr(it, "dropItemList", None) or []
            ex = getattr(it, "expInfoList", None) or []
            dstr = str(dl)
            empty = (len(dl) <= 1 and ("count:0" in dstr or len(dl) == 0)) and len(ex) == 0
        except Exception:
            return
        if st == "showDropLayer" and fin and ps == 0 and ph == 0 and empty:
            since = getattr(g, "_PRH_SINCE", None)
            if since is None:
                setattr(g, "_PRH_SINCE", now)
                return
            if now - float(since) >= 3.0:
                try:
                    it.close()
                except Exception:
                    pass
                try:
                    cc = getattr(g, "_PRH_CNT", 0) or 0
                    setattr(g, "_PRH_CNT", cc + 1)
                    lg = getattr(g, "_PRH_LOG", None)
                    if not isinstance(lg, list):
                        lg = []; setattr(g, "_PRH_LOG", lg)
                    lg.append([round(now, 2), "closed_empty_pvp_reward_panel"])
                    if len(lg) > 20: del lg[:-20]
                except Exception:
                    pass
                setattr(g, "_PRH_SINCE", None)
        else:
            setattr(g, "_PRH_SINCE", None)
    except Exception:
        pass


def _prh_report(report):
    g = _g()
    report["prh"] = {"cnt": getattr(g, "_PRH_CNT", 0), "log": getattr(g, "_PRH_LOG", None),
                     "ms": getattr(g, "_MS_LOG", None)}


def _duel_team_look(report):
    g = _g(); p = getattr(g, "player1", None)
    info = getattr(p, "prefab_info", None) or {}
    tms = info.get("prefab_teams") or {}
    out = {}
    for tid, tv in tms.items():
        if "思祸吞" in str(tv.get("name")):
            out["team"] = {"tid": str(tid), "name": tv.get("name"), "hero_list": list(tv.get("hero_list") or []),
                           "yys": str(tv.get("yys_id")), "hunling": str(tv.get("hunling_id")), "shss": str(tv.get("shss"))}
            break
    heroes = getattr(p, "heroes", None) or {}
    hinfo = []
    for u, h in heroes.items():
        try:
            hid = int(getattr(h, "heroId", 0))
        except Exception: continue
        if hid in (393, 341, 364, 601, 612):
            try:
                nm = ""
                hm = sys.modules.get("com.data.cdata.hero")
                dd = getattr(hm, "data", None)
                if dd is not None:
                    row = dd.get(hid) or dd.get(str(hid))
                    if row is not None: nm = str(row.get("name") or row.get("heroName") or "")[:20]
            except Exception: nm = "?"
            hinfo.append({"uid": u, "hid": hid, "name": nm,
                          "attrs": [k for k in dir(h) if "speed" in k.lower()][:10]})
    out["heroes"] = hinfo
    report["duelteam"] = out


def _duel_speed(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    uids = {"093": "09462ca001068e342ceb3c60", "鬼吞": "038c41a38b95d6b650748bee"}
    out = {}
    for tag, u in uids.items():
        h = heroes.get(u)
        if h is None: out[tag] = "missing"; continue
        d = {"hid": getattr(h, "heroId", None)}
        try:
            hp = h.getAwakeBattleAttr()
            ns = [k for k in dir(hp) if "speed" in k.lower() or "Speed" in k]
            d["speed_attrs"] = ns
            for k in ns:
                try: d[k] = str(getattr(hp, k))
                except Exception: pass
        except Exception as e:
            d["e"] = type(e).__name__ + str(e)[:60]
        try:
            d["equips"] = [str(x) for x in (getattr(h, "_equips", None) or [])]
            d["skinid"] = str(getattr(h, "skinid", None))
        except Exception: pass
        out[tag] = d
    report["duelspeed"] = out


def _duel_eqspeed(report):
    g = _g(); p = getattr(g, "player1", None)
    inv = getattr(p, "inventory", None) or {}
    heroes = getattr(p, "heroes", None) or {}
    out = {}
    for tag, u in (("093", "09462ca001068e342ceb3c60"), ("鬼吞", "038c41a38b95d6b650748bee")):
        h = heroes.get(u)
        if h is None: out[tag] = "missing"; continue
        rows = []
        for eid in (getattr(h, "_equips", None) or []):
            e = inv.get(eid)
            if e is None:
                rows.append([eid, "missing"]); continue
            try:
                rows.append([eid, str(getattr(e, "_suitId", None)), str(getattr(e, "_base_rindex", None)),
                             str(getattr(e, "_rattr", None))[:200]])
            except Exception as ex:
                rows.append([eid, "err " + type(ex).__name__])
        out[tag] = rows
    report["duelq"] = out


def _duel_speed_apply(report):
    g = _g(); p = getattr(g, "player1", None)
    inv = getattr(p, "inventory", None) or {}
    heroes = getattr(p, "heroes", None) or {}
    out = {}

    def _spd(uid):
        h = heroes.get(uid)
        try:
            return float(h.getAwakeBattleAttr().speed)
        except Exception:
            return None

    Y = "09462ca001068e342ceb3c60"   # 禅心云外镜
    G = "038c41a38b95d6b650748bee"   # 鬼王酒吞童子
    out["before"] = {"yun": _spd(Y), "gui": _spd(G)}
    changes = [(Y, "69fc202bd53ef5b14db3d4ba", 3.0),
               (G, "604848872e23cd3c4b203e28", 49.081481)]
    res = []
    for uid, eid, delta in changes:
        e = inv.get(eid)
        if e is None:
            res.append([eid, "missing"]); continue
        try:
            rr = getattr(e, "_rattr", None) or []
            hit = False
            for it in rr:
                if it and it[0] == "speedAdditionVal":
                    it[1] = float(it[1]) + delta / 3.0
                    hit = True
            if not hit:
                res.append([eid, "no speed attr"]); continue
            try:
                rates = getattr(e, "_randAttrRates", None)
                if isinstance(rates, dict):
                    rates["speedAdditionVal"] = float(rates.get("speedAdditionVal", 0) or 0) + delta / 3.0
            except Exception:
                pass
            for a in ("_attrDict", "_randomAttrDict", "_baseAttrDict", "_init_dict"):
                try: setattr(e, a, None)
                except Exception: pass
            try: e._lazy_initialized = False
            except Exception: pass
            res.append([eid, "ok", delta])
        except Exception as ex:
            res.append([eid, "err " + type(ex).__name__])
    out["changes"] = res
    out["after"] = {"yun": _spd(Y), "gui": _spd(G)}
    report["duelspeedapply"] = out


def _yys_skin_look(report):
    out = {}
    try:
        sk = sys.modules.get("com.data.cdata.skin")
        dd = getattr(sk, "data", None)
        for hid in (10, 11, 12, 13):
            row = dd.get(hid) if hasattr(dd, "get") else None
            if row is None:
                try: row = dd[hid]
                except Exception: row = None
            if row is None: out[str(hid)] = "none"; continue
            out[str(hid)] = {"names": [str(x) for x in (row.get("name") or [])],
                             "skin": [str(x) for x in (row.get("skin") or [])],
                             "item": [str(x) for x in (row.get("item") or [])],
                             "way": [str(x)[:30] for x in (row.get("way") or [])]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["yysskin"] = out


def _yys_effects_look(report):
    out = {}
    try:
        m = sys.modules.get("ui.shop.skill_effect_new.data.static.yzg_item_static_data")
        d = getattr(m, "DATA_YAO_SHOP", None)
        dd = d.data if hasattr(d, "data") else d
        items = []
        for k, v in dd.items():
            try:
                hid = None
                try: hid = v.get("hero_id")
                except Exception: pass
                if hid is None:
                    bh = v.get("bind_hero_id")
                    if bh: hid = list(bh)[0] if not isinstance(bh, (int,)) else bh
                if hid in (10, 11, 12, 13):
                    items.append([str(k), str(hid), str(v.get("desc", ""))[:60]])
            except Exception: continue
        out["items"] = items
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["yyseffects"] = out


def _yys_apply():
    g = _g()
    if g is None:
        return
    if getattr(g, "_YYSA_DONE", False):
        return
    p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    if not heroes:
        return
    skm = sys.modules.get("com.data.cdata.skin")
    skdata = getattr(skm, "data", None) if skm is not None else None
    if skdata is None:
        return
    yshop = None
    try:
        m = sys.modules.get("ui.shop.skill_effect_new.data.static.yzg_item_static_data")
        d = getattr(m, "DATA_YAO_SHOP", None)
        yshop = d.data if hasattr(d, "data") else d
    except Exception:
        yshop = None
    if yshop is None:
        return
    out = {}
    byhid = {}
    for u, h in heroes.items():
        try: byhid.setdefault(int(getattr(h, "heroId", 0)), h)
        except Exception: pass
    for hid in (10, 11, 12, 13):
        h = byhid.get(hid)
        if h is None:
            out[str(hid)] = "no hero"; continue
        try:
            row = skdata.get(hid) if hasattr(skdata, "get") else skdata[hid]
            if row is None:
                try: row = skdata[hid]
                except Exception: row = None
            if row is not None:
                names = [str(x) for x in (row.get("name") or [])]
                idx = None
                for i in range(len(names) - 1, -1, -1):
                    if "秘藏" in names[i]:
                        idx = i; break
                if idx is None and names:
                    idx = len(names) - 1
                if idx is not None:
                    h.skinid = idx
                out[str(hid)] = {"skin": idx, "name": (names[idx] if idx is not None and idx < len(names) else "")}
        except Exception as e:
            out[str(hid)] = {"err": type(e).__name__ + ":" + str(e)[:50]}
        try:
            eff = []
            if yshop is not None:
                for k, v in yshop.items():
                    try:
                        hids = set()
                        hv = v.get("hero_id")
                        if hv is not None: hids.add(hv)
                        bh = v.get("bind_hero_id")
                        if bh is not None:
                            if isinstance(bh, (list, tuple, set)):
                                hids.update(bh)
                            else:
                                hids.add(bh)
                        if hid in hids:
                            eff.append(str(k))
                    except Exception: continue
            h.special_effect = eff
            out.setdefault(str(hid), {})["effects"] = len(eff)
        except Exception as e:
            try: out.setdefault(str(hid), {})["eff_err"] = type(e).__name__
            except Exception: pass
    try:
        got = 0
        for v in out.values():
            if isinstance(v, dict):
                got += int(v.get("effects") or 0)
        setattr(g, "_YYSA_DONE", got > 0)
    except Exception:
        pass
    try: setattr(g, "_YYSA_OUT", out)
    except Exception: pass


def _yys_state(report):
    g = _g(); p = getattr(g, "player1", None)
    heroes = getattr(p, "heroes", None) or {}
    out = {}
    for u, h in heroes.items():
        try: hid = int(getattr(h, "heroId", 0))
        except Exception: continue
        if hid in (10, 11, 12, 13):
            out[str(hid)] = {"skinid": str(getattr(h, "skinid", None)),
                             "special_effect": str(getattr(h, "special_effect", None))[:200]}
    report["yysstate"] = out
    report["yyapply"] = getattr(g, "_YYSA_OUT", None)


def _equip_ctor_look(report):
    out = {}
    try:
        m = sys.modules.get("com.Equip")
        out["modnames"] = [k for k in dir(m) if not k.startswith("_")][:40]
        c = getattr(m, "Equip", None)
        if c is not None:
            out["cls"] = "Equip"
            import inspect
            try: out["sig"] = str(inspect.signature(c.__init__))
            except Exception as e: out["sig_err"] = type(e).__name__
            co = getattr(c.__init__, "__code__", None)
            if co is not None:
                out["init_args"] = list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])
                out["init_names"] = [str(x) for x in co.co_names][:30]
            fns = [k for k in dir(c) if not k.startswith("__")][:60]
            out["fns"] = fns
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["equipctor"] = out


def _suitnew_reset(report):
    g = _g()
    try:
        setattr(g, "_SN_I", 0)
        setattr(g, "_SN_DONE", False)
        setattr(g, "_SN_TMPL", None)
        report["suitreset"] = True
    except Exception:
        report["suitreset"] = False


def _yzg_dbg(report):
    out = {}
    try:
        m = sys.modules.get("ui.shop.skill_effect_new.data.static.yzg_item_static_data")
        out["mod"] = m is not None
        if m is not None:
            d = getattr(m, "DATA_YAO_SHOP", None)
            out["dtype"] = type(d).__name__
            dd = d.data if hasattr(d, "data") else d
            out["n"] = len(dd) if dd is not None else None
            ks = list(dd.keys())[:3] if dd is not None else []
            for k in ks:
                v = dd.get(k) if hasattr(dd, "get") else dd[k]
                out["k_" + str(k)] = str(v)[:500]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["yzgdbg"] = out


def _yys_reset(report):
    g = _g()
    try:
        setattr(g, "_YYSA_DONE", False)
        setattr(g, "_YYSA_OUT", None)
        report["yysreset"] = True
    except Exception:
        report["yysreset"] = False


def _ghostfire_search(report):
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:400]:
                kl = str(k).lower()
                if any(w in kl for w in ("ghostfire", "ghost_fire", "onibi", "guihuo", "spiritfire")):
                    hits.append([mn, k, type(v).__name__])
                if isinstance(v, type):
                    for kk in dir(v):
                        kl2 = str(kk).lower()
                        if any(w in kl2 for w in ("ghostfire", "ghost_fire", "onibi", "guihuo")):
                            hits.append([mn + "." + str(k), kk, "clsattr"])
        except Exception: continue
    report["gfs"] = hits[:40]


def _ghostfire_intro(report):
    out = {}
    try:
        m = sys.modules.get("__local_trial_restore_bootstrap_v1__")
        out["mod"] = m is not None
        if m is not None:
            out["names"] = [k for k in dir(m) if not k.startswith("__")][:80]
            out["guihuo_done"] = str(getattr(m, "_GUIHUO_DONE", None))
            f = getattr(m, "_guihuo_startup", None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out["args"] = list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])
                out["code_names"] = [str(x) for x in co.co_names][:40]
                out["consts"] = [str(x)[:80] for x in co.co_consts][:20]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["ghostintro"] = out


def _equip_rpc_names(report):
    g = _g(); p = getattr(g, "player1", None)
    ns = [k for k in dir(p) if "equip" in k.lower()]
    report["eqrpc"] = ns[:120]


def _equip_wear_code(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    for fn in ("equip_take_on", "equip_take_off", "equip_logic_onTakeOn", "equip_logic_onTakeOff", "equip_logic_onExchange"):
        f = getattr(p, fn, None)
        co = getattr(f, "__code__", None)
        if co is None: out[fn]="none"; continue
        out[fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                   "names": [str(x) for x in co.co_names][:30],
                   "consts": [str(x)[:60] for x in co.co_consts][:15]}
    report["eqwear"] = out


def _equip_cb_look(report):
    g = _g(); p = getattr(g, "player1", None)
    ns = [k for k in dir(p) if ("takeon" in k.lower() or "take_on" in k.lower() or "takeoff" in k.lower() or "take_off" in k.lower())]
    out = {"names": ns[:40]}
    for fn in ns[:12]:
        f = getattr(p, fn, None); co = getattr(f, "__code__", None)
        if co is not None:
            out[fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                       "names": [str(x) for x in co.co_names][:25],
                       "consts": [str(x)[:50] for x in co.co_consts][:10]}
    # UI module search for calls
    hits=[]
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:300]:
                co = getattr(v, "__code__", None)
                if co is not None and any("equip_logic_onTakeOn" in str(x) for x in (co.co_names or ())):
                    hits.append([mn, k])
        except Exception: continue
    out["callers"] = hits[:15]
    report["eqcb"] = out


def _equip_update_code(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    for fn in ("onUpdateEquipData", "onDestoryEquip", "onDestoryEquips"):
        f = getattr(p, fn, None); co = getattr(f, "__code__", None)
        if co is not None:
            out[fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                       "names": [str(x) for x in co.co_names][:30],
                       "consts": [str(x)[:60] for x in co.co_consts][:12]}
    # also list attr of the Equip class for takeon handling / refresh
    hits = []
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:300]:
                if isinstance(v, type) and hasattr(v, "onUpdateEquipData"):
                    hits.append([mn, k])
        except Exception: continue
    out["cls_hits"] = hits[:10]
    report["equpdc"] = out


def _equipmember_look(report):
    m = sys.modules.get("avatarmembers.EquipMember")
    out = {}
    if m is None: report["eqmember"]="none"; return
    c = getattr(m, "EquipMember", None)
    out["cls"] = c is not None
    if c is not None:
        ns = [k for k in dir(c) if not k.startswith("__")]
        out["n"] = len(ns)
        out["names"] = [k for k in ns if any(w in k.lower() for w in ("takeon", "takeoff", "take_on", "take_off", "update", "refresh", "wear"))][:40]
        for k in ns:
            v = getattr(c, k)
            co = getattr(v, "__code__", None)
            if co is not None and any(w in k.lower() for w in ("take", "update")):
                out[k] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                          "names": [str(x) for x in co.co_names][:20]}
    report["eqmember"] = out


def _rpc_obj_look(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    f = getattr(p, "equip_logic_onTakeOn", None)
    out["type"] = type(f).__name__
    try:
        out["dict_keys"] = list(getattr(f, "__dict__", {}).keys())[:20]
        d = getattr(f, "__dict__", {})
        if "func" in d: out["func"] = str(d["func"])[:200]
    except Exception as e: out["e1"] = type(e).__name__
    try:
        out["closure"] = [str(c.cell_contents)[:150] for c in (f.__closure__ or [])][:10]
    except Exception: e2 = type(e).__name__
    # rpcdecorator module inspection
    rp = sys.modules.get("common.rpcdecorator")
    if rp is not None:
        out["rp_names"] = [k for k in dir(rp) if not k.startswith("__")][:40]
    out["classdict_has"] = "equip_logic_onTakeOn" in getattr(type(p), "__dict__", {})
    report["rpcobj"] = out


def _rpc_obj_look2(report):
    g = _g(); p = getattr(g, "player1", None)
    cd = getattr(type(p), "__dict__", {}).get("equip_logic_onTakeOn")
    out = {"type": type(cd).__name__}
    d = getattr(cd, "__dict__", None)
    if isinstance(d, dict):
        out["keys"] = list(d.keys())[:20]
        f = d.get("func")
        out["func"] = str(f)[:200]
        co = getattr(f, "__code__", None)
        if co is not None:
            out["func_args"] = list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])
            out["func_names"] = [str(x) for x in co.co_names][:30]
    out["has_call"] = hasattr(cd, "call")
    report["rpcobj2"] = out


def _equip_panel_dump():
    try:
        g = _g()
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        for nm in insts:
            if ("Equip" not in str(nm) and "Yuhun" not in str(nm)):
                continue
            it = insts.get(nm)
            try:
                vs = {}
                for k, v in vars(it).items():
                    if k.startswith("__"):
                        continue
                    vs[k] = str(v)[:300]
                _clog("  PANEL %s vars=%s" % (nm, json.dumps(vs, ensure_ascii=False)[:1500]))
            except Exception as ex:
                _clog("  PANEL %s vars err %s" % (nm, type(ex).__name__))
            try:
                ms = [n for n in dir(type(it)) if not n.startswith("__")]
                _clog("  PANEL %s methods=%s" % (nm, str(ms)[:1200]))
            except Exception:
                pass
            try:
                import inspect as _ins
                co = getattr(type(it).__init__, "__code__", None)
                if co is not None:
                    _clog("  PANEL %s initargs=%s" % (nm, str(list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]))))
            except Exception:
                pass
        try:
            um = [n for n in dir(u) if not n.startswith("_")]
            _clog("  UIMGR methods=%s" % (str(um)[:800]))
        except Exception:
            pass
    except Exception as ex:
        _clog("  panel dump err %s" % (type(ex).__name__))


def _equip_msg_handlers_dump():
    try:
        g = _g()
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        for nm in insts:
            if ("Equip" not in str(nm) and "Yuhun" not in str(nm)):
                continue
            it = insts.get(nm)
            for field in ("networkMsgTypeFunc", "localMsgTypeFunc"):
                d = getattr(it, field, None)
                if not isinstance(d, dict):
                    continue
                for k, f in d.items():
                    try:
                        co = getattr(f, "__code__", None)
                        info = {"attr": field, "key": str(k)[:60]}
                        if co is not None:
                            info["varnames"] = list(co.co_varnames[:max(1, co.co_argcount + co.co_kwonlyargcount)])
                            info["names"] = [str(x) for x in co.co_names][:16]
                        info["consts"] = [str(x)[:50] for x in co.co_consts][:12]
                        _clog("  HDL %s %s %s" % (nm, str(k)[:60], json.dumps(info, ensure_ascii=False)[:600]))
                    except Exception:
                        pass
    except Exception as ex:
        _clog("  HDL dump err %s" % (type(ex).__name__))


def _equip_try_handlers():
    try:
        g = _g()
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        cand = ("onUpdateEquipData", "onUpdateHeroAttr", "onUpdateEquipChange", "onUpdateEquipDataBatch",
                "onUpdateEquipDrawer", "onUpdateTakeEquipDrawer", "onUpdateEquipStrengthen",
                "onUpdateCurrency", "onRefreshHeroEquip")
        for nm in insts:
            if ("Equip" not in str(nm) and "Yuhun" not in str(nm)):
                continue
            it = insts.get(nm)
            d = getattr(it, "networkMsgTypeFunc", None)
            if isinstance(d, dict):
                for key in cand:
                    f = d.get(key)
                    if callable(f):
                        try:
                            f(None)
                            _clog("  call %s.%s(None) ok" % (nm, key))
                        except Exception as ex:
                            _clog("  call %s.%s(None) err %s: %s" % (nm, key, type(ex).__name__, str(ex)[:80]))
            ld = getattr(it, "localMsgTypeFunc", None)
            if isinstance(ld, dict):
                for k2, f2 in ld.items():
                    if callable(f2):
                        try:
                            f2(None)
                            _clog("  lcall %s.%s(None) ok" % (nm, str(k2)[:40]))
                        except Exception as ex:
                            _clog("  lcall %s.%s(None) err %s: %s" % (nm, str(k2)[:40], type(ex).__name__, str(ex)[:80]))
    except Exception as ex:
        _clog("  try handlers err %s" % (type(ex).__name__))


def _equip_ui_refresh(herouid=None):
    try:
        g = _g()
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        names = [n for n in insts if ("Equip" in str(n) or "Yuhun" in str(n))]
        _clog("  ui panels: %s" % names[:12])
        if herouid:
            try:
                p = getattr(g, "player1", None)
                h = (getattr(p, "heroes", None) or {}).get(herouid) if p is not None else None
                eq = [str(x) if x else None for x in (getattr(h, "_equips", None) or [])]
                msg = {"heroid": herouid, "attrDict": {"equips": eq}}
                for nm in names:
                    it = insts.get(nm)
                    nt = getattr(it, "networkMsgTypeFunc", None)
                    if isinstance(nt, dict) and callable(nt.get("onUpdateHeroAttr")):
                        try:
                            nt["onUpdateHeroAttr"](msg)
                            _clog("  notify %s.onUpdateHeroAttr ok" % nm)
                        except Exception as ex:
                            _clog("  notify %s.onUpdateHeroAttr err %s: %s" % (nm, type(ex).__name__, str(ex)[:100]))
            except Exception as ex:
                _clog("  notify err %s" % type(ex).__name__)
        n = 0
        tries = (("refreshInfoPanel", ()), ("refreshInfoPanel", (True,)), ("refreshAttrPanel", ()),
                 ("refreshComparedPanel", ()), ("refreshLockNode", ()), ("updateItemIcon", ()),
                 ("refreshGhostUseless", ()), ("on_refresh_equip", (None,)),
                 ("refreshAll", ()), ("refreshAllUI", ()), ("refreshList", ()), ("refreshEquip", ()),
                 ("refreshEquipList", ()), ("refreshPanel", ()), ("reloadData", ()), ("reloadEquipData", ()),
                 ("updatePanel", ()), ("updateDatas", ()), ("refreshHeroEquip", ()), ("refreshEquipInfo", ()),
                 ("refreshHeroInfo", ()), ("updateEquipList", ()), ("refreshData", ()), ("refresh", ()),
                 ("updateUI", ()), ("updateView", ()), ("refreshView", ()), ("reload", ()))
        for nm in names:
            it = insts.get(nm)
            for meth, args in tries:
                f = getattr(it, meth, None)
                if callable(f):
                    try:
                        f(*args)
                        _clog("  refresh %s.%s(%s) ok" % (nm, meth, len(args)))
                        n += 1
                    except Exception as ex:
                        _clog("  refresh %s.%s(%s) err %s: %s" % (nm, meth, len(args), type(ex).__name__, str(ex)[:80]))
        try:
            _equip_panel_dump()
        except Exception:
            pass
        try:
            _equip_msg_handlers_dump()
        except Exception:
            pass
        try:
            _equip_try_handlers()
        except Exception:
            pass
        return n
    except Exception:
        return 0


def _equip_setattr_watch():
    try:
        g = _g()
        p = getattr(g, "player1", None)
        if p is None:
            return
        heroes = getattr(p, "heroes", None) or {}
        cls = None
        for _h in heroes.values():
            cls = type(_h)
            break
        if cls is None:
            return
        if getattr(g, "_EQSW_CLS", None) is cls:
            return
        import traceback as _tb
        orig = cls.__setattr__
        def _sw(self, name, value):
            if name == "_equips":
                try:
                    _clog("SETATTR _equips hid=%s old=%s new=%s stack=%s" % (
                        getattr(self, "heroId", None),
                        str(getattr(self, "_equips", None))[:110],
                        str(value)[:110],
                        " <- ".join(f.name for f in _tb.extract_stack()[-8:-1])))
                except Exception:
                    pass
            r = orig(self, name, value)
            if name == "_equips":
                try:
                    want = (getattr(g, "_EQLH_WANT", None) or {}).get(id(self))
                    if want:
                        slot, uid, ts = want
                        if time.time() - float(ts) < 20.0:
                            cur = getattr(self, "_equips", None)
                            if isinstance(cur, list) and 1 <= slot <= len(cur) and cur[slot - 1] != uid:
                                _clog("REAPPLY _equips slot=%s uid=%s (was reset)" % (slot, uid))
                                cur[slot - 1] = uid
                                try:
                                    e2 = (getattr(g.player1, "inventory", None) or {}).get(uid)
                                    if e2 is not None:
                                        e2._inHero = True
                                except Exception:
                                    pass
                except Exception:
                    pass
            return r
        try:
            cls.__setattr__ = _sw
            setattr(g, "_EQSW_CLS", cls)
        except Exception as ex:
            _clog("SETATTR hook install failed %s %s" % (type(ex).__name__, ex))
    except Exception as ex:
        _clog("SETATTR hook outer failed %s %s" % (type(ex).__name__, ex))


def _equip_local_hook():
    try: _equip_setattr_watch()
    except Exception: pass
    g = _g()
    if g is None:
        return
    p = getattr(g, "player1", None)
    if p is None:
        return
    if getattr(g, "_EQLH_OK", False) and getattr(g, "_EQLH_PID", None) == id(p):
        return
    try:
        if not hasattr(p, "equip_logic_onTakeOn"):
            return
    except Exception:
        return

    def _slot(e):
        try:
            iid = int(getattr(e, "_equipId", 0))
            return iid // 10000 - 10
        except Exception:
            return None

    def _on(itemId, herouid=None, *a, **kw):
        try:
            _clog("HOOK onTakeOn %s %s" % (itemId, herouid))
            inv = getattr(p, "inventory", None) or {}
            heroes = getattr(p, "heroes", None) or {}
            e = inv.get(itemId)
            h = heroes.get(herouid)
            if h is None:
                try: h = (getattr(p, "allHeroes", None) or {}).get(herouid)
                except Exception: h = None
            if e is None:
                _clog("  miss equip keytype=%s leninv=%d" % (type(itemId).__name__, len(inv)))
                return None
            if h is None:
                _clog("  miss hero lenheroes=%d" % len(heroes))
                return None
            _clog("  equipId=%s heroId=%s" % (getattr(e, "_equipId", None), getattr(h, "heroId", None)))
            s = _slot(e)
            if not s or s < 1 or s > 6:
                _clog("  bad slot %s" % (s,))
                return None
            _clog("  ids hid=%s h=%s eq=%s heroes=%s" % (getattr(h, "heroId", None), id(h), id(getattr(h, "_equips", None)), id(heroes)))
            try:
                _w0 = (getattr(g, "_EQLH_WANT", None) or {}).get(id(h))
                if _w0:
                    _s0, _u0, _t0 = _w0
                    _c0 = getattr(h, "_equips", None) or []
                    if 1 <= _s0 <= len(_c0) and _c0[_s0 - 1] != _u0:
                        _clog("  LOST previous slot=%s want=%s now=%s" % (_s0, _u0, _c0[_s0 - 1]))
            except Exception:
                pass
            _cur = getattr(h, "_equips", None)
            if isinstance(_cur, list):
                eq = _cur
            else:
                eq = list(_cur or [])
            while len(eq) < 6:
                eq.append(None)
            old = eq[s - 1]
            if old and old != itemId:
                oe = inv.get(old)
                if oe is not None:
                    try: oe._inHero = False
                    except Exception: pass
                    try: oe.inHero = False
                    except Exception: pass
            eq[s - 1] = itemId
            if not isinstance(_cur, list):
                h._equips = eq
            try: e._inHero = True
            except Exception: pass
            try:
                e.inHero = True
                _clog("  public inHero -> %s" % str(getattr(e, "inHero", None)))
            except Exception as ex:
                _clog("  public inHero set err %s: %s" % (type(ex).__name__, str(ex)[:80]))
            for obj in (h, e):
                for at in ("_attrDict", "_awakeBattleAttr", "_attr_dict"):
                    try: setattr(obj, at, None)
                    except Exception: pass
            try:
                w = getattr(g, "_EQLH_WANT", None)
                if not isinstance(w, dict):
                    w = {}; setattr(g, "_EQLH_WANT", w)
                w[id(h)] = (s, itemId, time.time())
            except Exception:
                pass
            _clog("  after slot=%s equips=%s inHero=%s" % (s, str(h._equips)[:160], getattr(e, "_inHero", None)))
            _equip_state_save(herouid, getattr(h, "_equips", None))
            _equip_ui_refresh(herouid)
        except Exception as ex:
            _clog("  ERR onTakeOn %s: %s" % (type(ex).__name__, ex))
        return None

    def _off(itemId, herouid=None, *a, **kw):
        try:
            _clog("HOOK onTakeOff %s %s" % (itemId, herouid))
            inv = getattr(p, "inventory", None) or {}
            heroes = getattr(p, "heroes", None) or {}
            e = inv.get(itemId); h = heroes.get(herouid)
            if h is None:
                try: h = (getattr(p, "allHeroes", None) or {}).get(herouid)
                except Exception: h = None
            if e is None or h is None:
                _clog("  miss e=%s h=%s" % (e is None, h is None))
                return None
            s = _slot(e)
            if not s:
                return None
            eq = list(getattr(h, "_equips", None) or [])
            while len(eq) < 6:
                eq.append(None)
            if eq[s - 1] == itemId:
                eq[s - 1] = None
                h._equips = eq
            try: e._inHero = False
            except Exception: pass
            try: e.inHero = False
            except Exception: pass
            _clog("  off slot=%s equips=%s inHero=%s" % (s, str(h._equips)[:160], getattr(e, "_inHero", None)))
            _equip_state_save(herouid, getattr(h, "_equips", None))
            _equip_ui_refresh(herouid)
        except Exception as ex:
            _clog("  ERR onTakeOff %s: %s" % (type(ex).__name__, ex))
        return None

    def _take_on_list(box_id=0, herouid=None, *a, **kw):
        try:
            _clog("HOOK take_on_list box=%s hero=%s" % (box_id, herouid))
            dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
            d = dl.get_drawer_field("equipDrawer") if dl is not None else None
            box = None
            try: box = d[int(box_id)]
            except Exception: box = None
            _clog("  box=%s" % str(box)[:240])
            if box:
                for uid in box:
                    if uid:
                        _on(uid, herouid)
            _equip_ui_refresh(herouid)
        except Exception as ex:
            _clog("  ERR take_on_list %s: %s" % (type(ex).__name__, ex))
        return None

    def _take_on_list_batch(box_id_list=None, take_on_herouid_list=None, prefab_team_uid=None, *a, **kw):
        try:
            _clog("HOOK take_on_list_batch boxes=%s heroes=%s" % (str(box_id_list)[:120], str(take_on_herouid_list)[:200]))
            dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
            d = dl.get_drawer_field("equipDrawer") if dl is not None else None
            for i, bid in enumerate(box_id_list or []):
                hu = None
                try: hu = (take_on_herouid_list or [])[i]
                except Exception: hu = None
                try: box = d[int(bid)]
                except Exception: box = None
                if box:
                    for uid in box:
                        if uid: _on(uid, hu)
            _equip_ui_refresh(take_on_herouid_list[0] if take_on_herouid_list else None)
        except Exception as ex:
            _clog("  ERR take_on_list_batch %s: %s" % (type(ex).__name__, ex))
        return None

    def _batch_offon(item_ids=None, hero_uids=None, is_off=False, *a, **kw):
        try:
            _clog("HOOK batch_off_or_on items=%s heroes=%s is_off=%s" % (str(item_ids)[:200], str(hero_uids)[:200], is_off))
            hl = hero_uids if isinstance(hero_uids, (list, tuple)) else [hero_uids] * max(1, len(item_ids or []))
            for i, uid in enumerate(item_ids or []):
                hu = hl[i] if i < len(hl) else (hl[-1] if hl else None)
                if uid:
                    try:
                        if is_off: _off(uid, hu)
                        else: _on(uid, hu)
                    except Exception:
                        pass
            _equip_ui_refresh(hl[0] if hl else None)
        except Exception as ex:
            _clog("  ERR batch_off_or_on %s: %s" % (type(ex).__name__, ex))
        return None

    def _exchange(take_off_items=None, take_on_items=None, herouid=None, box_id=None, *a, **kw):
        try:
            _clog("HOOK onExchange off=%s on=%s hero=%s box=%s" % (str(take_off_items)[:120], str(take_on_items)[:120], herouid, box_id))
            for it in (take_off_items or []):
                _off(it, herouid)
            for it in (take_on_items or []):
                _on(it, herouid)
        except Exception as ex:
            _clog("  ERR onExchange %s: %s" % (type(ex).__name__, ex))
        return None

    try:
        setattr(p, "equip_logic_onTakeOn", _on)
        setattr(p, "equip_logic_onTakeOff", _off)
        setattr(p, "equip_logic_onExchange", _exchange)
        setattr(p, "equip_logic_take_on_list", _take_on_list)
        setattr(p, "equip_logic_take_on_list_batch", _take_on_list_batch)
        setattr(p, "equip_logic_on_batch_off_or_on", _batch_offon)
        setattr(g, "_EQLH_OK", True)
        setattr(g, "_EQLH_PID", id(p))
    except Exception as ex:
        _clog("HOOK install failed %s: %s" % (type(ex).__name__, ex))
        return
    try:
        if not (getattr(g, "_EQLH2", False) and getattr(g, "_EQLH2_PID", None) == id(p)):
            for nm in ("equip_logic_take_on_list", "equip_logic_take_on_list_batch", "equip_logic_take_on_equip_list_batch"):
                orig = getattr(p, nm, None)
                if orig is None:
                    continue
                def _mk(orig=orig, nm=nm):
                    def w(*a2, **kw2):
                        try: _clog("REQ %s args=%s kw=%s" % (nm, str(a2)[:200], str(kw2)[:100]))
                        except Exception: pass
                        return orig(*a2, **kw2)
                    return w
                try: setattr(p, nm, _mk())
                except Exception: pass
            setattr(g, "_EQLH2", True)
            setattr(g, "_EQLH2_PID", id(p))
    except Exception:
        pass


def _equip_hook_test(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    _equip_local_hook()
    out["hooked"] = bool(getattr(g, "_EQLH_OK", False))
    try:
        inv = getattr(p, "inventory", None) or {}
        heroes = getattr(p, "heroes", None) or {}
        plan = _load_json("suit_equips_plan.json") or {}
        want = {it[0] for it in (plan.get("items") or [])}
        eid = None
        for k in inv:
            if k in want:
                eid = k; break
        hu = None
        for u, h in heroes.items():
            try:
                if int(getattr(h, "heroId", 0)) not in (10, 11, 12, 13, 0):
                    hu = u; break
            except Exception: continue
        out["equip"] = eid; out["hero"] = hu
        if eid and hu:
            p.equip_logic_onTakeOn(eid, hu)
            h = heroes.get(hu)
            out["after_equips"] = str(getattr(h, "_equips", None))[:200]
            e = inv.get(eid)
            out["inHero"] = str(getattr(e, "_inHero", None))
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["equiptest"] = out


def _equip_hook_undo(report):
    g = _g(); p = getattr(g, "player1", None)
    try:
        out = {}
        # find the hero used by the test (first hero with equips[0] == test equip)
        plan = _load_json("suit_equips_plan.json") or {}
        want = {it[0] for it in (plan.get("items") or [])}
        inv = getattr(p, "inventory", None) or {}
        heroes = getattr(p, "heroes", None) or {}
        for u, h in heroes.items():
            eq = getattr(h, "_equips", None) or []
            if eq and eq[0] in want:
                eid = eq[0]
                p.equip_logic_onTakeOff(eid, u)
                out["undone"] = [u, eid]
                break
        report["equipundo"] = out
    except Exception as e:
        report["equipundo"] = {"err": type(e).__name__ + ":" + str(e)[:60]}


def _callrec_on(report):
    g = _g(); p = getattr(g, "player1", None)
    if p is None:
        report["callrec"] = "no player"; return
    if getattr(g, "_CR_W", False):
        report["callrec"] = "already"; return
    try:
        orig = p.callServerMethod
        setattr(g, "_CR_ORIG", orig)
        lg = []
        setattr(g, "_CR_LOG", lg)
        def w(name, params=None, *a, **kw):
            try:
                rec = [round(time.time(), 2), str(name)[:90], str(params)[:200]]
                if len(lg) < 300:
                    lg.append(rec)
                _clog("CALL " + str(rec))
            except Exception:
                pass
            return orig(name, params, *a, **kw)
        setattr(p, "callServerMethod", w)
        setattr(g, "_CR_W", True)
        report["callrec"] = "on"
    except Exception as e:
        report["callrec"] = type(e).__name__ + ":" + str(e)[:80]


def _callrec_read(report):
    g = _g()
    lg = getattr(g, "_CR_LOG", None) or []
    report["callrec"] = lg[-40:]
    p = getattr(g, "player1", None)
    try:
        f = getattr(p, "equip_logic_onTakeOn", None)
        report["hookcheck"] = {"name": getattr(f, "__name__", None), "mod": getattr(f, "__module__", None)}
    except Exception as e:
        report["hookcheck"] = type(e).__name__


_CLOG_N = 0


def _clog(line):
    global _CLOG_N
    try:
        path = os.path.join(_SUPDIR or "", "callrec.log")
        _CLOG_N += 1
        if _CLOG_N % 50 == 0:
            try:
                sz = os.path.getsize(path)
                if sz > 4000000:
                    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                        fh.seek(sz - 1500000)
                        tail = fh.read()
                    with open(path, "w", encoding="utf-8") as fh:
                        fh.write(tail)
            except Exception:
                pass
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(str(line)[:3000] + "\n")
    except Exception:
        pass


def _equip_state_check(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    try:
        h = (getattr(p, "heroes", None) or {}).get("e875083e6169dd8b27e5023a")
        if h is None:
            out["hero"] = "missing"
        else:
            out["equips"] = [str(x) for x in (getattr(h, "_equips", None) or [])]
            out["heroId"] = getattr(h, "heroId", None)
        e = (getattr(p, "inventory", None) or {}).get("4a8a631ab5e04265bd77539a")
        out["inHero"] = str(getattr(e, "_inHero", None)) if e is not None else None
    except Exception as ex:
        out["e"] = type(ex).__name__ + ":" + str(ex)[:80]
    report["eqstate"] = out


# ---- 鬼火：开场事件写入，probe 只读回查；同一场可有多次 prepare ----
_BS_ACTIVE = set()
_BS_SCAN = None
_OB_SCAN = None
_GH_PREPARING = []
_GH_COUNT = 0
_GH_SEEN = None


def _gh_camp_data(engine, camp):
    data = getattr(engine, "campDataDict", None)
    try:
        cd = data[camp]
    except (KeyError, IndexError, TypeError):
        cd = None
    if cd is None:
        cd = getattr(engine, "campData%s" % camp, None)
    return cd


def _gh_on_start(engine, source="startBattle"):
    """把玩家方鬼火拉满（去掉了 codex 加的各种战场/类型限制）。"""
    global _GH_COUNT
    if _observe_mode():
        return
    try:
        ctrl = None
        try:
            ctrl = engine.getLocalController()
        except Exception:
            ctrl = None
        camp = getattr(ctrl, "ctrlCamp", None) if ctrl is not None else None
        d = getattr(engine, "campDataDict", None)
        if not isinstance(d, dict):
            d = {}
        cd = None
        if camp is not None:
            try:
                cd = d.get(camp)
            except Exception:
                cd = None
            if cd is None:
                try:
                    cd = d[camp]
                except Exception:
                    cd = None
        if cd is None and d:
            try:
                cd = next(iter(d.values()))
            except Exception:
                cd = None
            if camp is None and cd is not None:
                camp = getattr(cd, "camp", None)
        if cd is None:
            return _clog("GH skip no campdata")
        mx = getattr(cd, "shareMaxGuiHuo", None)
        if not isinstance(mx, (int, float)):
            return _clog("GH skip no max")
        cur = getattr(cd, "shareGuiHuo", None)
        stamp = getattr(engine, "battleStateStartTime", None)
        key = (stamp, camp)
        if getattr(engine, "_cbg_gh_done", None) == key and cur == mx:
            return
        try:
            cd.shareGuiHuo = mx
        except Exception:
            try:
                cd._shareGuiHuo = mx
            except Exception:
                pass
        try:
            engine.onChangeGuiHuo(camp, cur, mx)
        except Exception:
            pass
        try:
            engine._cbg_gh_done = key
        except Exception:
            pass
        _GH_COUNT += 1
        _clog("GH set camp=%s cur=%s mx=%s stamp=%s source=%s read=%s" % (
            camp, cur, mx, stamp, source, getattr(cd, "shareGuiHuo", None)))
    except Exception as ex:
        _clog("GH error %s:%s" % (type(ex).__name__, str(ex)[:80]))


def _guihuo_own_tick():
    """Read-only: distinguish a missed hook from a later change/skill cost."""
    global _GH_SEEN
    scene = getattr(_g(), "currGameScene", None)
    ctrl = getattr(getattr(scene, "battleRender", None), "localController", None)
    engine = getattr(ctrl, "battleEngine", None)
    if engine is None:
        return
    camp = getattr(ctrl, "ctrlCamp", None)
    stamp = getattr(engine, "battleStateStartTime", None)
    done = getattr(engine, "_cbg_gh_done", None)
    seen = (id(engine), stamp, camp, done)
    if seen == _GH_SEEN:
        return
    _GH_SEEN = seen
    try:
        owner = next(b for b in type(engine).__mro__ if "startBattle" in vars(b))
        cd = _gh_camp_data(engine, camp) if type(camp) is int else None
        _clog("GH view cls=%s id=%x owner=%s wrapped=%s camp=%s stamp=%s done=%s read=%s mx=%s state=%s last=%s" %
              (type(engine).__name__, id(engine), owner.__name__,
               bool(getattr(engine.startBattle, "_bs_original", None)), camp, stamp,
               done == (stamp, camp, id(cd)), getattr(cd, "shareGuiHuo", None),
               getattr(cd, "shareMaxGuiHuo", None), getattr(engine, "battleState", None),
               done[0] if isinstance(done, tuple) and done else None))
    except Exception as ex:
        _clog("GH view error %s" % type(ex).__name__)


def _gh_check(report):
    report["gh"] = {"done": _GH_COUNT, "crit_enabled": "n/a"}


def _equip_panel_cls(report):
    out = {}
    want = ("EquipPanel", "EquipInfoPanel", "EquipDrawerPanel", "EquipGroupPanel", "EquipDrawerPanel")
    for mn, mod in list(sys.modules.items()):
        try:
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:300]:
                if isinstance(v, type) and k in want:
                    ns = [x for x in dir(v) if not x.startswith("_")][:120]
                    out[mn + "." + k] = [x for x in ns if any(w in x.lower() for w in ("refresh", "update", "reload", "show", "init", "setdata", "select", "click", "wear", "take"))][:40]
        except Exception: continue
    report["eqcls"] = out


def _eq_sig(report):
    import inspect
    out = {}
    try:
        for mn in ("module.ghosts.EquipDrawerPanel", "module.ghosts.EquipInfoPanel", "module.ghosts.EquipPanel", "module.ghosts.EquipDrawer_new", "module.ghosts.EquipGroupPanel"):
            m = sys.modules.get(mn)
            if m is None: out[mn] = "no mod"; continue
            for k, v in list(vars(m).items())[:200]:
                if isinstance(v, type) and any(x in k for x in ("EquipDrawerPanel", "EquipInfoPanel", "EquipPanel", "EquipGroupPanel")):
                    for fn in dir(v):
                        if any(w in fn.lower() for w in ("update", "refresh", "init")):
                            f = getattr(v, fn, None)
                            try: sig = str(inspect.signature(f))[:120]
                            except Exception as ex: sig = "?" + type(ex).__name__
                            out[mn + "." + k + "." + fn] = sig
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["eqsig"] = out


def _suit_uid_set():
    try:
        plan = _load_json("suit_equips_plan.json") or {}
        return {str(it[0]) for it in (plan.get("items") or [])}
    except Exception:
        return set()


def _equip_state_save(herouid, equips):
    try:
        path = os.path.join(_SUPDIR or "", "equip_state.json")
        d = None
        if os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as fh:
                    d = json.load(fh)
                if not isinstance(d, dict):
                    raise ValueError("equip_state not a dict")
            except Exception as e:
                # 存档损坏：不覆盖，保留现场，等下一次人工处理
                _clog("EQUIPSAVE read fail %s: %s" % (type(e).__name__, str(e)[:100]))
                return
        if d is None:
            d = {}
        d[str(herouid)] = [str(x) if x else None for x in (list(equips or []) + [None] * 6)[:6]]
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception as e:
        try: _clog("EQUIPSAVE write fail %s: %s" % (type(e).__name__, str(e)[:100]))
        except Exception: pass

def _equip_state_restore():
    try:
        g = _g()
        if g is None:
            return
        p = getattr(g, "player1", None)
        if p is None:
            return
        path = os.path.join(_SUPDIR or "", "equip_state.json")
        if not os.path.isfile(path):
            return
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
            if not isinstance(d, dict):
                raise ValueError("equip_state not a dict")
        except Exception as e:
            _clog("EQUIPRESTORE read fail %s: %s" % (type(e).__name__, str(e)[:100]))
            return
        inv = getattr(p, "inventory", None) or {}
        heroes = getattr(p, "heroes", None) or {}
        suit_uids = _suit_uid_set()
        for hu, arr in d.items():
            h = heroes.get(hu) or (getattr(p, "allHeroes", None) or {}).get(hu)
            if h is None:
                continue
            eq = getattr(h, "_equips", None)
            eq = list(eq) if isinstance(eq, (list, tuple)) else []
            while len(eq) < 6:
                eq.append(None)
            changed = False
            affected = set()
            arr = list(arr or [])[:6]
            for i in range(6):
                u = arr[i] if i < len(arr) else None
                us = str(u) if u else None
                cur = eq[i]
                curr = str(cur) if cur else None
                if us is not None and us in suit_uids and us in inv:
                    if cur != us:
                        eq[i] = us
                        changed = True
                        if curr: affected.add(curr)
                        affected.add(us)
                elif us is None and curr is not None and curr in suit_uids:
                    # 方案里为空槽：只清掉本地管理的御魂，非本地管理的装备保留
                    eq[i] = None
                    changed = True
                    affected.add(curr)
            if changed:
                old = list(getattr(h, "_equips", []) or [])
                for x in old:
                    if x: affected.add(str(x))
                if isinstance(getattr(h, "_equips", None), list):
                    eqq = getattr(h, "_equips")
                    eqq[:] = eq
                else:
                    h._equips = eq
                for at in ("_attrDict", "_awakeBattleAttr", "_attr_dict"):
                    try: setattr(h, at, None)
                    except Exception: pass
                used = set()
                for hh in list(heroes.values()) + list((getattr(p, "allHeroes", None) or {}).values()):
                    try:
                        for x in (getattr(hh, "_equips", []) or []):
                            if x: used.add(str(x))
                    except Exception: pass
                for uu in affected:
                    o = inv.get(uu)
                    if o is not None:
                        try: o._inHero = uu in used
                        except Exception: pass
    except Exception as e:
        try: _clog("EQUIPRESTORE fail %s: %s" % (type(e).__name__, str(e)[:100]))
        except Exception: pass

def _rpc_in_hook():
    try:
        g = _g()
        if getattr(g, "_RIL_W", False):
            return
        rp = sys.modules.get("common.rpcdecorator")
        rcls = getattr(rp, "RpcMethod", None)
        if rcls is None:
            return
        orig = rcls.call
        def _c(self_r, *a, **kw):
            try:
                fn = None
                try:
                    fn = getattr(self_r, "func", None)
                except Exception:
                    fn = None
                if fn is None:
                    try:
                        fn = getattr(self_r, "__dict__", {}).get("func")
                    except Exception:
                        pass
                nm = getattr(fn, "__qualname__", None) or str(fn)[:80]
                parts = []
                for x in a:
                    if isinstance(x, dict):
                        parts.append("dict:" + json.dumps({k: str(v)[:120] for k, v in list(x.items())[:6]}, ensure_ascii=False)[:200])
                    else:
                        parts.append(str(x)[:80])
                _clog("IN %s %s" % (nm, parts[:3]))
            except Exception:
                pass
            return orig(self_r, *a, **kw)
        rcls.call = _c
        setattr(g, "_RIL_W", True)
    except Exception:
        pass


def _observe_mode():
    try:
        p = os.path.join(_SUPDIR or "", "observe_mode.flag")
        if not os.path.isfile(p):
            return False
        try:
            c = open(p, encoding="utf-8").read().strip()
            return c not in ("off", "0", "")
        except Exception:
            return True
    except Exception:
        return False


def _heroattr_handler_look(report):
    import inspect
    out = {}
    try:
        for mn, m in list(sys.modules.items()):
            try:
                v = getattr(m, "onUpdateHeroAttr", None)
                if v is not None and callable(v):
                    co = getattr(v, "__code__", None)
                    out[mn] = {"qual": getattr(v, "__qualname__", ""),
                               "args": list(co.co_varnames[:co.co_argcount]) if co else None,
                               "names": [str(x) for x in co.co_names][:30] if co else None,
                               "consts": [str(x)[:60] for x in co.co_consts][:15] if co else None}
            except Exception:
                continue
        # panel handler
        g = _g(); u = getattr(g, "uiMgr", None); insts = getattr(u, "_uiInstMap", None) or {}
        for nm, it in list(insts.items())[:12]:
            nt = getattr(it, "networkMsgTypeFunc", None)
            if isinstance(nt, dict) and "onUpdateHeroAttr" in nt:
                f = nt["onUpdateHeroAttr"]
                co = getattr(f, "__func__", None)
                c2 = getattr(co, "__code__", None)
                if c2 is not None:
                    out["panel_" + str(nm)] = {"args": list(c2.co_varnames[:c2.co_argcount]),
                                                "names": [str(x) for x in c2.co_names][:30],
                                                "consts": [str(x)[:60] for x in c2.co_consts][:15]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["heroattr"] = out


def _match_rpc_names(report):
    g = _g(); p = getattr(g, "player1", None)
    ns = [k for k in dir(p) if any(w in k.lower() for w in ("match", "yuhun", "suit", "recommend"))]
    report["matchnames"] = ns[:120]


def _yuhunmatch_look(report):
    out = {}
    for mn, m in list(sys.modules.items()):
        if "YuhunMatch" not in str(mn) and "yuhun_match" not in str(mn).lower():
            continue
        try:
            c = None
            for k in dir(m):
                v = getattr(m, k)
                if isinstance(v, type):
                    c = v; break
            if c is None: continue
            fs = [x for x in dir(c) if not x.startswith("_")]
            hits = [x for x in fs if any(w in x.lower() for w in ("wear", "take", "equip", "dress", "apply", "confirm", "btn"))]
            out[mn] = {"cls": c.__name__, "hits": hits[:40]}
        except Exception:
            continue
    report["yum"] = out


def _rpc_out_hook():
    try:
        g = _g()
        if getattr(g, "_ROL_W", False):
            return
        base = None
        for mn, mod in list(sys.modules.items()):
            try:
                f = getattr(mod, "callServerMethod", None)
                if callable(f):
                    base = f
                    break
            except Exception:
                continue
        if base is None:
            return
        def w(name, *a, **kw):
            try:
                _clog("OUT %s %s %s" % (str(name)[:90], str(a)[:200], str(kw)[:100]))
            except Exception:
                pass
            return base(name, *a, **kw)
        n = 0
        for mn, mod in list(sys.modules.items()):
            try:
                if getattr(mod, "callServerMethod", None) is base:
                    setattr(mod, "callServerMethod", w)
                    n += 1
            except Exception:
                continue
        setattr(g, "_ROL_W", True)
        _clog("OUTHOOK patched %d modules" % n)
    except Exception:
        pass


def _find_callserver(report):
    out = []
    for mn, m in list(sys.modules.items()):
        try:
            v = getattr(m, "callServerMethod", None)
            if v is not None and callable(v):
                out.append([mn, type(v).__name__, str(v)[:120]])
        except Exception:
            continue
    report["csm"] = out[:30]
    g = _g(); p = getattr(g, "player1", None)
    try:
        report["p_csm"] = str(getattr(p, "callServerMethod", None))[:150]
    except Exception: pass


def _yuhunmatch_look2(report):
    out = {}
    for mn, m in list(sys.modules.items()):
        if "YuhunMatch" not in str(mn): continue
        try:
            classes = [k for k in dir(m) if isinstance(getattr(m, k, None), type)]
            out[mn] = {"classes": classes[:20]}
            for k in classes:
                c = getattr(m, k)
                fs = [x for x in dir(c) if not x.startswith("_")]
                hits = [x for x in fs if any(w in x.lower() for w in ("wear", "dress", "equip", "apply", "confirm", "click", "btn", "onekey", "quick"))]
                if hits:
                    out[mn + "." + k] = hits[:30]
        except Exception:
            continue
    report["yum2"] = out


def _apply_btn_look(report):
    out = {}
    try:
        m = sys.modules.get("module.yuhun_setting.YuhunMatchCalcResultPanel")
        c = getattr(m, "ResultCell", None)
        for fn in ("onClickApplyBtn", "onEquipping", "checkHasEquiped", "onClickSaveBtn", "showEquipDrawerPanel"):
            f = getattr(c, fn, None); co = getattr(f, "__code__", None)
            if co is not None:
                out["ResultCell." + fn] = {"args": list(co.co_varnames[:co.co_argcount]),
                                           "names": [str(x) for x in co.co_names][:30],
                                           "consts": [str(x)[:60] for x in co.co_consts][:15]}
        pc = getattr(m, "YuhunMatchCalcResultPanel", None)
        if pc is not None:
            out["panel_methods"] = [x for x in dir(pc) if not x.startswith("_") and any(w in x.lower() for w in ("apply", "wear", "dress", "equip", "all"))][:30]
            for fn in ("onClickApplyAll", "onClickApplyBtn", "onClickWearAll"):
                f = getattr(pc, fn, None); co = getattr(f, "__code__", None)
                if co is not None:
                    out["Panel." + fn] = {"names": [str(x) for x in co.co_names][:30], "consts": [str(x)[:60] for x in co.co_consts][:15]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["applybtn"] = out


def _yulan_logic_look(report):
    out = {}
    try:
        m = sys.modules.get("module.yuhun_setting.YuhunMatchLogic")
        for fn in ("take_on_or_off_equip_myself", "take_off_equiped_in_other", "equip_has_hero_list"):
            f = getattr(m, fn, None); co = getattr(f, "__code__", None)
            if co is not None:
                out[fn] = {"args": list(co.co_varnames[:co.co_argcount]),
                           "names": [str(x) for x in co.co_names][:30],
                           "consts": [str(x)[:60] for x in co.co_consts][:15]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["yulan"] = out


def _batch_offon_look(report):
    g = _g(); p = getattr(g, "player1", None)
    out = {}
    f = getattr(p, "equip_logic_on_batch_off_or_on", None)
    co = getattr(f, "__code__", None)
    if co is not None:
        out["args"] = list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])
        out["names"] = [str(x) for x in co.co_names][:30]
        out["consts"] = [str(x)[:60] for x in co.co_consts][:15]
    else:
        out["none"] = True
    report["batchoffon"] = out


def _yuhun_score_look(report):
    out = {}
    m = sys.modules.get("module.yuhun_setting.YuhunMatchLogic")
    if m is None:
        report["scorelook"] = "no module"; return
    names = [k for k in dir(m) if "score" in k.lower() or "calc" in k.lower() or "rate" in k.lower()]
    out["mod_names"] = names[:60]
    for clsname in ("TAYuhunMatchMgr", "YuhunMatchMgr"):
        c = getattr(m, clsname, None)
        if c is None: continue
        fs = [x for x in dir(c) if "score" in x.lower() or "calc" in x.lower()]
        out[clsname] = fs[:40]
        for fn in fs[:12]:
            f = getattr(c, fn, None); co = getattr(f, "__code__", None)
            if co is not None:
                out[clsname + "." + fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                                           "names": [str(x) for x in co.co_names][:30],
                                           "consts": [str(x)[:80] for x in co.co_consts][:15]}
    report["scorelook"] = out


def _yuhun_score_look2(report):
    out = {}
    try:
        m = sys.modules.get("module.yuhun_setting.YuhunMatchLogic")
        for fn in ("get_equip_score", "set_equip_score", "reset_equip_score", "request_to_calc", "begin_local_calc", "get_calc_result_equip", "get_cur_calc_result", "sort_calc_result", "format_by_calc_precision"):
            f = getattr(m, fn, None); co = getattr(f, "__code__", None)
            if co is not None:
                out[fn] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                           "names": [str(x) for x in co.co_names][:30],
                           "consts": [str(x)[:80] for x in co.co_consts][:15]}
    except Exception as e:
        out["e"] = type(e).__name__
    try:
        a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
        if a is not None:
            out["algo_names"] = [k for k in dir(a) if "score" in k.lower() or "calc" in k.lower() or "rate" in k.lower()][:60]
    except Exception:
        pass
    report["scorelook2"] = out


def _yuhun_algo_look(report):
    out = {}
    try:
        a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
        for k in ("AUTO_YUHUN_CALC_CRITERIA", "AUTO_YUHUN_CALC_BASE_ATTR", "AUTO_YUHUN_CALC_EQUIP_POS",
                  "AUTO_YUHUN_RAND_ATTR_RATE", "AUTO_YUHUN_SINGLE_ATTR_RATE", "AUTO_YUHUN_SUIT_ATTR_RATE", "SWITCH_COVER_RATE"):
            try: out[k] = str(getattr(a, k, None))[:800]
            except Exception: pass
        out["names"] = [x for x in dir(a) if not x.startswith("_")][:80]
        for x in ("begin_local_calc", "init_local_calc_env"):
            f = getattr(a, x, None); co = getattr(f, "__code__", None)
            if co is not None:
                out[x] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]),
                          "names": [str(y) for y in co.co_names][:30], "consts": [str(y)[:60] for y in co.co_consts][:15]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["algolook"] = out


def _yuhun_score_code(report):
    out = {}
    try:
        a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
        hits = []
        for mn, mod in list(sys.modules.items()):
            if "yuhun" not in mn.lower():
                continue
            dd = getattr(mod, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:200]:
                co = getattr(v, "__code__", None)
                if co is not None and any("score" in str(x).lower() for x in (co.co_names or ())):
                    hits.append([mn, k, [str(x) for x in co.co_names][:20]])
        out["hits"] = hits[:20]
        if a is not None:
            out["algo_attrs"] = [k for k in dir(a) if "score" in k.lower()]
    except Exception as e:
        out["e"] = type(e).__name__
    report["scorecode"] = out


def _yuhun_algo_data(report):
    out = {}
    try:
        a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
        names = ("AUTO_YUHUN_CALC_CRITERIA", "AUTO_YUHUN_CALC_BASE_ATTR", "AUTO_YUHUN_SINGLE_ATTR_RATE",
                 "AUTO_YUHUN_SUIT_ATTR_RATE", "AUTO_YUHUN_RAND_ATTR_RATE", "AUTO_YUHUN_CALC_EQUIP_POS",
                 "RESULT_ATTR_MAP", "FILTER_LIMITS")
        for n in names:
            v = getattr(a, n, None)
            if v is None: out[n] = "none"; continue
            t = type(v).__name__
            d = getattr(v, "data", None)
            if d is None:
                try: d = v["data"]
                except Exception: d = None
            s = str(d) if d is not None else str(v)
            out[n] = [t, len(d) if hasattr(d, "__len__") else None, s[:900]]
        # TotalDamageAlgo code
        for cn in ("TotalDamageAlgo", "AccurateAlgo"):
            c = getattr(a, cn, None)
            if c is None: continue
            fs = [x for x in dir(c) if not x.startswith("_")][:40]
            out["cls_" + cn] = fs
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:100]
    report["algodata"] = out


def _algodata_dump_log():
    try:
        g = _g()
        if g is None or getattr(g, "_AD_DONE", False):
            return
        out = {}
        try:
            a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
            if a is None:
                return
            for n in ("AUTO_YUHUN_CALC_CRITERIA", "AUTO_YUHUN_CALC_BASE_ATTR", "AUTO_YUHUN_SINGLE_ATTR_RATE",
                      "AUTO_YUHUN_SUIT_ATTR_RATE", "AUTO_YUHUN_RAND_ATTR_RATE", "AUTO_YUHUN_CALC_EQUIP_POS",
                      "RESULT_ATTR_MAP", "FILTER_LIMITS"):
                v = getattr(a, n, None)
                if v is None: continue
                d = getattr(v, "data", None)
                if d is None:
                    try: d = v["data"]
                    except Exception: d = v
                out[n] = str(d)[:1500]
            for cn in ("TotalDamageAlgo", "AccurateAlgo"):
                c = getattr(a, cn, None)
                if c is not None:
                    out["cls_" + cn] = [x for x in dir(c) if not x.startswith("_")][:40]
        except Exception as e:
            out["e"] = type(e).__name__ + ":" + str(e)[:80]
        _clog("ALGODATA " + json.dumps(out, ensure_ascii=False)[:2800])
        setattr(g, "_AD_DONE", True)
    except Exception:
        pass


def _algodata2(report):
    out = {}
    try:
        a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
        for n in ("AUTO_YUHUN_CALC_CRITERIA", "AUTO_YUHUN_CALC_BASE_ATTR", "AUTO_YUHUN_SINGLE_ATTR_RATE",
                  "AUTO_YUHUN_SUIT_ATTR_RATE", "AUTO_YUHUN_RAND_ATTR_RATE", "AUTO_YUHUN_CALC_EQUIP_POS"):
            v = getattr(a, n, None)
            if v is None: continue
            try:
                ks = list(v.keys())
                out[n] = {str(k): str(v.get(k, v[k] if hasattr(v, "__getitem__") else "")) [:500] for k in ks[:8]}
            except Exception as e:
                out[n] = "err " + type(e).__name__ + " " + str(v)[:200]
    except Exception as e:
        out["e"] = type(e).__name__
    report["algodata2"] = out


def _algodata3(report):
    out = {}
    try:
        a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
        v = getattr(a, "AUTO_YUHUN_CALC_CRITERIA", None)
        out["dir"] = [k for k in dir(v) if not k.startswith("__")][:40]
        try: out["len"] = len(v)
        except Exception: pass
        for meth in ("items", "keys", "values", "get"):
            try:
                out["has_" + meth] = callable(getattr(v, meth, None))
            except Exception: pass
        try: out["iter"] = str(next(iter(v)))[:200]
        except Exception as e: out["iter_err"] = type(e).__name__
        try: out["getitem0"] = str(v[0])[:200]
        except Exception as e: out["getitem_err"] = type(e).__name__ + ":" + str(e)[:60]
        try:
            out["repr1"] = repr(v)[:500]
        except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["algodata3"] = out


def _algodata4(report):
    out = {}
    try:
        a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
        v = getattr(a, "AUTO_YUHUN_CALC_CRITERIA", None)
        dm = getattr(v, "_dataModule", None); dn = getattr(v, "dataName", None)
        out["dataName"] = str(dn)[:100]
        out["dm"] = str(dm)[:120]
        d = None
        if dm is not None and dn:
            try: d = getattr(dm, dn, None)
            except Exception: pass
        out["d_type"] = type(d).__name__
        if d is not None:
            try: out["d"] = str(d)[:800]
            except Exception: pass
            try:
                ks = list(d.keys())[:10] if hasattr(d, "keys") else None
                out["dkeys"] = [str(k) for k in (ks or [])]
            except Exception: pass
        out["auto_yuhun_mods"] = [m for m in sys.modules.keys() if "auto_yuhun" in m.lower()][:20]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["algodata4"] = out


def _algodata5(report):
    out = {}
    try:
        dm = sys.modules.get("com.data.cdata.auto_yuhun_criteria_expression")
        out["attrs"] = [k for k in dir(dm) if not k.startswith("_")][:30]
        for a in ("data", "bin_data", "info"):
            d = getattr(dm, a, None)
            if d is not None:
                out[a] = str(d)[:1000]
                try: out[a + "_keys"] = [str(k) for k in list(d.keys())[:10]]
                except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["algodata5"] = out


def _algodata6(report):
    out = {}
    try:
        a = sys.modules.get("module.yuhun_setting.YuhunAlgo")
        for n in ("AUTO_YUHUN_CALC_BASE_ATTR", "AUTO_YUHUN_SINGLE_ATTR_RATE", "AUTO_YUHUN_SUIT_ATTR_RATE",
                  "AUTO_YUHUN_RAND_ATTR_RATE", "AUTO_YUHUN_CALC_EQUIP_POS", "AUTO_YUHUN_CALC_CRITERIA"):
            v = getattr(a, n, None)
            dm = getattr(v, "_dataModule", None) if v is not None else None
            if dm is None: continue
            bd = getattr(dm, "bin_data", None)
            if bd is None:
                bd = getattr(dm, "data", None)
            out[n] = str(bd)[:1600]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["algodata6"] = out


def _yuhun_result_read(report):
    out = {}
    try:
        m = sys.modules.get("module.yuhun_setting.YuhunMatchLogic")
        if m is None:
            report["yres"] = "no module"; return
        try: out["calcing"] = str(m.get_calcing_hero_uid())
        except Exception as e: out["calcing_err"] = type(e).__name__
        try: r = m.get_cur_calc_result(); out["result_type"] = type(r).__name__; out["result"] = str(r)[:1500]
        except Exception as e: out["result_err"] = type(e).__name__ + ":" + str(e)[:80]
        try: out["score"] = str(m.get_equip_score())
        except Exception as e: out["score_err"] = type(e).__name__
        try: out["suit"] = str(m.get_cur_calc_suit_list())[:300]
        except Exception as e: pass
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["yres"] = out


def _yuhun_result_read2(report):
    out = {}
    try:
        m = sys.modules.get("module.yuhun_setting.YuhunMatchLogic")
        uid = None
        try: uid = m.get_calcing_hero_uid()
        except Exception: pass
        g = _g(); p = getattr(g, "player1", None)
        if not uid:
            heroes = getattr(p, "heroes", None) or {}
            for u, h in heroes.items():
                try:
                    if int(getattr(h, "heroId", 0)) == 393 or "雪" in str(getattr(h, "name", "")):
                        pass
                except Exception: pass
        out["uid"] = str(uid)
        try:
            r = m.get_cur_calc_result(uid)
            out["type"] = type(r).__name__
            try: out["len"] = len(r)
            except Exception: pass
            out["head"] = str(r)[:1200]
        except Exception as e:
            out["err"] = type(e).__name__ + ":" + str(e)[:80]
        try:
            h = (getattr(p, "heroes", None) or {}).get(uid)
            if h is not None:
                out["hero"] = {"uid": uid, "heroId": getattr(h, "heroId", None), "name": str(getattr(h, "name", ""))[:30]}
                try:
                    res = m.get_calc_result_equip(h)
                    out["equip_result"] = str(res)[:800]
                except Exception as e:
                    out["equip_err"] = type(e).__name__ + ":" + str(e)[:60]
        except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["yres2"] = out


def _hero_speed_read(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        h = (getattr(p, "heroes", None) or {}).get("e875083e6169dd8b27e5023a")
        if h is None: report["hspeed"] = "no hero"; return
        names = [k for k in dir(h) if ("speed" in k.lower() or "attr" in k.lower())]
        out["names"] = names[:40]
        for n in ("speed", "speedValue", "getSpeed", "attrDict", "_attrDict", "_attr_dict"):
            try: out[n] = str(getattr(h, n, None))[:300]
            except Exception as e: out[n] = type(e).__name__
        for meth in ("getAttrValue", "getTotalAttr", "getAttr", "getFinalAttr", "getHeroAttr", "calcAttr"):
            try:
                f = getattr(h, meth, None)
                if callable(f): out["call_" + meth] = str(f())[:200]
            except Exception as e:
                out["call_" + meth] = type(e).__name__ + ":" + str(e)[:60]
        try: out["vars_keys"] = [k for k in vars(h).keys() if "speed" in k.lower() or "attr" in k.lower()][:30]
        except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hspeed"] = out


def _hero_attr_read(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        h = (getattr(p, "heroes", None) or {}).get("e875083e6169dd8b27e5023a")
        for n in ("total_attr", "all_attrs", "rattr"):
            v = getattr(h, n, None)
            out[n] = str(v)[:800] if v is not None else None
        for meth in ("getAwakeBattleAttr", "getUnAwakeBattleAttr"):
            f = getattr(h, meth, None)
            if callable(f):
                try: out[meth] = str(f())[:500]
                except Exception as e: out[meth] = type(e).__name__ + ":" + str(e)[:60]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hattr"] = out


def _hero_attr_helper(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        h = (getattr(p, "heroes", None) or {}).get("e875083e6169dd8b27e5023a")
        helper = h.getAwakeBattleAttr()
        out["dir"] = [k for k in dir(helper) if not k.startswith("__")][:40]
        for k in ("attr", "attrs", "_attr", "attrDict", "_attrDict", "getAttr"):
            try:
                v = getattr(helper, k, None)
                if callable(v):
                    try: v = v()
                    except Exception: pass
                out[k] = str(v)[:400]
            except Exception: pass
        try: out["vars"] = str(vars(helper))[:600]
        except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hattrh"] = out


def _hero_equips_read(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        h = (getattr(p, "heroes", None) or {}).get("e875083e6169dd8b27e5023a")
        if h is None: report["heq"] = "no hero"; return
        out["equips"] = [str(x) for x in (getattr(h, "_equips", None) or [])]
        out["inHero"] = str(getattr(h, "inHero", None))[:100]
        inv = getattr(p, "inventory", None) or {}
        det = {}
        for u in out["equips"]:
            e = inv.get(u)
            if e is None: continue
            det[u] = [str(getattr(e, "_suitId", None)), str(getattr(e, "_equipId", None)), str(getattr(e, "_qua", None)), str(getattr(e, "_strongLevel", None)),
                      str(getattr(e, "_rattr", None))[:200], str(getattr(e, "_randAttrRates", None))[:200]]
        out["detail"] = det
        out["h_attr"] = str(getattr(h, "getAwakeBattleAttr", lambda: None)())[:100]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["heq"] = out


def _verify_v4(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        inv = getattr(p, "inventory", None) or {}
        uu = ["ef5cc98d43c1f099f9d026df","e54a80d7afebe6a273cef0ab","1dc8a93dd6ece3f0c79e40c3","603e511401bdeed817aef1ce","20675b2e60f4bf85746f580c","fdbb4c7f07103c865e18c10f"]
        out["present"] = [u[:8] for u in uu if u in inv]
        out["missing"] = [u[:8] for u in uu if u not in inv]
        sn = {}
        for u in uu:
            e = inv.get(u)
            if e is None: continue
            sn[u[:8]] = [str(getattr(e, "_suitId", None)), str(getattr(e, "_equipId", None)), str(getattr(e, "_rattr", None))[:160], str(getattr(e, "_randAttrRates", None))[:160]]
        out["detail"] = sn
        out["sn_done"] = str(getattr(g, "_SN_DONE", None))
        out["sn_i"] = str(getattr(g, "_SN_I", None))
        m = sys.modules.get("module.yuhun_setting.YuhunMatchLogic")
        if m is not None:
            try:
                r = m.get_cur_calc_result("e875083e6169dd8b27e5023a")
                out["top"] = str(r[:2])[:600] if r else "empty"
            except Exception as e:
                out["res_err"] = type(e).__name__ + ":" + str(e)[:60]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["v4"] = out


def _list_all_res(report):
    out = []
    try:
        m = sys.modules.get("module.yuhun_setting.YuhunMatchLogic")
        r = m.get_cur_calc_result("e875083e6169dd8b27e5023a") or []
        for it in r[:15]:
            out.append([round(it.get("score", 0), 1), [str(u)[:8] for u in it.get("uuids", [])]])
    except Exception as e:
        out = [type(e).__name__, str(e)[:80]]
    report["allres"] = out


def _hunling_look(report):
    out = {}
    try:
        ms = [k for k in sys.modules.keys() if "hunling" in k.lower()]
        out["mods"] = ms[:60]
        g = _g(); p = getattr(g, "player1", None)
        hl = getattr(p, "hunling_logic", None)
        if isinstance(hl, dict):
            out["hl_keys"] = list(hl.keys())[:20]
            souls = hl.get("souls") or {}
            if souls:
                k0 = next(iter(souls))
                out["sample"] = [k0, str(souls[k0])[:400]]
            out["yys"] = str(hl.get("yys_hunling"))[:200]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hl"] = out


def _give_hunling_tick():
    try:
        g = _g()
        if g is None: return
        p = getattr(g, "player1", None)
        if p is None: return
        path = os.path.join(_SUPDIR or "", "give_hunling.json")
        if not os.path.isfile(path): return
        try:
            req = json.load(open(path, encoding="utf-8"))
        except Exception:
            return
        hl = getattr(p, "hunling_logic", None)
        if not isinstance(hl, dict): return
        souls = hl.get("souls")
        if not isinstance(souls, dict): return
        tid = int(req.get("id", 104)); marks = list(req.get("marks") or [22, 22, 22])
        for k, v in list(souls.items()):
            if isinstance(v, dict) and int(v.get("id", 0)) == tid and list(v.get("marks") or []) == marks:
                pass
                return
        uid = req.get("uid") or ("%024x" % random.getrandbits(96))
        tpl = None
        for v in souls.values():
            if isinstance(v, dict):
                tpl = v; break
        o = dict(tpl) if isinstance(tpl, dict) else {}
        o.update({"uid": uid, "id": tid, "star": 6, "lv": 20, "exp": 0,
                  "time": int(time.time()), "lock": True, "like": True, "shiny": False})
        o["marks"] = marks
        if req.get("name"): o["name"] = req["name"]
        souls[uid] = o
        _clog("HUNLING given uid=%s id=%s marks=%s" % (uid, tid, marks))
    except Exception as e:
        try: _clog("HUNLING err %s" % type(e).__name__)
        except Exception: pass


def _hunling_look2(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hl = getattr(p, "hunling_logic", None)
        if isinstance(hl, dict):
            out["hl_keys"] = list(hl.keys())[:20]
            souls = hl.get("souls") or {}
            out["souls_n"] = len(souls)
            out["ours"] = str(souls.get("096e423619e1d806fcdf1fd8"))[:300]
            out["yys_hunling"] = str(hl.get("yys_hunling"))[:300]
        out["p_hunling_names"] = [k for k in dir(p) if "hunling" in k.lower()][:60]
        mods = [k for k in sys.modules.keys() if "hunling" in k.lower()]
        out["mods"] = mods[:40]
        for mn in mods[:6]:
            m = sys.modules.get(mn)
            try:
                out["mod_" + mn] = [k for k in dir(m) if not k.startswith("_")][:40]
            except Exception: pass
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hl2"] = out


def _hunling_mod_look(report):
    out = {}
    for mn in ("module_new.hunling.logic.hunling_logic", "module_new.hunling.logic.hunling_data", "com.Hunling"):
        m = sys.modules.get(mn)
        if m is None: out[mn] = "none"; continue
        try:
            names = [k for k in dir(m) if not k.startswith("_")]
            out[mn] = names[:60]
            hits = [k for k in names if any(w in k.lower() for w in ("equip", "wear", "set", "use", "assign", "yys", "take", "on", "favor"))]
            out[mn + "_hits"] = hits[:40]
            for k in hits[:10]:
                v = getattr(m, k)
                co = getattr(v, "__code__", None)
                if co is not None:
                    out[mn + "." + k] = {"args": list(co.co_varnames[:co.co_argcount])[:8], "names": [str(x) for x in co.co_names][:20]}
        except Exception as e:
            out[mn] = "err " + type(e).__name__
    report["hlmod"] = out


def _hunling_look3(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        names = [k for k in dir(p) if "hunling" in k.lower() or "qiling" in k.lower()]
        out["n"] = len(names)
        out["tail"] = names[60:]
        out["hits"] = [k for k in names if any(w in k.lower() for w in ("take", "equip", "wear", "dress", "set", "change", "use", "put"))][:40]
        out["all"] = names
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hl3"] = out


def _hunling_yys_funcs(report):
    out = []
    try:
        for mn in ("module_new.hunling.logic.hunling_logic", "module_new.hunling.logic.hunling_data", "avatarmembers.HunlingMember"):
            m = sys.modules.get(mn)
            if m is None: continue
            for k in dir(m):
                v = getattr(m, k, None)
                co = getattr(v, "__code__", None)
                if co is None: continue
                if any("yys_hunling" in str(x) for x in co.co_names):
                    out.append([mn, k, list(co.co_varnames[:co.co_argcount])[:6], [str(x) for x in co.co_names][:20]])
    except Exception as e:
        out.append(["e", type(e).__name__, str(e)[:60]])
    report["hlyys"] = out[:20]


def _hunling_follow_look(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hl = getattr(p, "hunling_logic", None) or {}
        for k in ("follow", "show_list", "solution_infos"):
            out[k] = str(hl.get(k))[:400]
        for nm in ("hunling_logic_set_follow", "hunling_logic_set_follow_cb"):
            f = getattr(p, nm, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[nm] = {"args": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])[:10],
                           "names": [str(x) for x in co.co_names][:20],
                           "consts": [str(x)[:40] for x in co.co_consts][:10]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hlf"] = out


def _hunling_follow_hook():
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None:
            return
        if getattr(g, "_HLF_OK", False):
            return
        def w(follow=None, *a, **kw):
            try:
                hl = getattr(p, "hunling_logic", None)
                if isinstance(hl, dict):
                    hl["follow"] = str(follow or "")
                _clog("HOOK set_follow -> %s" % str(follow)[:60])
                try:
                    u = getattr(g, "uiMgr", None)
                    insts = getattr(u, "_uiInstMap", None) or {}
                    for nm, it in list(insts.items()):
                        if "unling" in str(nm) or "Qiling" in str(nm):
                            for meth in ("refresh", "refreshUI", "refreshData", "refreshView", "updateUI"):
                                f2 = getattr(it, meth, None)
                                if callable(f2):
                                    try:
                                        f2(); _clog("  hlf refresh %s.%s ok" % (nm, meth))
                                    except Exception as ex:
                                        _clog("  hlf refresh err %s" % type(ex).__name__)
                except Exception:
                    pass
            except Exception:
                pass
            return None
        try:
            setattr(p, "hunling_logic_set_follow", w)
            setattr(g, "_HLF_OK", True)
        except Exception:
            pass
    except Exception:
        pass


def _hunling_follow_set_tick():
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None: return
        path = os.path.join(_SUPDIR or "", "set_hunling_follow.json")
        if not os.path.isfile(path): return
        try: req = json.load(open(path, encoding="utf-8"))
        except Exception: return
        hl = getattr(p, "hunling_logic", None)
        if not isinstance(hl, dict): return
        uid = req.get("uid") or ""
        if uid and uid in (hl.get("souls") or {}):
            hl["follow"] = uid
            _clog("HL follow set -> %s" % uid)
        try: os.replace(path, path + ".done")
        except Exception: pass
    except Exception:
        pass


def _hlyys_req(report):
    hits = []
    try:
        for mn in list(sys.modules.keys()):
            if "hunling" not in mn.lower() and "qiling" not in mn.lower():
                continue
            m = sys.modules.get(mn)
            if m is None: continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:2000]:
                co = getattr(v, "__code__", None)
                if co is None:
                    f = getattr(v, "__func__", None)
                    co = getattr(f, "__code__", None) if f is not None else None
                if co is None: continue
                if any("yys_hunling" in str(x) for x in co.co_names):
                    hits.append([mn, k, list(co.co_varnames[:co.co_argcount])[:8], [str(x) for x in co.co_names][:25]])
    except Exception as e:
        hits.append(["e", type(e).__name__, str(e)[:60]])
    report["hyreq"] = hits[:30]


def _yys_methods(report):
    try:
        g = _g(); p = getattr(g, "player1", None)
        report["yysmethods"] = [k for k in dir(p) if "yys" in k.lower()][:80]
    except Exception as e:
        report["yysmethods"] = "err " + type(e).__name__


def _hmember_look(report):
    out = {}
    try:
        m = sys.modules.get("avatarmembers.HunlingMember")
        c = getattr(m, "HunlingMember", None)
        ns = [k for k in dir(c) if not k.startswith("_")]
        out["names"] = ns[:80]
        out["hits"] = [k for k in ns if ("yys" in k.lower() or "follow" in k.lower() or "equip" in k.lower() or "wear" in k.lower() or "on" == k[-2:])][:40]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hm"] = out


def _hmember_look2(report):
    try:
        m = sys.modules.get("avatarmembers.HunlingMember")
        c = getattr(m, "HunlingMember", None)
        ns = [k for k in dir(c) if not k.startswith("_")]
        report["hm2"] = {"n": len(ns),
                          "yys": [k for k in ns if "yys" in k.lower()],
                          "follow": [k for k in ns if "follow" in k.lower()],
                          "equip": [k for k in ns if "equip" in k.lower() or "wear" in k.lower()],
                          "tail": ns[80:140]}
    except Exception as e:
        report["hm2"] = type(e).__name__


def _hlyys_consts(report):
    hits = []
    try:
        for mn in list(sys.modules.keys()):
            if "hunling" not in mn.lower() and "qiling" not in mn.lower():
                continue
            m = sys.modules.get(mn)
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:3000]:
                co = getattr(v, "__code__", None)
                if co is None:
                    f = getattr(v, "__func__", None)
                    co = getattr(f, "__code__", None) if f is not None else None
                if co is None: continue
                for c in co.co_consts:
                    if isinstance(c, str) and ("yys_hunling" in c or "update_yys" in c):
                        hits.append([mn, k, c[:80]])
                        break
    except Exception as e:
        hits.append(["e", type(e).__name__, str(e)[:60]])
    report["hlconsts"] = hits[:25]


def _hunling_assign_tick():
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None: return
        hl = getattr(p, "hunling_logic", None)
        if not isinstance(hl, dict): return
        souls = hl.get("souls") or {}
        uid = None
        for k, v in list(souls.items()):
            if isinstance(v, dict) and int(v.get("id", 0)) == 104 and list(v.get("marks") or []) == [22, 22, 22]:
                uid = k; break
        if not uid: return
        yh = hl.get("yys_hunling")
        if not isinstance(yh, dict): yh = {}
        if getattr(g, "_HL_ASSIGNED", None) == uid:
            return
        yh["15"] = uid
        hl["yys_hunling"] = yh
        try:
            f = getattr(p, "hunling_logic_update_yys_hunling_cb", None)
            if callable(f):
                f({"yys_hunling": str(yh)})
        except Exception as e:
            _clog("HL assign cb err %s" % type(e).__name__)
        setattr(g, "_HL_ASSIGNED", uid)
        _clog("HL assigned yys15 -> %s" % uid)
    except Exception:
        pass


def _hunling_state_check(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hl = getattr(p, "hunling_logic", None)
        if isinstance(hl, dict):
            souls = hl.get("souls") or {}
            out["souls_n"] = len(souls)
            out["ours"] = [(k[:8], str(v.get("id")), str(v.get("marks"))) for k, v in list(souls.items())[:20] if isinstance(v, dict)]
            out["yys"] = str(hl.get("yys_hunling"))[:300]
            out["follow"] = str(hl.get("follow"))[:60]
        out["assigned"] = str(getattr(g, "_HL_ASSIGNED", None))
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hlstate"] = out


def _hunling_info_hook():
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None: return
        if getattr(g, "_HLI_OK", False): return
        orig = getattr(p, "hunling_logic_update_info_cb", None)
        if orig is None: return
        def w(*a, **kw):
            r = None
            try:
                r = orig(*a, **kw)
            except Exception as e:
                _clog("HLI orig err %s" % type(e).__name__)
            try:
                _give_hunling_tick()
                _hunling_assign_tick()
            except Exception:
                pass
            return r
        setattr(p, "hunling_logic_update_info_cb", w)
        setattr(g, "_HLI_OK", True)
    except Exception:
        pass


def _rpc_out_class_hook():
    try:
        g = _g()
        if g is None or getattr(g, "_ROCW_OK", False):
            return
        patched = 0
        for mn, mod in list(sys.modules.items()):
            try:
                for k, v in list(vars(mod).items())[:300]:
                    if not isinstance(v, type):
                        continue
                    if "callServerMethod" in vars(v):
                        orig = vars(v)["callServerMethod"]
                        if not callable(orig):
                            continue
                        def mk(orig=orig):
                            def w(self, name, *a, **kw):
                                try:
                                    _clog("OUT %s %s %s" % (str(name)[:90], str(a)[:200], str(kw)[:100]))
                                except Exception:
                                    pass
                                return orig(self, name, *a, **kw)
                            return w
                        setattr(v, "callServerMethod", mk())
                        patched += 1
            except Exception:
                continue
        setattr(g, "_ROCW_OK", True)
        _clog("ROCW patched %d classes" % patched)
    except Exception:
        pass


def _hunling_ui_look(report):
    out = {}
    try:
        for mn in list(sys.modules.keys()):
            if "hunling" not in mn.lower() and "qiling" not in mn.lower():
                continue
            m = sys.modules.get(mn)
            if m is None: continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:300]:
                if not isinstance(v, type): continue
                fs = [x for x in dir(v) if "click" in x.lower() or "dress" in x.lower() or "equip" in x.lower() or "wear" in x.lower() or "onClick" in x]
                if fs:
                    out[mn + "." + k] = fs[:20]
    except Exception as e:
        out["e"] = type(e).__name__
    report["hlui"] = out


def _hunling_btn_look(report):
    out = {}
    import importlib
    for mn, cn, fn in (("module_new.hunling.uipanel.HunlingYysSelectPanel", "HunlingYysSelectPanel", "on_yys_click"),
                       ("module_new.hunling.uipanel.HunlingPanel", "HunlingPanel", "onClick_btnFollow")):
        m = sys.modules.get(mn)
        c = getattr(m, cn, None) if m is not None else None
        f = getattr(c, fn, None) if c is not None else None
        co = getattr(f, "__code__", None)
        if co is not None:
            out[cn + "." + fn] = {"args": list(co.co_varnames[:co.co_argcount])[:10],
                                   "names": [str(x) for x in co.co_names][:40],
                                   "consts": [str(x)[:60] for x in co.co_consts][:20]}
    report["hlbtn"] = out


def _hunling_cb_look(report):
    out = {}
    for mn, cn, fn in (("module_new.hunling.uipanel.HunlingYysSelectPanel", "HunlingYysSelectPanel", "on_yys_click"),
                       ("module_new.hunling.uipanel.HunlingPanel", "HunlingPanel", "onClick_btnFollow")):
        m = sys.modules.get(mn); c = getattr(m, cn, None) if m else None
        f = getattr(c, fn, None) if c else None
        co = getattr(f, "__code__", None)
        if co is None: continue
        for cc in co.co_consts:
            if hasattr(cc, "co_name"):
                out[fn + "::" + str(cc.co_name)] = {"names": [str(x) for x in cc.co_names][:35],
                                                     "consts": [str(x)[:60] for x in cc.co_consts][:12],
                                                     "varnames": list(cc.co_varnames[:8])}
    report["hlcb"] = out


def _use_prefabteam_look(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        f = getattr(p, "hunling_logic_use_prefabTeam", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out["args"] = list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])
            out["names"] = [str(x) for x in co.co_names][:30]
            out["consts"] = [str(x)[:60] for x in co.co_consts][:12]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["usept"] = out


def _hunling_use_prefabteam_hook():
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None: return
        if getattr(g, "_HLU_OK", False): return
        def w(yys_id=None, hunling_uid=None, *a, **kw):
            try:
                hl = getattr(p, "hunling_logic", None)
                if isinstance(hl, dict):
                    yh = hl.get("yys_hunling")
                    if not isinstance(yh, dict): yh = {}
                    key = str(yys_id)
                    try:
                        hs = getattr(p, "heroes", None) or {}
                        h0 = hs.get(key)
                        if h0 is not None:
                            hid0 = getattr(h0, "heroId", None)
                            if hid0 is not None:
                                key = str(int(hid0))
                    except Exception:
                        pass
                    if hunling_uid:
                        yh[key] = str(hunling_uid)
                    else:
                        yh.pop(key, None)
                    hl["yys_hunling"] = yh
                    _clog("HOOK use_prefabTeam yys=%s uid=%s -> %s" % (key, str(hunling_uid)[:40], str(yh)[:200]))
                    try:
                        f = getattr(p, "hunling_logic_update_yys_hunling_cb", None)
                        if callable(f):
                            f({"yys_hunling": str(yh)})
                    except Exception as ex:
                        _clog("  usept cb err %s" % type(ex).__name__)
            except Exception:
                pass
            return None
        try:
            setattr(p, "hunling_logic_use_prefabTeam", w)
            setattr(g, "_HLU_OK", True)
        except Exception:
            pass
    except Exception:
        pass


def _yys_uid_look(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        h = hs.get("c5dc68160ad23960e9f52a8d")
        out["h_lookup"] = [str(getattr(h, "heroId", None)), str(getattr(h, "name", ""))[:20]] if h is not None else None
        out["yys_heroes"] = []
        for u, x in hs.items():
            try:
                hid = int(getattr(x, "heroId", 0))
            except Exception:
                continue
            if hid < 30:
                out["yys_heroes"].append([u[:10], hid, str(getattr(x, "name", ""))[:10]])
        out["all_yys_heroes"] = str(getattr(p, "yys_heroes", None))[:200]
        m = sys.modules.get("module_new.hunling.logic.hunling_logic")
        if m is not None:
            f = getattr(m, "get_yys_uid_by_hero_id", None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out["gyub"] = {"args": list(co.co_varnames[:co.co_argcount]), "names": [str(x) for x in co.co_names][:20]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["yysuid"] = out


def _bs_look(report):
    out = {}
    try:
        out["mods"] = [k for k in sys.modules.keys() if "battle" in k.lower()][:40]
        out["suitmods"] = [k for k in sys.modules.keys() if ("suit" in k.lower() or "equipsuit" in k.lower())][:20]
    except Exception as e:
        out["e"] = type(e).__name__
    report["bslook"] = out


def _huoling_look(report):
    out = {}
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        if m is None:
            report["hlsuit"] = "no module"; return
        bd = getattr(m, "bin_data", None) or getattr(m, "data", None)
        out["t"] = type(bd).__name__
        try: out["len"] = len(bd)
        except Exception: pass
        try:
            out["sample"] = str(bd[1] if hasattr(bd, "__getitem__") else None)[:300]
        except Exception as e: out["sample_err"] = type(e).__name__
        hits = []
        try:
            it = bd.items() if hasattr(bd, "items") else bd
            for k, v in list(it)[:2000]:
                s0 = str(v)
                if "火灵" in s0:
                    hits.append([str(k), s0[:400]])
        except Exception as e:
            out["iter_err"] = type(e).__name__ + ":" + str(e)[:60]
        out["hits"] = hits[:6]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["hlsuit"] = out


def _bs_start_look(report):
    out = {}
    try:
        m = sys.modules.get("battleengine.engine.RuneFbEngine")
        c = getattr(m, "RuneFbEngine", None) if m is not None else None
        if c is None:
            out["no"] = [k for k in sys.modules if "battleengine" in k][:5]
        else:
            out["mro"] = [x.__name__ for x in c.__mro__][:6]
            f = getattr(c, "startBattle", None)
            f = getattr(f, "_bs_original", f)
            co = getattr(f, "__code__", None)
            if co is not None:
                out["startBattle"] = {"args": list(co.co_varnames[:co.co_argcount])[:8],
                                       "names": [str(x) for x in co.co_names][:40],
                                       "consts": [str(x)[:60] for x in co.co_consts][:15]}
            for nm in ("op_init2", "init_engine_state"):
                g2 = getattr(c, nm, None); co2 = getattr(g2, "__code__", None)
                if co2 is not None:
                    out[nm] = {"names": [str(x) for x in co2.co_names][:30]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["bsstart"] = out


def _yys_cb_look(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        f = getattr(p, "hunling_logic_update_yys_hunling_cb", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out["args"] = list(co.co_varnames[:co.co_argcount])[:6]
            out["names"] = [str(x) for x in co.co_names][:30]
            out["consts"] = [str(x)[:60] for x in co.co_consts][:15]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["yyscb"] = out


def _yys_cb_look2(report):
    out = {}
    try:
        m = sys.modules.get("avatarmembers.HunlingMember")
        c = getattr(m, "HunlingMember", None)
        f = getattr(c, "hunling_logic_update_yys_hunling_cb", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out["args"] = list(co.co_varnames[:co.co_argcount])[:8]
            out["names"] = [str(x) for x in co.co_names][:40]
            out["consts"] = [str(x)[:60] for x in co.co_consts][:20]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["yyscb2"] = out


def _bs_wrap(owner, original):
    from functools import wraps

    @wraps(original)
    def start(self, *args, **kwargs):
        # A subclass can call super().startBattle and reset fire afterwards.
        # Resolve the current module so hot reload does not pin old handlers.
        mod = sys.modules.get("persist_cbg")
        active = getattr(mod, "_BS_ACTIVE", _BS_ACTIVE)
        eid = id(self)
        if eid in active:
            return original(self, *args, **kwargs)
        active.add(eid)
        try:
            _clog("BSW enter cls=%s id=%x owner=%s" %
                  (type(self).__name__, eid, owner.__name__))
            getattr(mod, "_gh_install", _gh_install)(force=True)
            result = original(self, *args, **kwargs)
            try:
                _clog("BSW return id=%x state=%s stamp=%s" %
                      (eid, getattr(self, "battleState", None),
                       getattr(self, "battleStateStartTime", None)))
                getattr(mod, "_gh_install", _gh_install)()
                # Only defer if THIS engine owns the hooked dispatcher.
                # An unrelated prepare in another mode is not evidence.
                if getattr(getattr(self, "prepare", None), "_gh_event", None) == "prepare":
                    _clog("BSW defer id=%x to=prepare" % eid)
                else:
                    getattr(mod, "_gh_on_start", _gh_on_start)(self)
            except Exception as ex:
                _clog("GH error id=%x %s:%s" % (eid, type(ex).__name__, str(ex)[:100]))
            return result
        finally:
            active.discard(eid)

    start._bs_original = original
    start._bs_w = True
    start._gh_refresh = True
    return start


def _battle_start_hook():
    # Inspect the actual class tree, including overrides loaded after startup.
    global _BS_SCAN
    root = getattr(sys.modules.get("battleengine.BattleEngine"), "BattleEngine", None)
    rune = getattr(sys.modules.get("battleengine.engine.RuneFbEngine"), "RuneFbEngine", None)
    if not isinstance(root, type) and isinstance(rune, type):
        root = next((b for b in rune.__mro__ if b.__name__ == "BattleEngine"), None)
    if not isinstance(root, type):
        return
    # Check the effective Rune method every tick, but avoid walking the tree
    # every frame when no modules or methods changed.
    scan = (root, getattr(root, "startBattle", None), rune,
            getattr(rune, "startBattle", None), len(sys.modules), int(time.monotonic()))
    if _BS_SCAN == scan:
        return
    _BS_SCAN = scan
    pending = [root]
    seen = set()
    while pending:
        cls = pending.pop()
        if cls in seen:
            continue
        seen.add(cls)
        try:
            pending.extend(cls.__subclasses__())
            ns = vars(cls)
            _gh_patch(cls, "prepare")
            # Delayed _start/prepare for subsequent waves need not re-enter
            # startBattle. Refresh late skill classes before the wave starts.
            _gh_patch(cls, "newRound")
            original = ns.get("startBattle")
            if not callable(original) or getattr(original, "_gh_refresh", False):
                continue
            if getattr(original, "_bs_w", False):
                if ns.get("_cbg_bs_wrapper") is not original or not hasattr(original, "_bs_original"):
                    continue
                original = original._bs_original
            wrapped = _bs_wrap(cls, original)
            cls.startBattle = wrapped
            cls._cbg_bs_wrapper = wrapped
            names = getattr(getattr(original, "__code__", None), "co_names", ())
            callbacks = [n for n in ("onBattleStartCb", "on_battle_start") if n in names]
            _clog("BSHOOK patched %s.%s refs=%s" % (cls.__module__, cls.__name__, callbacks))
        except Exception as ex:
            _clog("BSHOOK error %s %s" % (cls.__name__, type(ex).__name__))


def _suit_effect_look(report):
    out = {}
    hits = []
    try:
        out["suitmods"] = [k for k in sys.modules.keys() if "suit" in k.lower()][:40]
        for mn, m in list(sys.modules.items()):
            if m is None:
                continue
            try:
                dd = vars(m)
            except Exception:
                continue
            for k, v in list(dd.items())[:2000]:
                try:
                    co = getattr(v, "__code__", None)
                    if co is None:
                        f = getattr(v, "__func__", None)
                        co = getattr(f, "__code__", None) if f is not None else None
                    if co is None:
                        continue
                    cs = getattr(co, "co_consts", None)
                    if not cs:
                        continue
                    if any(c == 300019 or c == "300019" for c in cs) or any("火灵" in str(c) for c in cs):
                        hits.append([mn, k])
                except Exception:
                    continue
        out["hits"] = hits[:20]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["suitfx"] = out

def _cdata_equip_names(report):
    try:
        report["cdnames"] = sorted(set(k.split(".")[-1] for k in sys.modules.keys() if "cdata" in k and ("equip" in k.lower() or "suit" in k.lower() or "buff" in k.lower())))[:60]
    except Exception as e:
        report["cdnames"] = str(type(e).__name__)


def _gh_trace_hook():
    try:
        g = _g()
        scene = getattr(g, "currGameScene", None)
        ctrl = getattr(getattr(scene, "battleRender", None), "localController", None)
        engine = getattr(ctrl, "battleEngine", None)
        if engine is None: return
        if getattr(engine, "_gh_trace_w", False): return
        setattr(engine, "_gh_trace_w", True)
        import traceback
        for nm in ("onChangeGuiHuo", "callAnybodyAddGuihuoCb", "callShareGuihuoChange", "addGuihuoPerBout", "callOverflowShareGuiHuo"):
            f = getattr(engine, nm, None)
            if not callable(f): continue
            def mk(nm, f):
                def w(*a, **kw):
                    try:
                        st = traceback.extract_stack(limit=8)
                        frames = " <- ".join("%s.%s" % (fr.name, fr.lineno) for fr in st[:-1][-5:])
                        _clog("GHTRACE %s args=%s stack=%s" % (nm, str(a)[:120], frames[:600]))
                    except Exception:
                        pass
                    return f(*a, **kw)
                return w
            try:
                setattr(engine, nm, mk(nm, f))
            except Exception:
                pass
        _clog("GHTRACE installed on %s" % type(engine).__name__)
    except Exception:
        pass


def _find_obcombatstart(report):
    hits = []
    for mn, m in list(sys.modules.items()):
        if m is None: continue
        try: dd = vars(m)
        except Exception: continue
        for k, v in list(dd.items())[:3000]:
            try:
                f = v
                nm = getattr(f, "__name__", None)
                qual = getattr(f, "__qualname__", "")
                if nm == "obCombatStart" or qual.endswith("obCombatStart") or (isinstance(v, type) and "obCombatStart" in vars(v)):
                    hits.append([mn, k, qual, type(v).__name__])
            except Exception:
                continue
    report["obcs"] = hits[:20]


def _find_obcs2(report):
    hits = []
    for mn, m in list(sys.modules.items()):
        if m is None: continue
        try: dd = vars(m)
        except Exception: continue
        for k, v in list(dd.items())[:3000]:
            try:
                if not isinstance(v, type): continue
                f = v.__dict__.get("obCombatStart")
                if f is None: continue
                co = getattr(f, "__code__", None)
                if co is None: continue
                nm = [str(x) for x in co.co_names]
                if any("addGuiHuo" in x or "GuiHuo" in x for x in nm):
                    hits.append([mn, k, nm[:25]])
            except Exception:
                continue
    report["obcs2"] = hits[:25]


def _find_prepare(report):
    hits = []
    for mn, m in list(sys.modules.items()):
        if m is None: continue
        try: dd = vars(m)
        except Exception: continue
        for k, v in list(dd.items())[:3000]:
            try:
                co = getattr(v, "__code__", None)
                if co is None:
                    f = getattr(v, "__func__", None)
                    co = getattr(f, "__code__", None) if f is not None else None
                if co is None: continue
                if getattr(co, "co_name", "") == "prepare" and "obCombatStart" in [str(x) for x in co.co_names]:
                    hits.append([mn, k, [str(x) for x in co.co_names][:30]])
            except Exception:
                continue
    report["findprep"] = hits[:20]


def _obcs_mro_look(report):
    out = {}
    for mn in ("battleengine.skill.SkillComp_20016", "battleengine.skill.SkillComp_20019"):
        m = sys.modules.get(mn)
        if m is None: out[mn] = "no"; continue
        c = None
        for k, v in vars(m).items():
            if isinstance(v, type): c = v; break
        if c is None: continue
        out[mn] = {"mro": [x.__name__ for x in c.__mro__][:8],
                   "own": "obCombatStart" in vars(c)}
        for b in c.__mro__[:4]:
            if "obCombatStart" in vars(b):
                out[mn]["definer"] = b.__module__ + "." + b.__name__
    try:
        mod = sys.modules.get("battleengine.skill")
        names = [k for k in dir(mod) if "prepare" in k.lower()][:20]
        out["skillmod_prepare"] = names
    except Exception:
        pass
    report["obcsmro"] = out


def _cur_battle_engine():
    try:
        g = _g()
        scene = getattr(g, "currGameScene", None)
        ctrl = getattr(getattr(scene, "battleRender", None), "localController", None)
        return getattr(ctrl, "battleEngine", None)
    except Exception:
        return None


def _gh_event_engine(obj):
    # The scene may still point at the previous battle while preparing.
    from weakref import ReferenceType
    if callable(getattr(obj, "getLocalController", None)):
        return obj
    engine = getattr(obj, "battleEngine", None)
    if engine is None:
        entity = getattr(obj, "entity", None)
        if isinstance(entity, ReferenceType):
            entity = entity()
        engine = getattr(entity, "battleEngine", None)
    return engine() if isinstance(engine, ReferenceType) else engine


def _gh_patch(owner, name):
    from functools import wraps
    orig = vars(owner).get(name)
    if not callable(orig) or getattr(orig, "_gh_event", False):
        return
    code = getattr(orig, "__code__", None)
    if code is None:
        return
    if name == "obCombatStart" and getattr(orig, "_gh_ob", False):
        # Upgrade only the previous local mk(orig) wrapper, never stack it.
        if code.co_freevars != ("orig",) or "_gh_on_start" not in code.co_names:
            return
        orig = orig.__closure__[0].cell_contents
    label = "%s.%s" % (owner.__name__, name)

    @wraps(orig)
    def event(*args, **kwargs):
        mod = sys.modules.get("persist_cbg")
        if name == "newRound":
            getattr(mod, "_gh_install", _gh_install)(force=True)
            return orig(*args, **kwargs)

        # A single prepare can call many observers, including cached bound
        # methods. Let them all finish (and let 火灵 add first) before writing.
        stack = getattr(mod, "_GH_PREPARING", _GH_PREPARING)
        stack.append(None)
        try:
            result = orig(*args, **kwargs)
        finally:
            observed = stack.pop()
        try:
            engine = _gh_event_engine(args[0] if args else None)
            if engine is None:
                engine = observed
            if stack:
                if engine is not None:
                    stack[-1] = engine
            else:
                if engine is None:
                    engine = _cur_battle_engine()
                log = getattr(mod, "_clog", _clog)
                if engine is None:
                    log("OBHOOK miss %s no-engine" % label)
                else:
                    log("OBHOOK hit %s id=%x stamp=%s" %
                        (label, id(engine), getattr(engine, "battleStateStartTime", None)))
                    getattr(mod, "_gh_on_start", _gh_on_start)(engine, name)
                    try:
                        f2 = getattr(mod, "_nz_battle_tick", None)
                        if f2: f2()
                    except Exception:
                        pass
        except Exception as ex:
            _clog("GH error %s %s:%s" % (label, type(ex).__name__, str(ex)[:100]))
        return result

    event._gh_event = name
    if name == "obCombatStart":
        event._gh_ob = True
    try:
        setattr(owner, name, event)
    except Exception as ex:
        return _clog("OBHOOK error %s %s" % (label, type(ex).__name__))
    _clog("OBHOOK patched %s.%s" % (getattr(owner, "__module__", ""), label))


def _obcs_hook(force=False):
    global _OB_SCAN
    scan = (len(sys.modules), int(time.monotonic()))
    if not force and _OB_SCAN == scan:
        return
    _OB_SCAN = scan
    seen = set()
    for mn, mod in list(sys.modules.items()):
        if mod is None or not isinstance(mn, str) or not hasattr(mod, "__name__"):
            continue
        try:
            ns = vars(mod)
            if "prepare" in ns:
                _gh_patch(mod, "prepare")
            for cls in list(ns.values()):
                if not isinstance(cls, type) or id(cls) in seen:
                    continue
                seen.add(id(cls))
                fields = vars(cls)
                if "prepare" in fields:
                    _gh_patch(cls, "prepare")
                if "obCombatStart" in fields:
                    _gh_patch(cls, "obCombatStart")
        except Exception as ex:
            _clog("OBHOOK error %s %s" % (mn, type(ex).__name__))


def _gh_install(force=False):
    try:
        if not _observe_mode():
            _battle_start_hook()
            _obcs_hook(force)
    except Exception as ex:
        _clog("OBHOOK install error %s:%s" % (type(ex).__name__, str(ex)[:100]))


class _GHFirstEngine:
    """One-shot cold-start bridge: preserve the game's own module loader."""
    _gh_target = "battleengine.BattleEngine"
    resolving = False

    def find_spec(self, fullname, path=None, target=None):
        if fullname != self._gh_target or self.resolving:
            return None
        from importlib.util import find_spec
        self.resolving = True
        try:
            spec = find_spec(fullname)
        finally:
            self.resolving = False
        if spec is None or not hasattr(spec.loader, "exec_module"):
            return None
        self.loader = spec.loader
        spec.loader = self
        return spec

    def create_module(self, spec):
        create = getattr(self.loader, "create_module", None)
        return create(spec) if create else None

    def exec_module(self, module):
        module.__spec__.loader = module.__loader__ = self.loader
        self.loader.exec_module(module)
        if self in sys.meta_path:
            sys.meta_path.remove(self)
        mod = sys.modules.get("persist_cbg")
        getattr(mod, "_gh_install", _gh_install)(force=True)


# The hot loader publishes _SUPDIR only after exec_module returns.
_hot_dir = os.path.dirname(globals().get("__file__", ""))
if os.path.basename(_hot_dir) == "hot":
    _SUPDIR = os.path.dirname(_hot_dir)
    if (not _observe_mode() and _GHFirstEngine._gh_target not in sys.modules
            and not any(getattr(f, "_gh_target", None) == _GHFirstEngine._gh_target
                        for f in sys.meta_path)):
        sys.meta_path.insert(0, _GHFirstEngine())
        _clog("OBHOOK waiting battleengine.BattleEngine")
_gh_install()


def _find_battle_end_caller(report):
    hits = []
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:4000]:
                try:
                    f = v
                    co = getattr(f, "__code__", None)
                    if co is None:
                        ff = getattr(f, "__func__", None)
                        co = getattr(ff, "__code__", None) if ff is not None else None
                    if co is None: continue
                    cs = getattr(co, "co_consts", ()) or ()
                    if any(isinstance(c, str) and "on_client_battle_end" in c for c in cs):
                        hits.append([mn, k, [str(x) for x in (co.co_names or ())][:30], list(co.co_varnames[:co.co_argcount+co.co_kwonlyargcount])[:8]])
                except Exception:
                    continue
    except Exception as e:
        hits.append(["e", type(e).__name__])
    report["becaller"] = hits[:20]


def _find_battle_end_payload(report):
    hits = []
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:4000]:
                try:
                    co = getattr(v, "__code__", None)
                    if co is None:
                        ff = getattr(v, "__func__", None)
                        co = getattr(ff, "__code__", None) if ff is not None else None
                    if co is None: continue
                    cs = [str(c) for c in (co.co_consts or ()) if isinstance(c, str)]
                    if ("is_win" in cs and "begin_time" in cs) or ("total_time" in cs and "detail" in cs):
                        hits.append([mn, k, [str(x) for x in (co.co_names or ())][:35], list(co.co_varnames[:co.co_argcount+co.co_kwonlyargcount])[:8]])
                except Exception:
                    continue
    except Exception as e:
        hits.append(["e", type(e).__name__])
    report["bepayload"] = hits[:20]


def _find_battle_end_payload2(report):
    hits = []
    def check(mn, owner, k, f):
        try:
            co = getattr(f, "__code__", None)
            if co is None: return
            cs = [str(c) for c in (co.co_consts or ()) if isinstance(c, str)]
            if any("on_client_battle_end" in c for c in cs) or ("is_win" in cs and "begin_time" in cs):
                hits.append([mn, owner, k, [str(x) for x in (co.co_names or ())][:30], list(co.co_varnames[:co.co_argcount+co.co_kwonlyargcount])[:8]])
        except Exception:
            pass
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:4000]:
                try:
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:500]:
                            check(mn, k, kk, vv)
                    else:
                        check(mn, "-", k, v)
                except Exception:
                    continue
    except Exception:
        pass
    report["bepayload2"] = hits[:25]


def _find_battle_end_payload3(report):
    hits = []
    def check(mn, owner, k, f):
        try:
            co = getattr(f, "__code__", None)
            if co is None: return
            cs = [str(c) for c in (co.co_consts or ()) if isinstance(c, str)]
            nm = [str(x) for x in (co.co_names or ())]
            if any("battle_end" in c for c in cs) or "on_client_battle_end" in nm:
                hits.append([mn, owner, k, [x for x in nm if "battle" in x.lower() or "client" in x.lower()][:20], [c[:60] for c in cs if "battle" in c.lower() or "client" in c.lower()][:10]])
        except Exception:
            pass
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:4000]:
                try:
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:500]:
                            check(mn, k, kk, vv)
                    else:
                        check(mn, "-", k, v)
                except Exception:
                    continue
    except Exception:
        pass
    report["bepayload3"] = hits[:20]


def _find_battle_detail_builder(report):
    hits = []
    def check(mn, owner, k, f):
        try:
            co = getattr(f, "__code__", None)
            if co is None: return
            cs = [str(c) for c in (co.co_consts or ()) if isinstance(c, str)]
            if "battleMode" in cs or "battleParam" in cs:
                hits.append([mn, owner, k, [str(x) for x in (co.co_names or ())][:30], [c[:50] for c in cs if "battle" in c.lower()][:12]])
        except Exception:
            pass
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:4000]:
                try:
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:500]:
                            check(mn, k, kk, vv)
                    else:
                        check(mn, "-", k, v)
                except Exception:
                    continue
    except Exception:
        pass
    report["bebuild"] = hits[:25]


def _doufa_scene_look(report):
    out = {}
    try:
        m = sys.modules.get("scenemembers.DoufaRobotScene")
        out["mods"] = [k for k in sys.modules.keys() if "Doufa" in k or "Pvp" in k or "BattleScene" in k][:30]
        if m is not None:
            out["attrs"] = [k for k in dir(m) if not k.startswith("_")][:40]
            for k in dir(m):
                v = getattr(m, k)
                if isinstance(v, type):
                    fs = [x for x in dir(v) if "finish" in x.lower() or "end" in x.lower() or "result" in x.lower() or "battle" in x.lower()]
                    out["cls_"+k] = fs[:30]
                    if "finish" in str(fs).lower() or any("finish" in x.lower() for x in fs):
                        for f2 in fs:
                            if "finish" in f2.lower():
                                f = getattr(v, f2)
                                co = getattr(f, "__code__", None)
                                if co is not None:
                                    out["code_"+f2] = [str(x) for x in co.co_names][:30]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["doufa"] = out


def _import_scene_look(report):
    out = {}
    for nm in ("scenemembers.PvpSceneBase", "scenemembers.DoufaRobotScene", "scene.DoufaRobotScene"):
        try:
            m = __import__(nm, fromlist=["*"])
        except Exception as e:
            out[nm] = "imp_err " + type(e).__name__ + ":" + str(e)[:80]
            continue
        names = [k for k in dir(m) if not k.startswith("_")][:60]
        out[nm] = names
        for k in names:
            v = getattr(m, k)
            if isinstance(v, type):
                fs = [x for x in dir(v) if any(w in x.lower() for w in ("finish", "battle_end", "battleend", "result"))][:20]
                if fs:
                    out[nm + "." + k] = fs
                    for f2 in fs:
                        f = getattr(v, f2)
                        co = getattr(f, "__code__", None)
                        if co is not None:
                            out[nm + "." + k + "." + f2] = {"names": [str(x) for x in co.co_names][:30], "consts": [str(x)[:50] for x in co.co_consts][:12]}
    report["scenelook"] = out


def _doufa_engine_look(report):
    out = {}
    for nm in ("battleengine.engine.DoufaRobotEngine", "battleengine.engine.PveBattleEngine"):
        try:
            m = __import__(nm, fromlist=["*"])
        except Exception as e:
            out[nm] = "err " + type(e).__name__
            continue
        names = [k for k in dir(m) if not k.startswith("_")][:30]
        out[nm] = names
        for k in names:
            v = getattr(m, k)
            if isinstance(v, type):
                fs = [x for x in dir(v) if any(w in x.lower() for w in ("end", "result", "detail", "win", "data"))][:30]
                out[nm + "." + k] = fs
    report["dfeng"] = out


def _find_doufa_battle_id_builder(report):
    hits = []
    def check(mn, owner, k, f):
        try:
            co = getattr(f, "__code__", None)
            if co is None: return
            cs = [str(c) for c in (co.co_consts or ()) if isinstance(c, str)]
            nm = [str(x) for x in (co.co_names or ())]
            if any("DoufaRobotEngine" in c for c in cs) or any("DoufaRobotEngine" in x for x in nm):
                hits.append([mn, owner, k, nm[:20], [c[:40] for c in cs if "Doufa" in c][:5]])
        except Exception:
            pass
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:4000]:
                try:
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:500]:
                            check(mn, k, kk, vv)
                    else:
                        check(mn, "-", k, v)
                except Exception:
                    continue
    except Exception:
        pass
    report["dfbid"] = hits[:25]


def _import_pvp_panel_look(report):
    out = {}
    try:
        m = __import__("module.pvp.pvp_season_202406.PvpSeason202406MainPanel", fromlist=["*"])
        c = None
        for k in dir(m):
            v = getattr(m, k)
            if isinstance(v, type) and "PvpSeason202406MainPanel" in k:
                c = v; break
        if c is None:
            out["no"] = [k for k in dir(m) if not k.startswith("_")][:20]
        else:
            f = getattr(c, "initState", None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out["initState"] = {"args": list(co.co_varnames[:co.co_argcount])[:5],
                                    "names": [str(x) for x in co.co_names][:40],
                                    "consts": [str(x)[:60] for x in co.co_consts][:20]}
            out["methods"] = [k for k in dir(c) if "prize" in k.lower()][:20]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:100]
    report["pvppanel"] = out


def _pvp_panel_patch():
    try:
        m = __import__("module.pvp.pvp_season_202406.PvpSeason202406MainPanel", fromlist=["*"])
        c = None
        for k in dir(m):
            v = getattr(m, k)
            if isinstance(v, type) and "PvpSeason202406MainPanel" in k:
                c = v; break
        if c is None: return

        class _PVPDummy(object):
            def __getattr__(self, k): return self
            def __call__(self, *a, **kw): return None
            def __bool__(self): return False
            def __repr__(self): return "<pvpDummy>"
        _dummy = _PVPDummy()

        if not getattr(c, "_pvp_getattr_installed", False):
            def _g(self, name):
                if name in ("prizeBtn01", "prizeBtn02", "prizeBtn03"):
                    return _dummy
                raise AttributeError(name)
            try:
                c.__getattr__ = _g
                c._pvp_getattr_installed = True
                _clog("PVPPANEL getattr dummy installed")
            except Exception:
                pass

        ip = c.__dict__.get("initPvpSeason")
        if ip is not None and not getattr(ip, "_pvp_initpvp_patched", False):
            _ip = ip; _c = c
            def _wip(self, *a, **kw):
                try:
                    return _ip(self, *a, **kw)
                except Exception as e:
                    _clog("PVPPANEL initPvpSeason err %s:%s" % (type(e).__name__, str(e)[:80]))
                    return None
            _wip._pvp_initpvp_patched = True
            try:
                setattr(_c, "initPvpSeason", _wip)
                _clog("PVPPANEL initPvpSeason guard installed")
            except Exception:
                pass
        f = c.__dict__.get("initState")
        if f is None: return
        if getattr(f, "_pvp_init_patched2", False):
            return
        orig = f
        if getattr(orig, "_pvp_init_patched", False):
            try:
                orig = orig.__closure__[0].cell_contents
            except Exception:
                return
        def w(self, *a, **kw):
            try:
                return orig(self, *a, **kw)
            except Exception as e:
                _clog("PVPPANEL initState err %s:%s" % (type(e).__name__, str(e)[:80]))
                for meth in ("closePanel", "onCloseBtnClick", "doUICloseAction", "onReturnBtnClick", "close"):
                    f2 = getattr(self, meth, None)
                    if callable(f2):
                        try:
                            f2(); _clog("PVPPANEL closed via %s" % meth); break
                        except Exception:
                            pass
                return None
        w._pvp_init_patched = True
        w._pvp_init_patched2 = True
        try: setattr(c, "initState", w)
        except Exception: pass
    except Exception:
        pass


def _pvp_unstick(report):
    out = {}
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        it = insts.get("PvpSeason202406MainPanel")
        if it is None:
            report["pvp_unstick"] = "no panel"; return
        tried = {}
        for meth in ("closePanel", "onCloseBtnClick", "doUICloseAction", "onReturnBtnClick", "close"):
            f2 = getattr(it, meth, None)
            if callable(f2):
                try:
                    f2(); tried[meth] = "ok"; break
                except Exception as e:
                    tried[meth] = type(e).__name__
        report["pvp_unstick"] = tried
    except Exception as e:
        report["pvp_unstick"] = type(e).__name__ + ":" + str(e)[:60]


def _pvp_forge_payload():
    now = time.time()
    return {"mode": 1010, "battle_id": 0, "is_win": True,
            "begin_time": now - 20.0, "total_time": 20.0,
            "detail": {"battleMode": 1010, "battleParam": None, "battle_id": 0,
                       "round": 1, "total_damage": 9999999,
                       "total_battle_time": 10, "real_battle_time": 5}}


def _pvp_forge_enabled():
    try:
        p = os.path.join(_SUPDIR or "", "pvp_forge.flag")
        if not os.path.isfile(p):
            return False
        try:
            return open(p, encoding="utf-8").read().strip().lower() != "off"
        except Exception:
            return True
    except Exception:
        return False


def _pvp_forge_hook():
    try:
        g = _g()
        if g is None or getattr(g, "_PFP_OK", False):
            return
        patched = 0
        for mn, mod in list(sys.modules.items()):
            try: dd = vars(mod)
            except Exception: continue
            for k, v in list(dd.items()):
                if not isinstance(v, type): continue
                if "callServerMethod" not in vars(v): continue
                orig = vars(v)["callServerMethod"]
                if not callable(orig) or getattr(orig, "_pvp_forge", False): continue
                def mk(orig):
                    def w(self, name, *a, **kw):
                        r = orig(self, name, *a, **kw)
                        try:
                            if name == "on_client_battle_begin":
                                d = a[0] if a else None
                                if isinstance(d, dict) and d.get("mode") == 1010 and _pvp_forge_enabled():
                                    _clog("PVPFORGE begin seen -> send forged end")
                                    try:
                                        orig(self, "on_client_battle_end", _pvp_forge_payload())
                                    except Exception as e:
                                        _clog("PVPFORGE send err %s" % type(e).__name__)
                        except Exception:
                            pass
                        return r
                    w._pvp_forge = True
                    return w
                try:
                    setattr(v, "callServerMethod", mk(orig)); patched += 1
                except Exception: pass
        setattr(g, "_PFP_OK", True)
        if patched: _clog("PVPFORGE hook patched %d" % patched)
    except Exception:
        pass


def _pvp_start_tick():
    try:
        g = _g()
        if g is None: return
        p = getattr(g, "player1", None)
        if p is None: return
        path = os.path.join(_SUPDIR or "", "pvp_start.json")
        if not os.path.isfile(path): return
        try: os.replace(path, path + ".done")
        except Exception: pass
        try:
            p.callServerMethod("start_match", {"m_type": "sync_pvp"})
            _clog("PVPFORGE start_match sent")
        except Exception as e:
            _clog("PVPFORGE start err %s" % type(e).__name__)
    except Exception:
        pass


def _pvp_forge_instance_hook():
    try:
        g = _g()
        if g is None or getattr(g, "_PFPI_OK", False):
            return
        p = getattr(g, "player1", None)
        if p is None:
            return
        orig = getattr(p, "callServerMethod", None)
        if orig is None:
            return
        def w(name, *a, **kw):
            r = orig(name, *a, **kw)
            try:
                if name == "on_client_battle_begin":
                    d = a[0] if a else None
                    if isinstance(d, dict) and d.get("mode") == 1010 and _pvp_forge_enabled():
                        _clog("PVPFORGE(inst) begin seen -> send forged end")
                        try:
                            orig("on_client_battle_end", _pvp_forge_payload())
                        except Exception as e:
                            _clog("PVPFORGE(inst) send err %s" % type(e).__name__)
            except Exception:
                pass
            return r
        try:
            setattr(p, "callServerMethod", w)
            setattr(g, "_PFPI_OK", True)
            _clog("PVPFORGE instance hook installed")
        except Exception:
            pass
    except Exception:
        pass


def _pvppanel_methods(report):
    out = {}
    try:
        m = __import__("module.pvp.pvp_season_202406.PvpSeason202406MainPanel", fromlist=["*"])
        c = None
        for k in dir(m):
            v = getattr(m, k)
            if isinstance(v, type) and "PvpSeason202406MainPanel" in k:
                c = v; break
        if c is None: report["pvpmeth"] = "no class"; return
        out["cls"] = [x for x in dir(c) if not x.startswith("_")][:80]
        out["has_close"] = [x for x in ("close", "closePanel", "onCloseBtnClick", "onCloseClickCallBack", "doUICloseAction", "onReturnBtnClick") if hasattr(c, x)]
        out["prize_attrs"] = {x: (x in vars(c)) for x in ("prizeBtn01","prizeBtn02","prizeBtn03")}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["pvpmeth"] = out


def _ui_keys(report):
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        report["uikeys"] = list(insts.keys())[:40]
    except Exception as e:
        report["uikeys"] = str(type(e).__name__)


def _stuck_diag(report):
    out = {}
    try:
        g = _g()
        sc = getattr(g, "currGameScene", None)
        out["scene"] = type(sc).__name__ if sc is not None else None
        out["battleMode"] = str(getattr(g, "battleMode", None))
        u = getattr(g, "uiMgr", None)
        out["ui_keys"] = list((getattr(u, "_uiInstMap", None) or {}).keys())[:30]
        attrs = [k for k in dir(u) if "load" in k.lower() or "layer" in k.lower() or "block" in k.lower()][:30]
        out["u_attrs"] = attrs
        for k in attrs[:12]:
            try:
                v = getattr(u, k)
                if not callable(v):
                    out["u_" + k] = str(v)[:160]
            except Exception:
                pass
        for k in ("_uiOpeningQueue", "_opening", "_loading", "_uiLoading", "_loadingLayer", "_waitingList"):
            try:
                v = getattr(u, k, None)
                if v is not None:
                    out["u_" + k] = str(v)[:200]
            except Exception:
                pass
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["stuckdiag"] = out


def _pvp_panel_methods(report):
    out = {}
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        out["ui_keys"] = list(insts.keys())[:20]
        it = insts.get("PvpSeason202406MainPanel")
        if it is not None:
            out["methods"] = [k for k in dir(it) if not k.startswith("_") and ("match" in k.lower() or "click" in k.lower() or "btn" in k.lower())][:40]
        for nm in ("PvpMatchPanelNew", "PvpMatchPanel"):
            if nm in insts:
                out[nm] = [k for k in dir(insts[nm]) if "match" in k.lower() or "click" in k.lower()][:30]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["pvppmethods"] = out


def _pvp_match_btn_look(report):
    out = {}
    try:
        m = __import__("module.pvp.pvp_season_202406.PvpSeason202406MainPanel", fromlist=["*"])
        c = None
        for k in dir(m):
            v = getattr(m, k)
            if isinstance(v, type) and "PvpSeason202406MainPanel" in k:
                c = v; break
        for fn in ("on_click_match", "on_click_matchentertain"):
            f = getattr(c, fn, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[fn] = {"args": list(co.co_varnames[:co.co_argcount])[:6],
                           "names": [str(x) for x in co.co_names][:30],
                           "consts": [str(x)[:50] for x in co.co_consts][:12]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["pvpmatchbtn"] = out


def _flag_enabled(path):
    try:
        with open(path, encoding="utf-8") as fh:
            c = fh.read().strip().lower()
        return c in ("on", "1", "true", "yes", "enabled")
    except Exception:
        return False


def _pvp_auto_tick():
    try:
        g = _g()
        if g is None:
            return
        _ap = os.path.join(_SUPDIR or "", "pvp_auto.flag")
        if not _flag_enabled(_ap):
            return
        p = getattr(g, "player1", None)
        if p is None:
            return
        now = time.time()
        sc = getattr(g, "currGameScene", None)
        if sc is not None and getattr(sc, "battleRender", None) is not None:
            return
        last = float(getattr(g, "_PVPA_T", 0) or 0)
        if now - last < 3.0:
            return
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        it = insts.get("PvpSeason202406MainPanel")
        if it is None:
            return
        f = getattr(it, "on_click_match", None)
        if callable(f):
            try:
                f(None)
                setattr(g, "_PVPA_T", now)
                _clog("PVPAUTO clicked match")
            except Exception as e:
                setattr(g, "_PVPA_T", now)
                _clog("PVPAUTO click err %s" % type(e).__name__)
    except Exception:
        pass


def _pvp_any_methods(report):
    out = {}
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        for nm, it in insts.items():
            if "Pvp" in str(nm) or "pvp" in str(nm).lower():
                ms = [k for k in dir(it) if not k.startswith("_") and ("match" in k.lower() or "click" in k.lower() or "btn" in k.lower())]
                out[str(nm)] = ms[:40]
    except Exception as e:
        out["e"] = type(e).__name__
    report["pvpmethods"] = out


def _find_pvp_match_panels(report):
    hits = []
    try:
        for mn, m in list(sys.modules.items()):
            if m is None or not hasattr(m, "__name__"): continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in list(dd.items())[:3000]:
                if not isinstance(v, type): continue
                try: fs = vars(v)
                except Exception: continue
                ms = [x for x in fs if "match" in x.lower() and ("click" in x.lower() or "on_" in x.lower())]
                if ms:
                    hits.append([mn, k, ms[:8]])
    except Exception:
        pass
    report["pvp_match_panels"] = hits[:30]


def _pvp_panel_cls_look(report):
    out = {}
    for nm in ("PvpDuanWeiPanel", "PvpRankPanel"):
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not hasattr(m, "__name__"): continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in dd.items():
                if isinstance(v, type) and k == nm:
                    hits.append(mn)
                    out.setdefault(nm, [])[:0] = []
                    out[nm] = [x for x in dir(v) if not x.startswith("_") and ("click" in x.lower() or "match" in x.lower() or "fight" in x.lower() or "btn" in x.lower())][:40]
        if not hits: out[nm] = "no class"
    report["pvppcls"] = out


def _pvp_rank_panel_all(report):
    out = {}
    try:
        for mn, m in list(sys.modules.items()):
            if m is None or not hasattr(m, "__name__"): continue
            try: dd = vars(m)
            except Exception: continue
            for k, v in dd.items():
                if isinstance(v, type) and k == "PvpRankPanel":
                    out["mod"] = mn
                    _all = [x for x in dir(v) if not x.startswith("_")]
                    out["n"] = len(_all)
                    out["all"] = _all
                    break
    except Exception as e:
        out["e"] = type(e).__name__
    report["pvprankall"] = out


def _uimgr_find_pvp(report):
    out = {}
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        vs = vars(u)
        hits = {}
        for k, v in vs.items():
            try:
                if isinstance(v, dict):
                    ks = [str(x) for x in v.keys() if "Pvp" in str(x) or "pvp" in str(x).lower()]
                    if ks: hits[k] = ks[:10]
                elif isinstance(v, (list, tuple, set)):
                    ks = [str(x) for x in v if "Pvp" in str(x) or "pvp" in str(x).lower()]
                    if ks: hits[k] = ks[:10]
                else:
                    sv = str(v)
                    if "Pvp" in sv: hits[k] = sv[:120]
            except Exception:
                pass
        out["hits"] = hits
    except Exception as e:
        out["e"] = type(e).__name__
    report["uifind"] = out


def _pvp_forge_disable_now(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None:
            report["pvp_off"] = "no player"; return
        d = getattr(p, "__dict__", None)
        if isinstance(d, dict) and "callServerMethod" in d:
            del d["callServerMethod"]
            out["removed_instance_attr"] = True
        else:
            out["removed_instance_attr"] = False
        try:
            setattr(g, "_CR_W", False)
        except Exception:
            pass
        _callrec_on(report)
        out["reinstalled_logger"] = report.get("callrec")
        report["pvp_off"] = out
    except Exception as e:
        report["pvp_off"] = type(e).__name__ + ":" + str(e)[:80]


def _pvp_auto2_tick():
    try:
        g = _g()
        if g is None: return
        ap = os.path.join(_SUPDIR or "", "pvp_auto2.flag")
        if not _flag_enabled(ap): return
        p = getattr(g, "player1", None)
        if p is None: return
        sc = getattr(g, "currGameScene", None)
        if sc is not None and getattr(sc, "battleRender", None) is not None: return
        now = time.time()
        st = getattr(g, "_PVPA2_S", None) or "idle"
        t0 = float(getattr(g, "_PVPA2_T", 0) or 0)
        cs = getattr(p, "callServerMethod", None)
        if not callable(cs): return
        if st == "idle":
            if now - t0 < 1.0: return
            cs("start_match", {"m_type": "sync_pvp"})
            setattr(g, "_PVPA2_S", "wait"); setattr(g, "_PVPA2_T", now)
            _clog("PVPAUTO2 start_match")
        elif st == "wait":
            if now - t0 < 1.5: return
            cs("on_client_battle_begin", {"mode": 1010, "battle_id": 0})
            setattr(g, "_PVPA2_S", "begin"); setattr(g, "_PVPA2_T", now)
            _clog("PVPAUTO2 begin sent")
        elif st == "begin":
            if now - t0 < 0.4: return
            cs("on_client_battle_end", _pvp_forge_payload())
            setattr(g, "_PVPA2_S", "end"); setattr(g, "_PVPA2_T", now)
            _clog("PVPAUTO2 forged end sent")
        elif st == "end":
            if now - t0 < 2.5: return
            setattr(g, "_PVPA2_S", "idle"); setattr(g, "_PVPA2_T", now)
            _clog("PVPAUTO2 cycle done")
    except Exception:
        try: setattr(_g(), "_PVPA2_T", time.time())
        except Exception: pass


def _pvp_auto2_rpc_hook():
    try:
        g = _g()
        if g is None or getattr(g, "_PVPA2_RPC_OK", False):
            return
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            return
        orig = cls.call
        def _c(self_r, *a, **kw):
            r = orig(self_r, *a, **kw)
            try:
                _pvp_auto2_tick()
            except Exception:
                pass
            return r
        cls.call = _c
        setattr(g, "_PVPA2_RPC_OK", True)
        _clog("PVPAUTO2 rpc-driven loop installed")
    except Exception:
        pass


def _roster_dump(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        data = None
        try:
            hm = sys.modules.get("com.data.cdata.hero")
            data = getattr(hm, "data", None) if hm is not None else None
        except Exception:
            data = None
        rows = []
        for u, h in hs.items():
            try:
                hid = int(getattr(h, "heroId", 0))
            except Exception:
                continue
            nm = ""
            try:
                if data is not None:
                    row = data.get(hid) or data.get(str(hid))
                    if row is not None:
                        nm = str(row.get("name") or row.get("heroName") or "")[:16]
            except Exception:
                nm = "?"
            try:
                rows.append([u, hid, nm, int(getattr(h, "_level", 0) or 0), int(getattr(h, "_star", 0) or 0), int(getattr(h, "_awake", 0) or 0)])
            except Exception:
                rows.append([u, hid, nm, 0, 0, 0])
        rows.sort(key=lambda r: (-r[4], -r[3], r[1]))
        out["n"] = len(rows)
        out["heroes"] = rows
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["roster"] = out


def _fengmo_look(report):
    out = {}
    try:
        out["mods"] = [k for k in sys.modules.keys() if any(w in k.lower() for w in ("fengmo","ghostboat","longche","long_che","guihuo","guihou"))][:40]
        out["cdata"] = [k.split(".")[-1] for k in sys.modules.keys() if "cdata" in k and any(w in k.lower() for w in ("ghost","boss","fengmo","gui"))][:40]
    except Exception as e:
        out["e"] = type(e).__name__
    report["fengmo"] = out


def _longche_text_look(report):
    out = {}
    try:
        m = sys.modules.get("com.data.cdata.auto_longche_language")
        bd = None
        if m is not None:
            bd = getattr(m, "bin_data", None) or getattr(m, "data", None)
        out["t"] = type(bd).__name__
        hits = []
        try:
            it = bd.items() if hasattr(bd, "items") else bd
            for k, v in list(it)[:2000]:
                sv = str(v)
                if "胧车" in sv:
                    hits.append([str(k), sv[:300]])
        except Exception as e:
            out["iter_err"] = type(e).__name__
        out["hits"] = hits[:12]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["lctext"] = out


def _hero_skills_look(report):
    out = {}
    try:
        hm = sys.modules.get("com.data.cdata.hero")
        data = None
        if hm is not None:
            data = getattr(hm, "bin_data", None) or getattr(hm, "data", None)
        for hid in (579, 591, 601):
            try:
                row = data.get(hid) or data.get(str(hid)) if data is not None else None
                out[str(hid)] = str(row)[:800] if row is not None else None
            except Exception as e:
                out[str(hid)] = type(e).__name__
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["heroskills"] = out


def _hero_skill_desc_look(report):
    out = {}
    try:
        mods = [k for k in sys.modules.keys() if "cdata" in k and "skill" in k.lower()]
        out["mods"] = mods[:20]
        for mn in mods[:2]:
            m = sys.modules.get(mn)
            bd = getattr(m, "bin_data", None) or getattr(m, "data", None)
            try:
                hits = {}
                for sid in (5791, 5792, 5793, 5911, 5912, 5913, 6011, 6012, 6013):
                    r = bd.get(sid) or bd.get(str(sid))
                    if r is not None: hits[str(sid)] = str(r)[:400]
                out[mn] = hits
            except Exception as e:
                out[mn] = type(e).__name__
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["hskdesc"] = out


def _skill_name_look(report):
    out = {}
    try:
        m = sys.modules.get("com.data.cdata.skill")
        bd = getattr(m, "bin_data", None) or getattr(m, "data", None) if m is not None else None
        out["type"] = type(bd).__name__
        if bd is not None:
            for sid in (5791, 5792, 5793, 5911, 5912, 5913, 6011, 6012, 6013):
                try:
                    r = bd.get(sid) or bd.get(str(sid))
                except Exception:
                    r = None
                if r is not None:
                    out[str(sid)] = str(r)[:300]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["sklname"] = out


def _suit_names(report):
    out = {}
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        bd = getattr(m, "bin_data", None) or getattr(m, "data", None)
        pairs = []
        try:
            it = bd.items() if hasattr(bd, "items") else bd
            for k, v in list(it):
                try: pairs.append([str(k), str(v.get("suit_n") or v.get("name") or "")])
                except Exception: continue
        except Exception as e:
            out["err"] = type(e).__name__
        out["pairs"] = pairs[:120]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["suitnames"] = out


def _team_base_attr(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        for hid in (613, 591, 601, 372, 379):
            rec = None
            for u, h in hs.items():
                try:
                    if int(getattr(h, "heroId", 0)) == hid:
                        rec = h; break
                except Exception:
                    continue
            if rec is None:
                out[str(hid)] = "no hero"; continue
            try:
                helper = rec.getAwakeBattleAttr()
                d = {}
                for k in dir(helper):
                    if k.startswith("__"): continue
                    try:
                        v = getattr(helper, k)
                    except Exception:
                        continue
                    if isinstance(v, (int, float)):
                        d[k] = v
                out[str(hid)] = {k: d[k] for k in list(d)[:60]}
            except Exception as e:
                out[str(hid)] = type(e).__name__ + ":" + str(e)[:60]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["teambase"] = out


def _keboss_equip_tick():
    try:
        g = _g()
        if g is None: return
        if getattr(g, "_KB_EQ_DONE", False): return
        path = os.path.join(_SUPDIR or "", "keboss_equips.json")
        if not os.path.isfile(path): return
        try: d = json.load(open(path, encoding="utf-8"))
        except Exception: return
        p = getattr(g, "player1", None)
        inv = getattr(p, "inventory", None) or {}
        heroes = getattr(p, "heroes", None) or {}
        ok = 0; tot = 0
        for hu, uids in (d.get("heroes") or {}).items():
            h = heroes.get(hu)
            if h is None: continue
            uu = [u for u in uids if u in inv]
            if len(uu) < 6: continue
            tot += 1
            try:
                cur = getattr(h, "_equips", None)
                if isinstance(cur, list):
                    cur[:] = uu
                else:
                    h._equips = list(uu)
                _equip_state_save(hu, uu)
                for u in uu:
                    try: inv[u]._inHero = True
                    except Exception: pass
                ok += 1
            except Exception: pass
        if ok == tot and tot >= 5:
            setattr(g, "_KB_EQ_DONE", True)
            _clog("KB equips applied %d heroes" % ok)
    except Exception:
        pass


def _kb_speed_check(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None: report["kbcheck"]="no player"; return
        hs = getattr(p, "heroes", None) or {}
        inv = getattr(p, "inventory", None) or {}
        for hu, nm in (("26472c9e077f2b055ec05cf5","刻世命"),("e875083e6169dd8b27e5023a","雪御前"),("b1b32be5e8cfdb25aeab10f0","思金神"),("dc5f71220fb6cb37473e8f26","因幡辉夜姬"),("60d33c71c6969eba53008903","不见岳")):
            h = hs.get(hu)
            if h is None: out[nm]="no hero"; continue
            try:
                base_sp = getattr(h.getAwakeBattleAttr(), "_baseSpeed", None)
            except Exception:
                base_sp = None
            uids = list(getattr(h, "_equips", []) or [])
            items = []
            for u in uids:
                it = inv.get(u)
                items.append((str(u)[:10], str(it)[:150]))
            out[nm] = {"baseSpeed": base_sp, "uids": [str(x)[:10] for x in uids], "items": items}
        report["kbcheck"] = out
    except Exception as e:
        report["kbcheck"] = type(e).__name__ + ":" + str(e)[:80]


def _kb_equip_dump(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        inv = getattr(p, "inventory", None) or {}
        hs = getattr(p, "heroes", None) or {}
        h = hs.get("26472c9e077f2b055ec05cf5")
        uids = list(getattr(h, "_equips", []) or [])
        rows = []
        for u in uids:
            it = inv.get(u)
            if it is None: rows.append([u, None]); continue
            d = {}
            for k, v in list(vars(it).items())[:40]:
                if isinstance(v, (int, float, str, bool)) or v is None:
                    d[k] = v
                elif isinstance(v, (list, tuple, dict)):
                    d[k] = str(v)[:200]
            rows.append([str(u)[:10], d])
        out["ked"] = rows
    except Exception as e:
        out["ked"] = type(e).__name__ + ":" + str(e)[:80]
    report["kbequip"] = out


def _kb_equip_dump2(report):
    out = []
    try:
        g = _g(); p = getattr(g, "player1", None)
        inv = getattr(p, "inventory", None) or {}
        hs = getattr(p, "heroes", None) or {}
        h = hs.get("26472c9e077f2b055ec05cf5")
        uids = list(getattr(h, "_equips", []) or [])
        for u in uids[:2]:
            it = inv.get(u)
            if it is None: out.append([u, None]); continue
            d = {}
            for k in dir(it):
                if k.startswith("__"): continue
                try: v = getattr(it, k)
                except Exception: continue
                if callable(v): continue
                d[k] = str(v)[:160]
            out.append([str(u)[:10], d])
    except Exception as e:
        out.append(str(type(e).__name__) + ":" + str(e)[:80])
    report["kbequip2"] = out


def _kb_speed_calc(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        inv = getattr(p, "inventory", None) or {}
        for hu, nm in (("26472c9e077f2b055ec05cf5","刻世命"),("e875083e6169dd8b27e5023a","雪御前"),("b1b32be5e8cfdb25aeab10f0","思金神"),("dc5f71220fb6cb37473e8f26","因幡辉夜姬"),("60d33c71c6969eba53008903","不见岳")):
            h = hs.get(hu)
            if h is None: continue
            try: b = getattr(h.getAwakeBattleAttr(), "_baseSpeed", 0)
            except Exception: b = 0
            tot = 0; names = []
            for u in (getattr(h, "_equips", []) or []):
                it = inv.get(u)
                if it is None: continue
                ad = getattr(it, "_attrDict", None) or {}
                tot += float(ad.get("speedAdditionVal", 0) or 0)
                names.append(str(getattr(it, "_name", ""))[:6])
            out[nm] = {"base": b, "spdAdd": tot, "total": b + tot, "names": names}
        report["kbspeed"] = out
    except Exception as e:
        report["kbspeed"] = type(e).__name__ + ":" + str(e)[:80]



def _kb_byhid_pref(p):
    m = _byhid(p.heroes)
    try:
        w = _load_json("keboss_equips.json") or {}
        hs = getattr(p, "heroes", None) or {}
        for hu in (w.get("heroes") or {}):
            h = hs.get(hu)
            if h is not None:
                try: hid = int(getattr(h, "heroId", 0) or 0)
                except Exception: hid = 0
                if hid: m[hid] = hu
    except Exception:
        pass
    return m


def _kb_fix_team_uids(report):
    try:
        plan = _load_json("keboss_team_plan.json") or {}
        team = plan["teams"][0]
        p = _g().player1
        byhid = _kb_byhid_pref(p)
        uids = [byhid[int(h)] for h in team["heroIds"]]
        yysu = byhid[int(team["yys"])]
        info = getattr(p, "prefab_info", None) or {}
        tms = info.get("prefab_teams") or {}
        tid = None
        for k, v in tms.items():
            if v.get("name") == team["name"]:
                tid = k; break
        if tid is None:
            report["kbfix"] = "no team"; return
        td = {"name": team["name"], "hero_list": uids, "yys_id": yysu, "yys_ai_skill": 0,
              "hero_num": len(uids), "hero_ai_skills": [0] * len(uids), "shss": "",
              "hunling_id": team.get("hunling", "")}
        p.prefab_logic_update_prefab_team(tid, td)
        report["kbfix"] = {"tid": tid, "hero_list": uids}
    except Exception as e:
        report["kbfix"] = type(e).__name__ + ":" + str(e)[:80]


def _kb_preset_apply(report):
    try:
        plan = _load_json("keboss_team_plan.json")
        if not plan or not plan.get("teams"):
            report["kbpreset"] = "no plan"
            return
        team = plan["teams"][0]
        p = _g().player1
        byhid = _kb_byhid_pref(p)
        hids = team["heroIds"]
        uids = [byhid[int(hid)] for hid in hids]
        yysu = byhid[int(team["yys"])]
        name = team["name"]
        gname = team["group"]

        info = p.prefab_info
        glist = info["prefab_team_group_list"]
        groups = info["prefab_team_groups"]
        tms = info["prefab_teams"]
        gid = next((k for k, v in groups.items() if v.get("name") == gname), None)
        if gid is None:
            gid = "%024x" % random.getrandbits(96)
            groups[gid] = {"name": gname, "team_list": []}
            glist.append(gid)

        tid = next((k for k, v in tms.items()
                    if v.get("name") == name and v.get("hero_list") == uids), None)
        existing = tid is not None
        fields = {"hero_list": uids, "yys_id": yysu, "yys_ai_skill": 0,
                  "name": name, "shss": "", "hunling_id": team.get("hunling", ""),
                  "hero_num": len(uids), "hero_ai_skills": [0] * len(uids)}
        if existing:
            tms[tid].update(fields)
        else:
            tid = "%024x" % random.getrandbits(96)
            fields["last_use_time"] = 0
            tms[tid] = fields
            groups[gid]["team_list"].append(tid)

        schemes = []
        out = {"group": gid, "team": tid, "schemes": schemes, "existing": existing}
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        mp = sys.modules.get("module.equip.EquipPrefabPanel")
        if dl is None or mp is None:
            out["note"] = "no dl/mp"
            report["kbpreset"] = out
            return
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        names = plan["names"]
        equips = team["equips"]
        for ii, uid in enumerate(uids):
            label = (name + "-" + names[str(hids[ii])])[:20]
            row = list(equips[ii])[:6]
            if label in nm:
                i = nm.index(label)
                d[i] = row
            else:
                i = len(d)
                d.append(row)
                nm.append(label)
            while len(y) < len(d):
                y.append([])
            y[i] = [[uid, tid]]
            schemes.append(i)
            try:
                dl.saveDrawer(0, i, row, label)
            except Exception:
                try:
                    dl.reqSaveDrawer(i, row, label, 0)
                except Exception:
                    pass
        if len(y) > len(d):
            del y[len(d):]
        mp.saveYushe()
        report["kbpreset"] = out
    except Exception as e:
        report["kbpreset"] = type(e).__name__ + ":" + str(e)[:80]


def _kb_preset_verify(report):
    out = {}
    try:
        g=_g(); p=getattr(g,'player1',None)
        info=getattr(p,'prefab_info',None) or {}
        tms=info.get('prefab_teams') or {}
        found=[]
        for tid,tv in tms.items():
            if tv.get('name')=='刻世命爬塔·9s':
                found.append({'tid':tid,'hero_list':tv.get('hero_list'),'yys':tv.get('yys_id'),'num':tv.get('hero_num'),'ai':tv.get('hero_ai_skills'),'hl':tv.get('hunling_id')})
        out['team']=found
        dl=sys.modules.get('module.ghosts.EquipDrawerLogic')
        if dl is not None:
            d=dl.get_drawer_field('equipDrawer'); nm=dl.get_drawer_field('equipDrawerName'); y=dl.get_drawer_field('equipDrawerYushe')
            out['names']=[str(x) for x in nm if '刻世命爬塔' in str(x)]
            out['idx']=list(range(len(nm)))
            out['yushe_sample']=[str(y[i])[:200] for i in range(len(y)) if i<len(nm) and '刻世命爬塔' in str(nm[i])]
            out['total']=len(nm)
    except Exception as e:
        out['e']=type(e).__name__+':'+str(e)[:80]
    report['kbverify']=out


def _kb_find_team_save(report):
    hits=[]
    try:
        for mn,m in list(sys.modules.items()):
            if m is None or not hasattr(m,'__name__'): continue
            try: dd=vars(m)
            except Exception: continue
            for k,v in list(dd.items())[:3000]:
                if not isinstance(v,type): continue
                for fn in dir(v):
                    if 'prefab' in fn.lower() and 'team' in fn.lower():
                        hits.append([mn,k,fn])
    except Exception as e:
        hits.append(['e',type(e).__name__])
    report['kbfind']=hits[:60]


def _kb_hero_member_prefab(report):
    out={}
    try:
        hm=sys.modules.get('avatarmembers.HeroMember')
        c=getattr(hm,'HeroMember',None)
        if c is None: report['kbhm']='no HeroMember'; return
        out['fns']=[x for x in dir(c) if 'prefab' in x.lower()][:40]
        for fn in ('prefab_logic_add_prefab_team','prefab_logic_add_prefab_team_cb'):
            f=getattr(c,fn,None)
            co=getattr(f,'__code__',None)
            if co is not None:
                out[fn]={'args':list(co.co_varnames[:co.co_argcount]),
                         'names':[str(x) for x in co.co_names][:40],
                         'consts':[str(x)[:60] for x in co.co_consts][:10]}
    except Exception as e:
        out['e']=type(e).__name__+':'+str(e)[:60]
    report['kbhm']=out


def _kb_prefab_sigs(report):
    out={}
    try:
        hm=sys.modules.get('avatarmembers.HeroMember')
        c=getattr(hm,'HeroMember',None)
        for fn in ('prefab_logic_add_prefab_team_group','prefab_logic_update_prefab_team','prefab_logic_update_prefab_team_use_time','prefab_logic_get_info'):
            f=getattr(c,fn,None); co=getattr(f,'__code__',None)
            if co is not None:
                out[fn]={'args':list(co.co_varnames[:co.co_argcount]),
                         'doc':(f.__doc__ or '').strip()[:80],
                         'consts':[str(x)[:80] for x in co.co_consts][:6]}
    except Exception as e:
        out['e']=type(e).__name__
    report['kbsigs']=out


def _kb_preset_push(report):
    try:
        with open(os.path.join(_SUPDIR, "keboss_team_plan.json"), encoding="utf-8") as fh:
            plan = json.load(fh)
        team = plan["teams"][0]
        p = _g().player1
        byhid = _kb_byhid_pref(p)
        uids = [byhid[int(hid)] for hid in team["heroIds"]]
        yysu = byhid[int(team["yys"])]
        name, gname = team["name"], team["group"]

        info = p.prefab_info
        groups = info["prefab_team_groups"]
        gid = next((k for k, v in groups.items() if v.get("name") == gname), None)
        if gid is None:
            p.prefab_logic_add_prefab_team_group(gname)
            report["kbpush"] = {"step": "add_group"}
            return

        teams = info["prefab_teams"]
        tid = next((k for k, v in teams.items()
                    if v.get("name") == name and v.get("hero_list") == uids), None)
        if tid is None:
            # add_prefab_team 只传名称；回包中的同名空队需要补齐阵容。
            tid = next((k for k in groups[gid].get("team_list", [])
                        if k in teams and teams[k].get("name") == name
                        and not teams[k].get("hero_list")), None)
        if tid is None:
            p.prefab_logic_add_prefab_team(gid, name)
            report["kbpush"] = {"step": "add_team", "gid": gid}
            return

        current = teams[tid]
        if current.get("hero_list") != uids or current.get("yys_id") != yysu:
            team_data = {"name": name, "hero_list": uids, "yys_id": yysu,
                         "yys_ai_skill": 0, "hero_num": len(uids),
                         "hero_ai_skills": [0] * len(uids), "shss": "",
                         "hunling_id": team.get("hunling", "")}
            p.prefab_logic_update_prefab_team(tid, team_data)
            report["kbpush"] = {"step": "update_team", "tid": tid}
            return

        report["kbpush"] = {"step": "done", "gid": gid, "tid": tid, "hero_list": uids}
    except Exception as e:
        report["kbpush"] = type(e).__name__ + ":" + str(e)[:80]


def _kb_prefab_refresh(report):
    try:
        g=_g(); p=g.player1
        try: p.prefab_logic_get_info()
        except Exception as e: report['kbpref_err']=type(e).__name__
        info=getattr(p,'prefab_info',None) or {}
        gs=info.get('prefab_team_groups') or {}
        ts=info.get('prefab_teams') or {}
        report['kbpref']={'groups':[ (k, (v or {}).get('name')) for k,v in list(gs.items())[:8]],
                          'teams':[ (k, (v or {}).get('name')) for k,v in list(ts.items())[:12]],
                          'n_teams':len(ts)}
    except Exception as e:
        report['kbpref']=type(e).__name__+':'+str(e)[:60]


def _kb_panel_calc(report):
    out={}
    try:
        g=_g(); p=getattr(g,'player1',None)
        inv=getattr(p,'inventory',None) or {}
        for hu,nm in (("26472c9e077f2b055ec05cf5","刻世命"),("e875083e6169dd8b27e5023a","雪御前"),("b1b32be5e8cfdb25aeab10f0","思金神"),("dc5f71220fb6cb37473e8f26","因幡辉夜姬"),("60d33c71c6969eba53008903","不见岳")):
            h=(getattr(p,'heroes',None) or {}).get(hu)
            if h is None: continue
            a=h.getAwakeBattleAttr()
            atk=a._baseAttack; hp=a._baseMaxHp; cr=a._baseCritRate; cd=1+a._baseCritPower; sp=a._baseSpeed
            add={}
            for u in (getattr(h,'_equips',[]) or []):
                it=inv.get(u)
                if it is None: continue
                for k,v in (getattr(it,'_attrDict',None) or {}).items():
                    add[k]=add.get(k,0)+float(v or 0)
            atk=atk*(1+add.get('attackAdditionRate',0))+add.get('attackAdditionVal',0)
            hp=hp*(1+add.get('maxHpAdditionRate',0))+add.get('maxHpAdditionVal',0)
            cr=cr+add.get('critRateAdditionVal',0)
            cd=cd+add.get('critPowerAdditionVal',0)
            sp=sp+add.get('speedAdditionVal',0)
            out[nm]={'atk':round(atk),'hp':round(hp),'crit':round(cr,2),'cd':round(cd,2),'spd':round(sp), 'therapy':round(hp*cd)}
        report['kbpanel']=out
    except Exception as e:
        report['kbpanel']=type(e).__name__+':'+str(e)[:60]


def _kb_ksm_skills(report):
    out={}
    try:
        hm=sys.modules.get('com.data.cdata.hero')
        bd=getattr(hm,'bin_data',None) or getattr(hm,'data',None)
        row=bd.get(613) or bd.get('613')
        out['hero613']=str(row)[:600]
        sk=None
        try: sk=row.get('skill')
        except Exception: pass
        out['skillids']=str(sk)
        ids=[]
        for x in (sk or []):
            try:
                xi=int(x)
                if xi>0: ids.append(xi)
            except Exception: pass
        out['ids']=ids
        for mn in ('com.data.cdata.skill','com.data.cdata.skill_info','com.data.cdata.dict_skill'):
            m=sys.modules.get(mn)
            if m is None: continue
            b=getattr(m,'bin_data',None) or getattr(m,'data',None)
            if b is None: continue
            hits={}
            for i in ids:
                try:
                    r=b.get(i) or b.get(str(i))
                    if r is not None: hits[str(i)]=str(r)[:400]
                except Exception: pass
            out[mn]=hits
    except Exception as e:
        out['e']=type(e).__name__+':'+str(e)[:60]
    report['kbksm']=out


def _kb_find_skill_text(report):
    hits={}
    try:
        for mn,m in list(sys.modules.items()):
            if 'cdata' not in mn or m is None: continue
            b=None
            try: b=getattr(m,'bin_data',None) or getattr(m,'data',None)
            except Exception: continue
            if b is None or not hasattr(b,'get'): continue
            try:
                r=b.get(6131) or b.get('6131')
                if r is not None:
                    hits[mn]=str(r)[:500]
            except Exception:
                continue
            if len(hits)>=4: break
    except Exception as e:
        hits['e']=type(e).__name__
    report['kbskillfind']=hits


def _mz_rpc_hook():
    try:
        g = _g()
        if g is None or getattr(g, "_MZ_RPC_OK", False):
            return
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            return
        orig = cls.call
        def _c(self_r, *a, **kw):
            r = orig(self_r, *a, **kw)
            try:
                mz_tick()
            except Exception:
                pass
            return r
        cls.call = _c
        setattr(g, "_MZ_RPC_OK", True)
        _clog("MZ rpc-driven tick installed")
    except Exception:
        pass


def _tower_look(report):
    out = {}
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        it = insts.get("SSRKSMTowerPanel")
        if it is not None:
            out["methods"] = [k for k in dir(it) if not k.startswith("_")][:80]
            out["vars"] = {}
            for k in dir(it):
                if k.startswith("_"): continue
                try: v = getattr(it, k)
                except Exception: continue
                if not callable(v):
                    out["vars"][k] = str(v)[:120]
        out["mods"] = [k for k in sys.modules.keys() if "tower" in k.lower() or "ssr_ksm" in k][:30]
        p = getattr(g, "player1", None)
        out["p"] = [k for k in dir(p) if ("ksm" in k.lower() or "tower" in k.lower())][:60]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["towerlook"] = out


def _tower_enter_look(report):
    out = {}
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        it = insts.get("SSRKSMTowerPanel")
        if it is not None:
            f = getattr(it, "enter_battle", None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out["enter_args"] = list(co.co_varnames[:co.co_argcount])
                out["enter_names"] = [str(x) for x in co.co_names][:60]
                out["enter_consts"] = [str(x)[:80] for x in co.co_consts][:20]
        m = sys.modules.get("module.ssr_ksm.tower")
        if m is not None:
            out["tower_fns"] = [k for k in vars(m).keys() if callable(getattr(m, k, None))][:60]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["towerenter"] = out


def _tower_req_look(report):
    out = {}
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        it = insts.get("SSRKSMTowerPanel")
        cand = []
        if it is not None:
            for k in dir(it):
                if "request_enter_battle" in k or "tower_auto" in k:
                    f = getattr(it, k, None)
                    co = getattr(f, "__code__", None)
                    if co is not None:
                        out[k] = {"names": [str(x) for x in co.co_names][:60],
                                  "consts": [str(x)[:80] for x in co.co_consts][:20]}
        m = sys.modules.get("module.ssr_ksm.SSRKSMLogic")
        if m is not None:
            for k in vars(m):
                if "enter_battle" in k or "tower" in k.lower():
                    f = getattr(m, k)
                    co = getattr(f, "__code__", None)
                    if co is not None:
                        out["mod." + k] = {"names": [str(x) for x in co.co_names][:40]}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["towerreq"] = out


def _tower_event_look(report):
    out = []
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:2500]:
                co = getattr(v, "__code__", None)
                if co is None: continue
                try:
                    if "TOWER_REQ_ENTER_BATTLE" in str(co.co_names) or "TOWER_REQ_ENTER_BATTLE" in str(co.co_consts):
                        out.append([mn, k, [str(x) for x in co.co_names][:30]])
                except Exception: continue
        p = getattr(_g(), "player1", None)
        out2 = [k for k in dir(p) if "tower" in k.lower()][:80]
    except Exception as e:
        out.append(["e", type(e).__name__])
    report["towerev"] = {"hits": out[:20]}


def _tower_rpc_find(report):
    hits = []
    def _cn(f):
        try:
            co = getattr(f, "__code__", None)
            if co is None: return None
            v = getattr(co, "co_names", None)
            return v if v is not None else None
        except Exception:
            return None
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:2000]:
                try:
                    cn = _cn(v)
                    if cn is not None and "TOWER_REQ_ENTER_BATTLE" in cn:
                        hits.append(["fn", mn, k]); continue
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:400]:
                            cn2 = _cn(vv)
                            if cn2 is not None and "TOWER_REQ_ENTER_BATTLE" in cn2:
                                hits.append(["cls", mn, k, kk])
                except Exception:
                    continue
        p = getattr(_g(), "player1", None)
        hits.append(["p_tower", [x for x in dir(p) if "tower" in x.lower()][:40]])
    except Exception as e:
        hits.append(["e", type(e).__name__, str(e)[:60]])
    report["towerrpc"] = hits[:20]


def _tower_ev_sig(report):
    out = {}
    try:
        m = sys.modules.get("com.activity.ActivityEventSystem")
        c = getattr(m, "ActivityEventSystem", None)
        f = getattr(c, "req_tower_enter_battle", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out["names"] = [str(x) for x in co.co_names][:80]
            out["consts"] = [str(x)[:80] for x in co.co_consts][:20]
            out["args"] = list(co.co_varnames[:co.co_argcount])
        g = _g(); p = getattr(g, "player1", None)
        out["p_tower"] = [x for x in dir(p) if "tower" in x.lower() or "ksm" in x.lower()][:60]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["towerev2"] = out


def _tower_rpc_name_hunt(report):
    hits = []
    def _cn(f):
        try:
            co = getattr(f, "__code__", None)
            if co is None: return None
            return co
        except Exception:
            return None
    try:
        for mn, m in list(sys.modules.items()):
            if m is None: continue
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in list(dd.items())[:2000]:
                for objname, f in ((k, v),):
                    try:
                        co = _cn(f)
                        if co is not None:
                            ct = [str(x) for x in (co.co_consts or ())]
                            if any(("tower" in x.lower() and ("battle" in x.lower() or "fight" in x.lower() or "enter" in x.lower())) for x in ct):
                                hits.append([mn, k, [x for x in ct if "tower" in x.lower()][:5]])
                        if isinstance(v, type):
                            for kk, vv in list(vars(v).items())[:400]:
                                c2 = _cn(vv)
                                if c2 is not None:
                                    ct2 = [str(x) for x in (c2.co_consts or ())]
                                    if any(("tower" in x.lower() and ("battle" in x.lower() or "fight" in x.lower() or "enter" in x.lower())) for x in ct2):
                                        hits.append([mn + "." + k, kk, [x for x in ct2 if "tower" in x.lower()][:5]])
                    except Exception:
                        continue
    except Exception as e:
        hits.append(["e", type(e).__name__, str(e)[:60]])
    report["towerhunt"] = hits[:40]


def _fl_template(g):
    for e in reversed(getattr(g, "_MOD_BC_LOG", []) or []):
        try:
            pp = e.get("params") or {}
            if e.get("name") == "on_client_battle_end" and pp.get("mode") == 9702:
                return pp
        except Exception:
            pass
    return {"mode": 9702, "battle_id": 0, "is_win": True,
            "begin_time": time.time() - 20, "total_time": 20,
            "detail": {"battleMode": 9702, "battleParam": None, "battle_id": "",
                       "round": 1, "total_damage": 2000000,
                       "total_battle_time": 10, "real_battle_time": 5}}


def _floor_start(report):
    g = _g()
    if g is None:
        report["flstart"] = "no g"; return
    try:
        _cfg = _load_json("fl_cfg.json") or {}
        _max = int(_cfg.get("max", 0) or 0)
    except Exception:
        _max = 0
    for k, v in (("_FL_ON", True), ("_FL_ST", "ready"), ("_FL_COUNT", 0), ("_FL_REPLY", False),
                 ("_FL_SWALLOW", False), ("_FL_T0", time.time()), ("_FL_DEADLINE", time.time() + 600),
                 ("_FL_MAX", _max)):
        try: setattr(g, k, v)
        except Exception: pass
    report["flstart"] = {"on": True, "max": _max}


def _floor_stop(report):
    g = _g()
    if g is None:
        report["flstop"] = "no g"; return
    try:
        setattr(g, "_FL_ON", False)
        setattr(g, "_FL_SWALLOW", False)
    except Exception: pass
    report["flstop"] = "off"


def _floor_info(report):
    g = _g()
    out = {k: str(getattr(g, k, None))[:80] for k in
           ("_FL_ON", "_FL_ST", "_FL_COUNT", "_FL_REPLY", "_FL_SWALLOW", "_FL_RPC_OK2")}
    try:
        sc = getattr(g, "currGameScene", None)
        out["battleRender"] = str(getattr(sc, "battleRender", None))[:60]
        out["deadline_in"] = round(float(getattr(g, "_FL_DEADLINE", 0) or 0) - time.time(), 1)
    except Exception:
        pass
    report["flinfo"] = out


def _floor_tick():
    try:
        g = _g()
        if g is None or not getattr(g, "_FL_ON", False):
            return
        p = getattr(g, "player1", None)
        if p is None:
            return
        now = time.time()
        dl = float(getattr(g, "_FL_DEADLINE", 0) or 0)
        if dl and now > dl:
            setattr(g, "_FL_ON", False)
            return
        maxc = int(getattr(g, "_FL_MAX", 0) or 0)
        if maxc and int(getattr(g, "_FL_COUNT", 0) or 0) >= maxc:
            setattr(g, "_FL_ON", False)
            setattr(g, "_FL_SWALLOW", False)
            return
        st = getattr(g, "_FL_ST", None) or "ready"
        sc = getattr(g, "currGameScene", None)
        r = getattr(sc, "battleRender", None) if sc is not None else None
        if st == "ready":
            if r is not None:
                return
            try:
                setattr(g, "_FL_SWALLOW", True)
                setattr(g, "_FL_REPLY", False)
            except Exception: pass
            p.callServerMethod("floor_battle.start_floor_battle",
                               {"act_id": 12092, "config_id": 759, "currency_id": 900003, "is_speed_up": False},
                               iscache=False)
            setattr(g, "_FL_ST", "started"); setattr(g, "_FL_T", now)
        elif st == "started":
            if getattr(g, "_FL_REPLY", False) or now - float(getattr(g, "_FL_T", 0) or 0) > 1.5:
                p.callServerMethod("on_client_battle_end", _fl_template(g), iscache=False)
                p.callServerMethod("query_show_reward", {"cmd": 998}, iscache=False)
                setattr(g, "_FL_ST", "sent"); setattr(g, "_FL_T2", now)
    except Exception:
        pass


def _floor_rpc_hook():
    try:
        g = _g()
        if g is None or getattr(g, "_FL_RPC_OK2", False):
            return
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            return
        orig = cls.call
        def _c(self_r, *a, **kw):
            nm = ""
            try:
                fn = getattr(self_r, "func", None) or (getattr(self_r, "__dict__", {}) or {}).get("func")
                nm = getattr(fn, "__qualname__", None) or str(fn)[:80]
            except Exception:
                nm = ""
            try:
                if getattr(g, "_FL_ON", False) and ("battle" in nm):
                    _clog("FLDBG %s st=%s sw=%s" % (str(nm)[-40:], getattr(g, "_FL_ST", None), getattr(g, "_FL_SWALLOW", None)))
            except Exception:
                pass
            try:
                if (getattr(g, "_FL_ON", False) and getattr(g, "_FL_SWALLOW", False)
                        and getattr(g, "_FL_ST", None) == "started"):
                    for x in a:
                        if isinstance(x, dict) and ("battleparams" in x or "battleUid" in x
                                                    or ("teaminfo" in x and x.get("re") == 0)):
                            setattr(g, "_FL_REPLY", True)
                            try: _floor_tick()
                            except Exception: pass
                            return None
            except Exception:
                pass
            r = orig(self_r, *a, **kw)
            try:
                if ("floor_battle_normal_battle_result_cb" in nm and getattr(g, "_FL_ON", False)
                        and getattr(g, "_FL_ST", None) == "sent"):
                    setattr(g, "_FL_COUNT", int(getattr(g, "_FL_COUNT", 0) or 0) + 1)
                    setattr(g, "_FL_ST", "ready")
                    try: _floor_tick()
                    except Exception: pass
                    return r
            except Exception:
                pass
            try:
                _floor_tick()
            except Exception:
                pass
            return r
        cls.call = _c
        setattr(g, "_FL_RPC_OK2", True)
        _clog("FL rpc-driven tick installed")
    except Exception:
        pass


def _all6_base(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        seen = set()
        for u, h in hs.items():
            try:
                hid = int(getattr(h, "heroId", 0))
            except Exception:
                continue
            if hid in (411, 412, 413) or hid in seen:
                continue
            if int(getattr(h, "_star", 0) or 0) < 6:
                continue
            seen.add(hid)
            a = h.getAwakeBattleAttr()
            out[str(hid)] = {k: getattr(a, k, None) for k in
                             ("_baseAttack", "_baseMaxHp", "_baseCritRate", "_baseCritPower", "_baseDefense", "_baseSpeed")}
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["base6"] = out


def _drawer_dump(report):
    out = {}
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        if dl is None:
            out["dl"] = "no dl"
        else:
            nm = dl.get_drawer_field("equipDrawerName")
            d = dl.get_drawer_field("equipDrawer")
            y = dl.get_drawer_field("equipDrawerYushe")
            out["names"] = [str(x) for x in list(nm)[:30]]
            out["n"] = len(list(d))
            out["y"] = [str(list(y)[i])[:160] for i in range(min(len(y), 25))]
        g = _g(); p = getattr(g, "player1", None)
        info = getattr(p, "prefab_info", None) or {}
        tms = info.get("prefab_teams") or {}
        out["teams"] = [(k, (v or {}).get("name")) for k, v in list(tms.items())[:12]]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["drawer"] = out


def _drawer_save_look(report):
    out = {}
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        if dl is not None:
            f = getattr(dl, "saveYushe", None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out["saveYushe_names"] = [str(x) for x in co.co_names][:60]
                out["saveYushe_consts"] = [str(x)[:80] for x in co.co_consts][:20]
            out["dl_fns"] = [x for x in dir(dl) if "drawer" in x.lower() or "yushe" in x.lower()][:60]
        mp = sys.modules.get("module.equip.EquipPrefabPanel")
        if mp is not None:
            f2 = getattr(mp, "saveYushe", None)
            co2 = getattr(f2, "__code__", None)
            if co2 is not None:
                out["mp_saveYushe_names"] = [str(x) for x in co2.co_names][:60]
            out["mp_fns"] = [x for x in dir(mp) if "yushe" in x.lower() or "save" in x.lower()][:40]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["drawersave"] = out


def _drawer_api_look(report):
    import inspect
    out = {}
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        for fn in ("saveDrawer","saveDrawerBatch","reqSaveDrawer","localSaveDrawer","batch_local_save_drawer_field","equip_drawer_new","set_drawer_field_at","ensure_drawer_length","remove_drawer"):
            f = getattr(dl, fn, None)
            if f is None: continue
            try: out[fn] = str(inspect.signature(f))
            except Exception: out[fn] = "?"
            co = getattr(f, "__code__", None)
            if co is not None:
                out[fn+"_names"] = [str(x) for x in co.co_names][:30]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["drawerapi"] = out


def _base_ids(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        want = (228, 205, 591, 579, 601, 372, 379, 613)
        for u, h in hs.items():
            try: hid = int(getattr(h, "heroId", 0) or 0)
            except Exception: continue
            if hid in want and hid not in out:
                a = h.getAwakeBattleAttr()
                out[str(hid)] = {k: round(getattr(a, k, 0) or 0, 2) for k in
                                 ("_baseAttack", "_baseMaxHp", "_baseCritRate", "_baseCritPower", "_baseDefense", "_baseSpeed")}
                out[str(hid)]["_awake"] = int(getattr(h, "_awake", 0) or 0)
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["baseids"] = out


def _pf_team(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        info = getattr(p, "prefab_info", None) or {}
        tms = info.get("prefab_teams") or {}
        out["teams"] = [(k, v.get("name"), list(v.get("hero_list") or [])) for k, v in tms.items() if v.get("name") == "真八岐大蛇·6人"]
        plan = _load_json("keboss_team_plan.json") or {}
        team = (plan.get("teams") or [{}])[0]
        byhid = _kb_byhid_pref(p)
        out["want"] = [byhid.get(int(h)) for h in (team.get("heroIds") or [])]
        out["heroIds"] = team.get("heroIds")
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["pfterm"] = out


def _limit_look(report):
    hits = []
    for mn, m in list(sys.modules.items()):
        try:
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict):
                continue
            for k, v in list(dd.items())[:2000]:
                try:
                    co = getattr(v, "__code__", None)
                    cs = getattr(co, "co_consts", None) if co is not None else None
                    if cs and any(isinstance(c, str) and "位置上限" in c for c in cs):
                        hits.append([mn, k])
                except Exception:
                    pass
                try:
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:300]:
                            try:
                                c2 = getattr(vv, "__code__", None)
                                cs2 = getattr(c2, "co_consts", None) if c2 is not None else None
                                if cs2 and any(isinstance(c, str) and "位置上限" in c for c in cs2):
                                    hits.append([mn + "." + k, kk])
                            except Exception:
                                continue
                except Exception:
                    pass
        except Exception:
            continue
    report["limitlook"] = hits[:20]


def _pfinfo_keys(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        info = getattr(p, "prefab_info", None) or {}
        out["keys"] = list(info.keys())
        for k, v in info.items():
            if k in ("prefab_teams", "prefab_team_groups", "prefab_team_group_list"):
                continue
            out[k] = str(v)[:200]
        out["p_attrs"] = [k for k in dir(p) if "prefab" in k.lower()][:40]
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["pfkeys"] = out


def _ext_look(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        for k in ("new_prefab_team_extend", "heroTeamPrefabs", "heroTeamPrefabGroup"):
            try:
                v = getattr(p, k, None)
                out[k] = (type(v).__name__, str(v)[:400])
            except Exception as e:
                out[k] = "err " + type(e).__name__
        # also look at prefab_team fields of a team (keys)
        info = getattr(p, "prefab_info", None) or {}
        tms = info.get("prefab_teams") or {}
        for tid, tv in list(tms.items())[:3]:
            out["tm_" + tid[:8]] = list(tv.keys()) if isinstance(tv, dict) else type(tv).__name__
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:80]
    report["extlook"] = out


def _team_detail(report):
    try:
        g = _g(); p = getattr(g, "player1", None)
        info = getattr(p, "prefab_info", None) or {}
        tms = info.get("prefab_teams") or {}
        tv = tms.get("2cbc924ed7fdc25944d2e6e2") or {}
        report["teamdetail"] = {k: str(v)[:300] for k, v in tv.items()}
    except Exception as e:
        report["teamdetail"] = type(e).__name__


def _pf_all(report):
    out = []
    try:
        g = _g(); p = getattr(g, "player1", None)
        info = getattr(p, "prefab_info", None) or {}
        for tid, v in (info.get("prefab_teams") or {}).items():
            out.append([tid, v.get("name"), int(v.get("hero_num") or 0), list(v.get("hero_list") or []), v.get("yys_id")])
    except Exception as e:
        out = ["e:" + type(e).__name__]
    report["pfall"] = out


def _kb_adopt_team(report):
    try:
        p = _g().player1
        info = p.prefab_info or {}
        tms = info.get("prefab_teams") or {}
        tid = "fd856e9f54e7bfd23ead3fb2"
        v = tms.get(tid) or {}
        if not v:
            report["adopt"] = "no team"; return
        td = {"name": "\u55b5\u55b5\u5267\u573a\u00b7\u901a\u7528",
              "hero_list": list(v.get("hero_list") or []),
              "yys_id": v.get("yys_id"), "yys_ai_skill": 0,
              "hero_num": len(v.get("hero_list") or []),
              "hero_ai_skills": [0] * len(v.get("hero_list") or []),
              "shss": "", "hunling_id": ""}
        p.prefab_logic_update_prefab_team(tid, td)
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        mp = sys.modules.get("module.equip.EquipPrefabPanel")
        y = dl.get_drawer_field("equipDrawerYushe")
        nm = dl.get_drawer_field("equipDrawerName")
        dd = dl.get_drawer_field("equipDrawer")
        while len(y) < len(dd):
            y.append([])
        pairs = [(24, "dc5f71220fb6cb37473e8f26"), (25, "60d33c71c6969eba53008903"),
                 (26, "b1b32be5e8cfdb25aeab10f0"), (27, "e875083e6169dd8b27e5023a"),
                 (28, "2cfad0dbfc5c4180c578b2df")]
        got = []
        for i, uid in pairs:
            if i < len(y):
                y[i] = [[uid, tid]]
                got.append([i, nm[i] if i < len(nm) else ""])
        mp.saveYushe()
        report["adopt"] = {"tid": tid, "name": td["name"], "bound": got}
    except Exception as e:
        report["adopt"] = type(e).__name__ + ":" + str(e)[:80]


def _kb_set_scheme26(report):
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        row = ["a9768ce840a08a8eccec7ce2", "7ec6723dc8afb66868507c3e", "eb0c06d4206a31bb00796246",
               "e38e0253d861823330549588", "53cd9f93b49b2e6c0b896373", "6407ef2f13b46c7e1f21ebcc"]
        i = 26
        old = d[i]
        d[i] = row
        dl.saveDrawer(0, i, row, nm[i])
        report["scheme26"] = {"i": i, "name": nm[i], "old": old, "new": row}
    except Exception as e:
        report["scheme26"] = type(e).__name__ + ":" + str(e)[:80]


def _kb_getschema(report):
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        i = 26
        report["schema26"] = {"name": nm[i], "row": list(d[i]), "y": y[i] if i < len(y) else None}
    except Exception as e:
        report["schema26"] = type(e).__name__ + ":" + str(e)[:80]


def _callrec_off(report):
    g = _g(); p = getattr(g, "player1", None)
    try:
        orig = getattr(g, "_CR_ORIG", None)
        if orig is not None and p is not None:
            try:
                setattr(p, "callServerMethod", orig)
            except Exception:
                pass
        setattr(g, "_CR_W", False)
        report["callrec_off"] = bool(orig)
    except Exception as e:
        report["callrec_off"] = type(e).__name__


def _base_ids2(report):
    out = {}
    try:
        g = _g(); p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        want = (557, 570, 591, 601, 379, 372)
        for u, h in hs.items():
            try: hid = int(getattr(h, "heroId", 0) or 0)
            except Exception: continue
            if hid in want and hid not in out:
                a = h.getAwakeBattleAttr()
                out[str(hid)] = {k: round(getattr(a, k, 0) or 0, 2) for k in
                                 ("_baseAttack", "_baseMaxHp", "_baseCritRate", "_baseCritPower", "_baseDefense", "_baseSpeed")}
                out[str(hid)]["_awake"] = int(getattr(h, "_awake", 1) or 0)
                out[str(hid)]["_lv"] = int(getattr(h, "_level", 0) or 0)
    except Exception as e:
        out["e"] = type(e).__name__ + ":" + str(e)[:60]
    report["baseids2"] = out


def _kb_del_extra(report):
    try:
        p = _g().player1
        p.prefab_logic_del_prefab_team("b9eee19ba6440525da25c04a", "0501945191702023c8421eff")
        report["delextra"] = "sent b9eee19b"
    except Exception as e:
        report["delextra"] = type(e).__name__ + ":" + str(e)[:80]


def _groups_dump(report):
    out = []
    try:
        p = _g().player1
        gs = (p.prefab_info or {}).get("prefab_team_groups") or {}
        for k, v in gs.items():
            out.append([k, v.get("name"), list(v.get("team_list") or [])])
    except Exception as e:
        out = ["e:" + type(e).__name__]
    report["groupsdump"] = out


def _sig_del(report):
    try:
        import inspect
        p = _g().player1
        f = p.prefab_logic_del_prefab_team
        report["sigdel"] = str(inspect.signature(f))
        co = getattr(f, "__code__", None)
        if co is not None:
            report["sigdel_vars"] = list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])
            report["sigdel_names"] = [str(x) for x in co.co_names][:25]
    except Exception as e:
        report["sigdel"] = type(e).__name__ + ":" + str(e)[:80]


def _item_dump(report):
    try:
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        uid = "ee6c38dc6c0714c6c6030d01"
        it = inv.get(uid)
        if it is None:
            report["item"] = "missing"; return
        out = {}
        for k in ("_uid", "_equipId", "_suitId", "_qua", "_strongLevel", "_base_rindex", "_baseAttrRate",
                  "_strengthenedBaseAttrValue", "_rattr", "_randAttrRates", "_lock", "_inHero", "_attrDict"):
            try: out[k] = str(getattr(it, k, None))[:600]
            except Exception: pass
        report["item"] = out
        report["item_dir"] = [x for x in dir(it) if not x.startswith("__")][:60]
    except Exception as e:
        report["item"] = type(e).__name__ + ":" + str(e)[:80]


def _item_mod(report):
    try:
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        uid = "ee6c38dc6c0714c6c6030d01"
        it = inv.get(uid)
        if it is None:
            report["mod"] = "missing"; return
        before = str(getattr(it, "_rattr", None))
        changed = False
        for pair in (getattr(it, "_rattr", None) or []):
            if pair[0] == "speedAdditionVal":
                pair[1] = pair[1] + 1
                changed = True
        if changed:
            d = {}
            for pair in it._rattr:
                d[pair[0]] = pair[1]
            it._randAttrRates = d
        for a in ("_attrDict", "_randomAttrDict", "_baseAttrDict", "_init_dict", "_single_attr"):
            try: setattr(it, a, None)
            except Exception: pass
        it._lazy_initialized = False
        try:
            ad = it.getAttrDict()
            report["attr_after"] = str(ad)[:300]
        except Exception as e:
            report["attr_after"] = "e " + type(e).__name__
        report["mod"] = {"before": before, "after": str(getattr(it, "_rattr", None)), "changed": changed}
    except Exception as e:
        report["mod"] = type(e).__name__ + ":" + str(e)[:80]


def _state_look(report):
    try:
        g = _g(); p = getattr(g, "player1", None)
        out = {"has_p": p is not None}
        if p is not None:
            hs = getattr(p, "heroes", None)
            inv = getattr(p, "inventory", None)
            out["heroes_type"] = type(hs).__name__ if hs is not None else None
            out["heroes_len"] = len(hs) if hs is not None else None
            out["inv_len"] = len(inv) if inv is not None else None
            out["has_xue"] = ("e875083e6169dd8b27e5023a" in (hs or {}))
        report["state"] = out
    except Exception as e:
        report["state"] = type(e).__name__ + ":" + str(e)[:80]


def _state_look2(report):
    try:
        g = _g(); p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        ks = list(hs.keys())[:5]
        out = {"keys": [str(k)[:36] for k in ks]}
        k0 = ks[0] if ks else None
        if k0 is not None:
            h = hs.get(k0)
            out["h_uid"] = str(getattr(h, "_uid", None))
            out["h_hid"] = str(getattr(h, "heroId", None))
            out["h_keys"] = [x for x in dir(h) if "uid" in x.lower()][:10]
        report["state2"] = out
    except Exception as e:
        report["state2"] = type(e).__name__ + ":" + str(e)[:80]


def _state_look3(report):
    try:
        p = _g().player1
        hs = p.heroes or {}
        for k, h in hs.items():
            if int(getattr(h, "heroId", 0) or 0) == 591:
                report["xue"] = {"key": str(k)[:40], "heroUid": str(getattr(h, "heroUid", None))[:40],
                                 "uid": str(getattr(h, "uid", None))[:40],
                                 "equips": list(getattr(h, "_equips", []) or [])}
                break
    except Exception as e:
        report["xue"] = type(e).__name__ + ":" + str(e)[:80]


def _tune_list(report):
    try:
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        out = []
        for uid, it in inv.items():
            try:
                eid = int(getattr(it, "_equipId", 0) or 0)
                if eid not in _SN_BASEIDS:
                    continue
                slot = _SN_BASEIDS.index(eid) + 1
                ra = []
                for pair in (getattr(it, "_rattr", None) or []):
                    try: ra.append([str(pair[0]), float(pair[1])])
                    except Exception: pass
                out.append([str(uid), int(getattr(it, "_suitId", 0) or 0), slot,
                            int(getattr(it, "_base_rindex", 0) or 0),
                            float(getattr(it, "_strengthenedBaseAttrValue", 0) or 0),
                            ra, int(getattr(it, "_qua", 0) or 0),
                            int(getattr(it, "_strongLevel", 0) or 0)])
            except Exception:
                continue
        with open(os.path.join(_SUPDIR or "", "tune_list.json"), "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False)
        report["tune_list"] = len(out)
        report["tune_list_ts"] = round(time.time(), 3)
    except Exception as e:
        report["tune_list"] = type(e).__name__ + ":" + str(e)[:80]


def _tune_apply(report):
    try:
        g = _g()
        cmd = _load_json("tune_cmd.json")
        if not cmd:
            report["tune"] = "no cmd"; return
        cid = cmd.get("id")
        if cid is not None and getattr(g, "_TUNE_LAST", None) == cid:
            report["tune"] = {"id": cid, "dup": True}; return
        p = g.player1
        inv = getattr(p, "inventory", None) or {}
        res = []
        for op in (cmd.get("ops") or []):
            uid = op.get("uid")
            it = inv.get(uid)
            if it is None:
                res.append([uid, "missing"]); continue
            try:
                cur = {}
                for pair in (getattr(it, "_rattr", None) or []):
                    cur[str(pair[0])] = float(pair[1])
                for k, v in (op.get("sub") or {}).items():
                    if v is None or float(v) <= 0:
                        cur.pop(k, None)
                    else:
                        cur[k] = float(v)
                pairs = [[k, v] for k, v in cur.items() if v]
                it._rattr = pairs
                it._randAttrRates = {k: v for k, v in cur.items() if v}
                m = op.get("main")
                if m:
                    it._base_rindex = int(m.get("rindex", getattr(it, "_base_rindex", 0)))
                    if "val" in m:
                        it._strengthenedBaseAttrValue = float(m["val"])
                for a in ("_attrDict", "_randomAttrDict", "_baseAttrDict", "_init_dict", "_single_attr"):
                    try: setattr(it, a, None)
                    except Exception: pass
                it._lazy_initialized = False
                try: ad = str(it.getAttrDict())[:400]
                except Exception: ad = ""
                res.append([uid, "ok", ad])
            except Exception as e:
                res.append([uid, type(e).__name__ + ":" + str(e)[:60]])
        if cid is not None:
            try: setattr(g, "_TUNE_LAST", cid)
            except Exception: pass
        report["tune"] = res
    except Exception as e:
        report["tune"] = type(e).__name__ + ":" + str(e)[:80]


def _hero_methods(report):
    try:
        p = _g().player1
        for k, h in (p.heroes or {}).items():
            if int(getattr(h, "heroId", 0) or 0) == 591:
                ms = [x for x in dir(h) if "attr" in x.lower() or "power" in x.lower() or "calc" in x.lower()]
                report["hm"] = {"methods": ms[:40], "equips": list(getattr(h, "_equips", []) or [])}
                for nm in ("getBattleAttr", "getAwakeBattleAttr", "getShowBattleAttr", "battleAttr", "attr"):
                    try:
                        v = getattr(h, nm, None)
                        if callable(v):
                            a = v()
                            report["hm_" + nm] = {kk: str(getattr(a, kk, None))[:30] for kk in dir(a) if kk.startswith("_base") or "total" in kk.lower()}[0:0] or str(a)[:100]
                    except Exception as e:
                        pass
                break
    except Exception as e:
        report["hm"] = type(e).__name__ + ":" + str(e)[:80]


def _hero_total(report):
    try:
        p = _g().player1
        for k, h in (p.heroes or {}).items():
            if int(getattr(h, "heroId", 0) or 0) == 591:
                out = {}
                for nm in ("total_attr", "all_attrs", "rattr"):
                    try:
                        v = getattr(h, nm, None)
                        v = v() if callable(v) else v
                        out[nm] = str(v)[:600]
                    except Exception as e:
                        out[nm] = "e " + type(e).__name__
                a = h.getAwakeBattleAttr()
                out["awake_attr"] = str(a)[:300]
                report["ht"] = out
                break
    except Exception as e:
        report["ht"] = type(e).__name__ + ":" + str(e)[:80]


def _tune_panel(report):
    try:
        tgt = _load_json("tune_target.json") or {}
        hid = int(tgt.get("heroId") or 0)
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        hero = None
        for k, h in (getattr(p, "heroes", None) or {}).items():
            if int(getattr(h, "heroId", 0) or 0) == hid:
                hero = h; break
        if hero is None:
            report["panel"] = "no hero"; return
        try:
            awake = bool(getattr(hero, "_awake", 1))
        except Exception:
            awake = True
        try:
            a = hero.getAwakeBattleAttr() if awake else hero.getUnAwakeBattleAttr()
        except Exception:
            a = hero.getAwakeBattleAttr()
        atk0 = float(getattr(a, "_baseAttack", 0) or 0)
        hp0 = float(getattr(a, "_baseMaxHp", 0) or 0)
        df0 = float(getattr(a, "_baseDefense", 0) or 0)
        cr = float(getattr(a, "_baseCritRate", 0) or 0)
        cd = 1.0 + float(getattr(a, "_baseCritPower", 0) or 0)
        sp = float(getattr(a, "_baseSpeed", 0) or 0)
        add = {}
        for u in (getattr(hero, "_equips", None) or []):
            it = inv.get(u)
            if it is None:
                continue
            try:
                ad = it.getAttrDict()
            except Exception:
                ad = getattr(it, "_attrDict", None) or {}
            for k, v in (ad or {}).items():
                add[k] = add.get(k, 0.0) + float(v or 0)
        report["panel"] = {
            "ts": round(time.time(), 3),
            "heroId": hid,
            "atk": round(atk0 * (1 + add.get("attackAdditionRate", 0)) + add.get("attackAdditionVal", 0), 1),
            "hp": round(hp0 * (1 + add.get("maxHpAdditionRate", 0)) + add.get("maxHpAdditionVal", 0), 1),
            "def": round(df0 * (1 + add.get("defenseAdditionRate", 0)) + add.get("defenseAdditionVal", 0), 1),
            "crit": round((cr + add.get("critRateAdditionVal", 0)) * 100, 1),
            "cd": round((cd + add.get("critPowerAdditionVal", 0)) * 100, 1),
            "spd": round(sp + add.get("speedAdditionVal", 0), 1),
            "hit": round(add.get("debuffEnhance", 0) * 100, 1),
            "res": round(add.get("debuffResist", 0) * 100, 1),
            "equips": len(getattr(hero, "_equips", None) or []),
        }
    except Exception as e:
        report["panel"] = type(e).__name__ + ":" + str(e)[:80]


def _clean_our_equips(report):
    try:
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        plan = _load_json("suit_equips_plan.json") or {}
        uids = set()
        for rec in (plan.get("items") or []):
            try: uids.add(str(rec[0]))
            except Exception: pass
        removed = 0
        for u in list(inv.keys()):
            if str(u) in uids:
                inv.pop(u, None); removed += 1
        worn = 0
        for h in (getattr(p, "heroes", None) or {}).values():
            eq = getattr(h, "_equips", None)
            if eq:
                for i in range(len(eq)):
                    if str(eq[i]) in uids:
                        eq[i] = None; worn += 1
        report["clean"] = {"removed": removed, "worn_cleared": worn, "inv": len(inv)}
    except Exception as e:
        report["clean"] = type(e).__name__ + ":" + str(e)[:80]


def _max_all_heroes(report):
    ok = 0; bad = 0
    try:
        p = _g().player1
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                h._level = 40; h._star = 6; h._awake = 1
                try:
                    tpl = h.getHeroTemplate()
                    sks = tpl.get("skill") if hasattr(tpl, "get") else None
                    ids = []
                    for x in (sks or ()):
                        try: xi = int(x)
                        except Exception: continue
                        if xi > 0 and xi not in ids: ids.append(xi)
                    if ids:
                        h.skillList = [[x, 5] for x in ids]
                        h.selectSkills = list(ids)
                except Exception:
                    pass
                ok += 1
            except Exception:
                bad += 1
        report["maxall"] = {"ok": ok, "bad": bad}
    except Exception as e:
        report["maxall"] = type(e).__name__ + ":" + str(e)[:80]


def _hero_tpl_look(report):
    try:
        p = _g().player1
        out = {}
        for k, h in (getattr(p, "heroes", None) or {}).items():
            if int(getattr(h, "heroId", 0) or 0) == 591:
                tpl = h.getHeroTemplate()
                out["keys"] = list(tpl.keys()) if hasattr(tpl, "keys") else str(type(tpl))
                out["sample"] = {kk: str(tpl.get(kk))[:80] for kk in list(tpl.keys())[:40]} if hasattr(tpl, "keys") else ""
                out["skillList"] = str(getattr(h, "skillList", None))[:200]
                out["selectSkills"] = str(getattr(h, "selectSkills", None))[:200]
                break
        hd = sys.modules.get("com.HeroData")
        out["hd_attrs"] = [x for x in dir(hd) if not x.startswith("__")][:40] if hd else None
        report["tpllook"] = out
    except Exception as e:
        report["tpllook"] = type(e).__name__ + ":" + str(e)[:80]


def _rarity_scan(report):
    try:
        hd = sys.modules.get("com.HeroData")
        out = {}
        for nm in ("DATA_HERO", "DATA_NEW_HERO"):
            d = getattr(hd, nm, None)
            out[nm + "_type"] = type(d).__name__
            try: out[nm + "_len"] = len(d)
            except Exception: pass
            if isinstance(d, dict):
                ks = list(d)[:3]
                out[nm + "_sample"] = [str(k) for k in ks]
                for k in ks:
                    v = d[k]
                    rr = None
                    try: rr = v.get("rarity")
                    except Exception: pass
                    out[nm + "_r"] = str(rr)
                    out[nm + "_keys"] = list(v.keys())[:20] if isinstance(v, dict) else str(type(v))
                # count by rarity
                from collections import Counter
                c = Counter()
                for k, v in d.items():
                    try: c[str(v.get("rarity"))] += 1
                    except Exception: c["?"] += 1
                out[nm + "_rarities"] = dict(c)
        report["rs"] = out
    except Exception as e:
        report["rs"] = type(e).__name__ + ":" + str(e)[:80]


def _rarity_scan2(report):
    try:
        hd = sys.modules.get("com.HeroData")
        d = getattr(hd, "DATA_HERO", None)
        out = {"attrs": [x for x in dir(d) if not x.startswith("__")][:60]}
        for a in ("data", "DATA", "_data", "items", "values", "keys"):
            try:
                v = getattr(d, a, None)
                out[a] = (type(v).__name__, str(v)[:120])
            except Exception: pass
        try:
            out["len"] = len(d)
        except Exception as e:
            out["len_err"] = type(e).__name__
        try:
            out["first"] = str(list(d.keys())[:5]) if hasattr(d, "keys") else str(list(d)[:5])
        except Exception as e:
            out["first_err"] = type(e).__name__
        report["rs2"] = out
    except Exception as e:
        report["rs2"] = type(e).__name__ + ":" + str(e)[:80]


def _rarity_scan3(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        out = {"attrs": [x for x in dir(data) if not x.startswith("__")][:40]}
        try:
            ks = list(data.keys())[:5]
            out["keys"] = [str(k) for k in ks]
        except Exception as e:
            out["keys_err"] = type(e).__name__
        try:
            out["len"] = len(data)
        except Exception as e:
            out["len_err"] = type(e).__name__
        report["rs3"] = out
    except Exception as e:
        report["rs3"] = type(e).__name__ + ":" + str(e)[:80]


def _rarity_scan4(report):
    try:
        p = _g().player1
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        have = set()
        for h in (getattr(p, "heroes", None) or {}).values():
            try: have.add(int(getattr(h, "heroId", 0)))
            except Exception: pass
        from collections import Counter
        c = Counter()
        miss = []
        for k, v in data.items():
            try:
                rr = str(v.get("rarity"))
            except Exception:
                rr = "?"
            c[rr] += 1
            try:
                hid = int(k)
            except Exception:
                continue
            if rr in ("SP", "SSR", "sp", "ssr", "4", "5") and hid not in have:
                try: nm = str(v.get("name"))
                except Exception: nm = ""
                miss.append([hid, nm])
        report["r4"] = {"counts": dict(c), "missing_n": len(miss), "missing_sample": miss[:30], "have": len(have)}
        with open(os.path.join(_SUPDIR or "", "missing_spssr.json"), "w", encoding="utf-8") as fh:
            json.dump(miss, fh, ensure_ascii=False)
    except Exception as e:
        report["r4"] = type(e).__name__ + ":" + str(e)[:80]


def _have_rarity(report):
    try:
        p = _g().player1
        from collections import Counter
        seen = {}
        for h in (getattr(p, "heroes", None) or {}).values():
            try:
                hid = int(getattr(h, "heroId", 0))
            except Exception:
                continue
            if hid in seen:
                continue
            try:
                tpl = h.getHeroTemplate()
                rr = tpl.get("rarity"); nm = tpl.get("name")
            except Exception:
                rr = None; nm = None
            seen[hid] = [rr, nm]
        c = Counter(str(v[0]) for v in seen.values())
        report["hr"] = {"n": len(seen), "counts": dict(c),
                        "sample": [[k, str(v[0]), str(v[1])] for k, v in list(seen.items())[:60]]}
    except Exception as e:
        report["hr"] = type(e).__name__ + ":" + str(e)[:80]


def _miss_played(report):
    try:
        p = _g().player1
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        have = set()
        for h in (getattr(p, "heroes", None) or {}).values():
            try: have.add(int(getattr(h, "heroId", 0)))
            except Exception: pass
        from collections import Counter
        c = Counter(); miss = []
        for k, v in data.items():
            try: hid = int(k)
            except Exception: continue
            if hid in have: continue
            try: rr = str(v.get("rarity")); ty = str(v.get("type")); nm = str(v.get("name"))
            except Exception: continue
            c[rr + "/" + ty] += 1
            if rr in ("4", "5") and ty == "2":
                miss.append([hid, nm, rr])
        report["mp"] = {"counts": dict(c), "miss_n": len(miss), "sample": miss[:40]}
        with open(os.path.join(_SUPDIR or "", "missing_spssr.json"), "w", encoding="utf-8") as fh:
            json.dump(miss, fh, ensure_ascii=False)
    except Exception as e:
        report["mp"] = type(e).__name__ + ":" + str(e)[:80]


def _add_missing_heroes(report):
    try:
        g = _g(); p = g.player1
        hs = getattr(p, "heroes", None) or {}
        add = _load_json("missing_spssr.json") or []
        hd = sys.modules.get("com.HeroData"); cls = getattr(hd, "HeroData", None)
        from collections import Counter
        cnt = Counter(); rset = set()
        for uid, h in hs.items():
            try: hid = int(getattr(h, "heroId", 0))
            except Exception: continue
            cnt[hid] += 1
            try:
                if str(h.getHeroTemplate().get("rarity")) == "2":
                    rset.add(hid)
            except Exception: pass
        spare = []
        for uid, h in hs.items():
            hid = int(getattr(h, "heroId", 0))
            if hid in rset and cnt.get(hid, 0) >= 2:
                spare.append(uid); cnt[hid] -= 1
        added = 0; fails = 0; done = []
        for it in add:
            if not spare: break
            try: tgt = int(it[0])
            except Exception: continue
            if not spare: break
            uid = spare.pop(0)
            try:
                obj = cls({"heroUid": uid, "heroId": tgt}, p)
                try:
                    tpl = obj.getHeroTemplate()
                    sks = tpl.get("skill") if hasattr(tpl, "get") else None
                    ids = []
                    for x in (sks or ()):
                        try: xi = int(x)
                        except Exception: continue
                        if xi > 0 and xi not in ids: ids.append(xi)
                    if ids:
                        obj.skillList = [[x, 5] for x in ids]
                        obj.selectSkills = list(ids)
                except Exception: pass
                for a, v in (("_level", 40), ("_star", 6), ("_awake", 1)):
                    try: setattr(obj, a, v)
                    except Exception: pass
                hs[uid] = obj
                try:
                    ah = getattr(p, "allHeroes", None)
                    if isinstance(ah, dict): ah[uid] = obj
                except Exception: pass
                added += 1; done.append(tgt)
            except Exception:
                fails += 1
        report["addheroes"] = {"added": added, "fails": fails, "spare_left": len(spare), "total_want": len(add)}
    except Exception as e:
        report["addheroes"] = type(e).__name__ + ":" + str(e)[:80]


def _add_missing_heroes2(report):
    try:
        g = _g(); p = g.player1
        hs = getattr(p, "heroes", None) or {}
        hd = sys.modules.get("com.HeroData"); cls = getattr(hd, "HeroData", None)
        data = hd.DATA_HERO.data
        from collections import Counter
        have = set(); cnt = Counter()
        for uid, h in hs.items():
            try: hid = int(getattr(h, "heroId", 0))
            except Exception: continue
            have.add(hid); cnt[hid] += 1
        miss = []
        for k, v in data.items():
            try: hid = int(k)
            except Exception: continue
            if hid in have: continue
            try:
                if str(v.get("rarity")) in ("4", "5") and str(v.get("type")) == "2":
                    miss.append(hid)
            except Exception: pass
        spare = []
        for uid, h in hs.items():
            hid = int(getattr(h, "heroId", 0))
            if cnt.get(hid, 0) >= 2:
                spare.append(uid); cnt[hid] -= 1
        added = 0; fails = 0
        for tgt in miss:
            if not spare: break
            uid = spare.pop(0)
            try:
                obj = cls({"heroUid": uid, "heroId": tgt}, p)
                try:
                    tpl = obj.getHeroTemplate()
                    sks = tpl.get("skill") if hasattr(tpl, "get") else None
                    ids = []
                    for x in (sks or ()):
                        try: xi = int(x)
                        except Exception: continue
                        if xi > 0 and xi not in ids: ids.append(xi)
                    if ids:
                        obj.skillList = [[x, 5] for x in ids]
                        obj.selectSkills = list(ids)
                except Exception: pass
                for a, v in (("_level", 40), ("_star", 6), ("_awake", 1)):
                    try: setattr(obj, a, v)
                    except Exception: pass
                hs[uid] = obj
                try:
                    ah = getattr(p, "allHeroes", None)
                    if isinstance(ah, dict): ah[uid] = obj
                except Exception: pass
                added += 1
            except Exception:
                fails += 1
        report["addheroes2"] = {"added": added, "fails": fails, "spare_left": len(spare), "miss_before": len(miss)}
    except Exception as e:
        report["addheroes2"] = type(e).__name__ + ":" + str(e)[:80]


def _find_byname(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        hits = []
        for k, v in data.items():
            try:
                nm = str(v.get("name"))
            except Exception:
                continue
            if "蝴蝶精" in nm or "梦引" in nm:
                hits.append([int(k), nm, str(v.get("rarity")), str(v.get("type"))])
        report["byname"] = hits[:20]
    except Exception as e:
        report["byname"] = type(e).__name__ + ":" + str(e)[:80]


def _base5(report):
    try:
        p = _g().player1
        out = {}
        for hid in (591, 579, 601, 379, 594):
            for uid, h in (getattr(p, "heroes", None) or {}).items():
                try:
                    if int(getattr(h, "heroId", 0)) == hid:
                        a = h.getAwakeBattleAttr() if getattr(h, "_awake", 1) else h.getUnAwakeBattleAttr()
                        out[str(hid)] = {k: round(float(getattr(a, k, 0) or 0), 2) for k in
                                         ("_baseAttack", "_baseMaxHp", "_baseCritRate", "_baseCritPower", "_baseDefense", "_baseSpeed")}
                        out[str(hid)]["awake"] = int(getattr(h, "_awake", 0) or 0)
                        out[str(hid)]["uid"] = uid
                        break
                except Exception:
                    continue
        report["base5"] = out
    except Exception as e:
        report["base5"] = type(e).__name__ + ":" + str(e)[:80]


def _write_hw_schemes(report):
    try:
        plan = _load_json("keboss_team_plan.json") or {}
        team = (plan.get("teams") or [{}])[0]
        names = plan.get("names") or {}
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        out = []
        for i2, hid in enumerate(team.get("heroIds") or []):
            label = (str(team.get("name")) + "-" + str(names.get(str(hid), hid)))[:20]
            row = list(team["equips"][i2])[:6]
            if label in nm:
                i = nm.index(label); d[i] = row
            else:
                i = len(d); d.append(row); nm.append(label)
            while len(y) < len(d):
                y.append([])
            y[i] = []
            try: dl.saveDrawer(0, i, row, label)
            except Exception: pass
            out.append([i, label])
        report["hwschemes"] = out
    except Exception as e:
        report["hwschemes"] = type(e).__name__ + ":" + str(e)[:80]


def _clean_not_in_pool(report):
    try:
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        plan = _load_json("suit_equips_plan.json") or {}
        keep = set()
        for rec in (plan.get("items") or []):
            try: keep.add(str(rec[0]))
            except Exception: pass
        removed = 0
        for u in list(inv.keys()):
            if str(u) not in keep:
                inv.pop(u, None); removed += 1
        worn = 0
        for h in (getattr(p, "heroes", None) or {}).values():
            eq = getattr(h, "_equips", None)
            if eq:
                for i in range(len(eq)):
                    if eq[i] is not None and str(eq[i]) not in keep:
                        eq[i] = None; worn += 1
        report["clean2"] = {"removed": removed, "worn_cleared": worn, "keep": len(keep), "inv": len(inv)}
    except Exception as e:
        report["clean2"] = type(e).__name__ + ":" + str(e)[:80]


def _add4_needed(report):
    try:
        g = _g(); p = g.player1
        hs = getattr(p, "heroes", None) or {}
        hd = sys.modules.get("com.HeroData"); cls = getattr(hd, "HeroData", None)
        from collections import Counter
        cnt = Counter(); rset = set()
        for uid, h in hs.items():
            try: hid = int(getattr(h, "heroId", 0))
            except Exception: continue
            cnt[hid] += 1
            try:
                if str(h.getHeroTemplate().get("rarity")) == "2":
                    rset.add(hid)
            except Exception: pass
        spare = []
        for uid, h in hs.items():
            hid = int(getattr(h, "heroId", 0))
            if hid in rset and cnt.get(hid, 0) >= 2:
                spare.append(uid); cnt[hid] -= 1
        targets = [601, 579, 379, 594]
        have_ids = {int(getattr(h, "heroId", 0)) for h in hs.values()}
        done = []
        for tgt in targets:
            if tgt in have_ids: continue
            if not spare: break
            uid = spare.pop(0)
            try:
                obj = cls({"heroUid": uid, "heroId": tgt}, p)
                try:
                    tpl = obj.getHeroTemplate()
                    sks = tpl.get("skill") if hasattr(tpl, "get") else None
                    ids = []
                    for x in (sks or ()):
                        try: xi = int(x)
                        except Exception: continue
                        if xi > 0 and xi not in ids: ids.append(xi)
                    if ids:
                        obj.skillList = [[x, 5] for x in ids]
                        obj.selectSkills = list(ids)
                except Exception: pass
                for a, v in (("_level", 40), ("_star", 6), ("_awake", 1)):
                    try: setattr(obj, a, v)
                    except Exception: pass
                hs[uid] = obj
                try:
                    ah = getattr(p, "allHeroes", None)
                    if isinstance(ah, dict): ah[uid] = obj
                except Exception: pass
                done.append([tgt, uid])
            except Exception:
                pass
        # also max 雪御前 (595 not; 591)
        for uid, h in hs.items():
            try:
                if int(getattr(h, "heroId", 0)) == 591:
                    h._level = 40; h._star = 6; h._awake = 1
                    tpl = h.getHeroTemplate(); sks = tpl.get("skill")
                    ids = [int(x) for x in sks if int(x) > 0]
                    h.skillList = [[x, 5] for x in ids]
                    h.selectSkills = ids
                    break
            except Exception:
                pass
        report["add4"] = {"done": done, "spare_left": len(spare)}
    except Exception as e:
        report["add4"] = type(e).__name__ + ":" + str(e)[:80]


def _apis_look(report):
    try:
        p = _g().player1
        ks = (k for k in dir(p))
        out = {}
        for k in ks:
            lk = k.lower()
            if any(w in lk for w in ("hero", "summon", "grow", "awake", "skill", "gacha", "draw", "compose", "star", "level")):
                out[k] = type(getattr(p, k, None)).__name__
        report["apis"] = out
    except Exception as e:
        report["apis"] = type(e).__name__ + ":" + str(e)[:80]


def _auto_hero_tick():
    try:
        _nz_splash_100_tick()
    except Exception:
        pass
    try:
        _ensure_nz_diag2()
    except Exception:
        pass
    try:
        _ensure_nz_finaldiag()
    except Exception:
        pass
    try:
        _h15_special_tick()
    except Exception:
        pass
    try:
        _ensure_nz_all()
    except Exception:
        pass
    try:
        _nz_battle_tick()
    except Exception:
        pass
    try:
        _xy_nz_skill_tick()
    except Exception:
        pass
    try:
        _himiko_auto_equip()
    except Exception:
        pass
    try:
        _auto_login_tick()
    except Exception:
        pass
    try:
        _erk_install_final_v2()
    except Exception:
        pass
    try:
        _zhnv_cap_patch()
    except Exception:
        pass
    try:
        _erkou_hook_passive()
    except Exception:
        pass
    try:
        _erkou_patch_onstart()
    except Exception:
        pass
    try:
        _erkou_auto_apply()
    except Exception:
        pass
    try:
        _ensure_yecha_hook()
    except Exception:
        pass
    try:
        _ensure_tick_hook()
    except Exception:
        pass
    """每 tick 自检（1 秒节流）：缺的 4 个式神用固定 uid 的 R 卡补出来；601/579/379/594/591/232 拉满。"""
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None:
            return
        hs = getattr(p, "heroes", None) or {}
        if not hs:
            return
        now = time.time()
        try:
            if now - getattr(g, "_AH_T", 0) < 1.0:
                return
            setattr(g, "_AH_T", now)
        except Exception:
            pass
        ids = set()
        for h in hs.values():
            try: ids.add(int(getattr(h, "heroId", 0)))
            except Exception: pass
        need = [601, 579, 379, 594, 389, 608, 392, 372, 612, 276, 583]
        FIX = {601: "3350f4a90672d61009b32f6a", 579: "1d1395bf1cb726e4cbe996a7",
               379: "9c414b06fe4d674f22942c11", 594: "cd406fc698042f5275fb917e",
               389: "790589670c49071451a9e933", 608: "2f4a6923ddbea72f71311613",
               392: "f72011c3e6bc18e737d683fe", 372: "e915ef05d744bce8b6cad2c4",
               612: "1d5d969fb473ef810fa6526c", 276: "6ecffd4c4f7a181ccc5105a4"}
        if not all(t in ids for t in need):
            hd = sys.modules.get("com.HeroData"); cls = getattr(hd, "HeroData", None)
            from collections import Counter
            cnt = Counter(); rset = set()
            for uid, h in hs.items():
                try: hid = int(getattr(h, "heroId", 0))
                except Exception: continue
                cnt[hid] += 1
                try:
                    if str(h.getHeroTemplate().get("rarity")) == "2":
                        rset.add(hid)
                except Exception: pass
            spare = []
            for uid, h in hs.items():
                hid = int(getattr(h, "heroId", 0))
                if hid in rset and cnt.get(hid, 0) >= 2:
                    spare.append(uid); cnt[hid] -= 1
            for tgt in need:
                if tgt in ids:
                    continue
                uid = None
                fu = FIX.get(tgt)
                try:
                    if fu and fu in hs and int(getattr(hs[fu], "heroId", 0) or 0) != tgt:
                        uid = fu
                except Exception:
                    uid = None
                if uid is None:
                    if not spare:
                        continue
                    uid = spare.pop(0)
                try:
                    obj = cls({"heroUid": uid, "heroId": tgt}, p)
                    try:
                        tpl = obj.getHeroTemplate()
                        sks = tpl.get("skill") if hasattr(tpl, "get") else None
                        sid = []
                        for x in (sks or ()):
                            try: xi = int(x)
                            except Exception: continue
                            if xi > 0 and xi not in sid: sid.append(xi)
                        if sid:
                            obj.skillList = [[x, 5] for x in sid]
                            obj.selectSkills = list(sid)
                    except Exception: pass
                    for a, v in (("_level", 40), ("_star", 6), ("_awake", 1)):
                        try: setattr(obj, a, v)
                        except Exception: pass
                    hs[uid] = obj
                    try:
                        ah = getattr(p, "allHeroes", None)
                        if isinstance(ah, dict): ah[uid] = obj
                    except Exception: pass
                    ids.add(tgt)
                except Exception:
                    pass
        # 每次自检都确保这些满级/满技能/觉醒（服务端 push 会把这些覆盖回去）
        want_ids = (591, 232, 601, 579, 379, 594, 389, 608, 392, 372, 612, 597, 276, 263, 583)
        for h in hs.values():
            try:
                if int(getattr(h, "heroId", 0)) not in want_ids:
                    continue
                _hid = int(getattr(h, "heroId", 0) or 0)
                ok = (int(getattr(h, "_level", 0) or 0) == 40 and int(getattr(h, "_star", 0) or 0) == 6
                        and int(getattr(h, "_awake", 0) or 0) == 1)
                sids = []
                try:
                    tpl = h.getHeroTemplate(); sks = tpl.get("skill") or ()
                    for x in sks:
                        try: xi = int(x)
                        except Exception: continue
                        if xi > 0 and xi not in sids: sids.append(xi)
                    aw = tpl.get("awakeSkill")
                    awl = aw if isinstance(aw, (list, tuple)) else [aw]
                    for x in awl:
                        try: xi = int(x)
                        except Exception: continue
                        if xi > 0 and xi not in sids: sids.append(xi)
                except Exception:
                    pass
                want = [[x, _sk_maxlv(x)] for x in sids]
                sk = getattr(h, "skillList", None) or []
                cur = [[int(x[0]), int(x[1])] for x in sk if len(x) > 1]
                if ok and (not sids or cur == want):
                    continue
                h._level = 40; h._star = 6; h._awake = 1
                try:
                    if want:
                        h.skillList = want
                        h.selectSkills = list(sids)
                except Exception:
                    pass
            except Exception:
                pass
    except Exception:
        pass


def _check_team_stats(report):
    try:
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        out = {}
        for hid in (591, 601, 579, 379, 594):
            for u, h in (getattr(p, "heroes", None) or {}).items():
                try:
                    if int(getattr(h, "heroId", 0)) != hid:
                        continue
                    a = h.getAwakeBattleAttr() if getattr(h, "_awake", 1) else h.getUnAwakeBattleAttr()
                    add = {}
                    for eu in (getattr(h, "_equips", None) or []):
                        it = inv.get(eu)
                        if it is None: continue
                        try: ad = it.getAttrDict()
                        except Exception: ad = getattr(it, "_attrDict", None) or {}
                        for k, v in (ad or {}).items(): add[k] = add.get(k, 0.0) + float(v or 0)
                    out[str(hid)] = {
                        "uid": u, "level": getattr(h, "_level", 0), "star": getattr(h, "_star", 0),
                        "awake": getattr(h, "_awake", 0),
                        "skills": str(getattr(h, "skillList", None))[:120],
                        "equips": [str(x)[:8] for x in (getattr(h, "_equips", None) or [])],
                        "atk": round(float(getattr(a, "_baseAttack", 0)) * (1 + add.get("attackAdditionRate", 0)) + add.get("attackAdditionVal", 0), 1),
                        "crit": round((float(getattr(a, "_baseCritRate", 0)) + add.get("critRateAdditionVal", 0)) * 100, 1),
                        "cd": round((1 + float(getattr(a, "_baseCritPower", 0)) + add.get("critPowerAdditionVal", 0)) * 100, 1),
                        "spd": round(float(getattr(a, "_baseSpeed", 0)) + add.get("speedAdditionVal", 0), 1),
                        "hp": round(float(getattr(a, "_baseMaxHp", 0)) * (1 + add.get("maxHpAdditionRate", 0)) + add.get("maxHpAdditionVal", 0), 1),
                        "def": round(float(getattr(a, "_baseDefense", 0)) * (1 + add.get("defenseAdditionRate", 0)) + add.get("defenseAdditionVal", 0), 1),
                    }
                    break
                except Exception:
                    continue
        report["teamstats"] = out
    except Exception as e:
        report["teamstats"] = type(e).__name__ + ":" + str(e)[:80]


def _find_qiling(report):
    out = {}
    try:
        p = _g().player1
        names = [k for k in dir(p) if any(w in k.lower() for w in ("ling", "spirit", "soul", "chi", "artifact", "fete", "totem", "guard"))]
        out["p_attrs"] = names[:60]
        out["p_dict_keys"] = [k for k in (getattr(p, "__dict__", {}) or {}).keys() if "ling" in k.lower() or "soul" in k.lower()][:40]
    except Exception as e:
        out["p_err"] = type(e).__name__
    try:
        mods = [m for m in sys.modules if any(w in m.lower() for w in ("qiling", "ling", "spirit", "soulcard"))][:40]
        out["mods"] = mods
    except Exception:
        pass
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            try:
                dd = getattr(m, "__dict__", None)
                if not isinstance(dd, dict): continue
                for k, v in list(dd.items())[:400]:
                    try:
                        if isinstance(v, str) and "契灵" in v:
                            hits.append([mn, k, v[:60]]); break
                    except Exception: pass
            except Exception: continue
            if len(hits) > 20: break
        out["str_hits"] = hits[:20]
    except Exception:
        pass
    report["qiling"] = out


def _p_dir_dump(report):
    try:
        p = _g().player1
        names = [k for k in dir(p)]
        with open(os.path.join(_SUPDIR or "", "p_attrs.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(names))
        report["p_dir_n"] = len(names)
    except Exception as e:
        report["p_dir_n"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_look(report):
    try:
        out = {}
        for mn in ("module_new.hunling.logic.hunling_data", "module_new.hunling.logic.hunling_logic",
                   "avatarmembers.HunlingMember", "module_new.qiling_act.QilingActConst"):
            m = sys.modules.get(mn)
            if m is None:
                out[mn] = "missing"; continue
            out[mn] = [x for x in dir(m) if not x.startswith("__")][:40]
        report["hl"] = out
    except Exception as e:
        report["hl"] = type(e).__name__ + ":" + str(e)[:80]


def _soulcard_look(report):
    try:
        p = _g().player1
        sc = getattr(p, "soulCards", None)
        out = {"type": type(sc).__name__}
        try: out["len"] = len(sc)
        except Exception: pass
        if isinstance(sc, dict) and sc:
            k = list(sc)[:3]
            out["keys"] = [str(x)[:40] for x in k]
            v = sc[k[0]]
            out["val_type"] = type(v).__name__
            if hasattr(v, "__dict__"):
                out["fields"] = {kk: str(vv)[:120] for kk, vv in list(v.__dict__.items())[:40]}
            else:
                out["val"] = str(v)[:400]
        report["soulcard"] = out
    except Exception as e:
        report["soulcard"] = type(e).__name__ + ":" + str(e)[:80]


def _ensure_tick_hook():
    """原生 tick 有 300 次上限；用 callServerMethod（ping 每 3 秒）把 probe 再调度起来。"""
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None or getattr(g, "_LTR_HOOK", False):
            return
        fn = globals().get("_LTR_PROBE_FN")
        args = globals().get("_LTR_PROBE_ARGS")
        if fn is None or args is None:
            return
        orig = p.callServerMethod
        def w(name, params=None, *a, **kw):
            try:
                now = time.time()
                if now - getattr(g, "_LTR_LAST", 0) > 2.0:
                    setattr(g, "_LTR_LAST", now)
                    fn(*args)
            except Exception:
                pass
            return orig(name, params, *a, **kw)
        try: setattr(p, "callServerMethod", w)
        except Exception: pass
        setattr(g, "_LTR_HOOK", True)
    except Exception:
        pass


def _inv_types(report):
    try:
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        from collections import Counter
        c = Counter()
        samples = {}
        for u, it in inv.items():
            try: eid = int(getattr(it, "_equipId", 0) or 0)
            except Exception: eid = -1
            c[eid] += 1
            if eid not in (110006,120006,130006,140006,150006,160006) and eid not in samples:
                samples[eid] = {"uid": str(u), "attrs": [x for x in dir(it) if not x.startswith("__")][:25],
                                "dict": {k: str(v)[:60] for k, v in list(getattr(it, "__dict__", {}).items())[:20]}}
        report["invtypes"] = {"counts": dict(c), "samples": samples}
    except Exception as e:
        report["invtypes"] = type(e).__name__ + ":" + str(e)[:80]


def _qiling_module_look(report):
    try:
        out = {}
        m = sys.modules.get("module_new.qiling_act")
        if m is None:
            out["m"] = "missing"
        else:
            out["dir"] = [x for x in dir(m) if not x.startswith("__")][:60]
        # look at all loaded modules whose name contains qiling
        out["mods"] = [k for k in sys.modules if "qiling" in k.lower()][:50]
        p = _g().player1
        out["p_qiling"] = [k for k in dir(p) if "qiling" in k.lower()]
        out["p_contract"] = [k for k in dir(p) if "contract" in k.lower() or "契约" in k]
        report["qm"] = out
    except Exception as e:
        report["qm"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_data_look(report):
    try:
        m = sys.modules.get("module_new.hunling.logic.hunling_data")
        out = {}
        try:
            d = m.get_all_data()
            out["type"] = type(d).__name__
            out["repr"] = str(d)[:800]
            if isinstance(d, dict):
                out["keys"] = list(d.keys())[:20]
        except Exception as e:
            out["err"] = type(e).__name__ + ":" + str(e)[:80]
        report["hld"] = out
    except Exception as e:
        report["hld"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_probe2(report):
    try:
        m = sys.modules.get("module_new.hunling.logic.hunling_data")
        out = {}
        out["names"] = [k for k in dir(m) if not k.startswith("__")][:120]
        d = m.get_all_data()
        out["same_obj"] = (d is getattr(m, "_data", None))
        # module-level data holders
        for k in dir(m):
            if k.startswith("__"): continue
            try:
                v = getattr(m, k)
                if isinstance(v, dict) and v:
                    out.setdefault("dict_vars", {})[k] = str(v)[:120]
            except Exception: pass
        report["hl2"] = out
    except Exception as e:
        report["hl2"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_sig(report):
    try:
        m = sys.modules.get("module_new.hunling.logic.hunling_data")
        out = {}
        for fn in ("update_soul_value", "update_soul_info", "save_data", "get_soul_info", "get_souls", "get_all_data"):
            f = getattr(m, fn, None)
            try:
                co = getattr(f, "__code__", None)
                out[fn] = list(co.co_varnames[:co.co_argcount]) if co is not None else str(type(f))
            except Exception as e:
                out[fn] = "err " + type(e).__name__
        report["hlsig"] = out
    except Exception as e:
        report["hlsig"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_test(report):
    try:
        m = sys.modules.get("module_new.hunling.logic.hunling_data")
        uid = "e5d1caea3cee24942376ee9a"
        before = m.get_soul_info(uid)
        m.update_soul_value(uid, "lv", 40)
        m.update_soul_value(uid, "star", 9)
        after = m.get_soul_info(uid)
        report["hltest"] = {"before": str(before)[:300], "after": str(after)[:300]}
    except Exception as e:
        report["hltest"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_solution_look(report):
    try:
        p = _g().player1
        out = {}
        for fn in ("hunling_logic_req_save_solution", "hunling_logic_req_batch_save_solution",
                   "hunling_logic_req_remove_solution", "hunling_logic_choose_hunling"):
            f = getattr(p, fn, None)
            try:
                co = getattr(f, "__code__", None)
                out[fn] = list(co.co_varnames[:co.co_argcount]) if co is not None else str(type(f))
            except Exception as e:
                out[fn] = "err " + type(e).__name__
        m = sys.modules.get("module_new.hunling.logic.hunling_data")
        try:
            out["empty_solution"] = str(m.get_empty_solution_info())[:400]
        except Exception as e:
            out["empty_solution_err"] = type(e).__name__ + ":" + str(e)[:60]
        d = m.get_all_data()
        out["solution_infos"] = str(d.get("solution_infos"))[:300]
        out["show_list"] = str(d.get("show_list"))[:200]
        report["hlsol"] = out
    except Exception as e:
        report["hlsol"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_sol_try(report):
    try:
        p = _g().player1
        m = sys.modules.get("module_new.hunling.logic.hunling_data")
        base = m.get_empty_solution_info()
        sol = dict(base)
        sol["name"] = "测试方案A"
        try:
            info = dict(base.get("info") or {})
            info["souls"] = ["e5d1caea3cee24942376ee9a"]
            info["soul_dict"] = {"e5d1caea3cee24942376ee9a": 1}
            sol["info"] = info
        except Exception:
            pass
        try:
            p.hunling_logic_req_save_solution("", sol)
            report["hsol"] = "sent save"
        except Exception as e:
            report["hsol"] = "call err " + type(e).__name__ + ":" + str(e)[:80]
    except Exception as e:
        report["hsol"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_sol_update(report):
    try:
        p = _g().player1
        m = sys.modules.get("module_new.hunling.logic.hunling_data")
        d = m.get_all_data()
        souls = d.get("souls") or {}
        cur = None
        for u, rec in souls.items():
            try:
                if rec.get("name") == "针女契灵":
                    cur = u; break
            except Exception:
                continue
        if cur is None and souls:
            cur = list(souls)[0]
        old = "ab0f4d394b8fb24444df4477"
        sinfos = d.get("solution_infos") or {}
        base = None
        if old in sinfos:
            base = sinfos[old]
        if base is None:
            base = m.get_empty_solution_info()
        sol = dict(base)
        sol["name"] = "测试方案A"
        info = dict(sol.get("info") or {})
        info["souls"] = [cur] if cur else []
        info["soul_dict"] = {cur: 1} if cur else {}
        sol["info"] = info
        p.hunling_logic_req_save_solution(old, sol)
        report["hsolupd"] = {"cur": cur, "sent": True, "old": old}
    except Exception as e:
        report["hsolupd"] = type(e).__name__ + ":" + str(e)[:80]


def _hunling_base_names(report):
    try:
        m = sys.modules.get("com.data.cdata.hunling_base")
        d = m.data
        out = []
        for k, v in list(d.items())[:20]:
            try: out.append([str(k), str(v.get("name") or v)[:40]])
            except Exception: out.append([str(k), str(v)[:40]])
        report["hlbase"] = out
    except Exception as e:
        report["hlbase"] = type(e).__name__ + ":" + str(e)[:80]


def _tickstat(report):
    try:
        g = _g(); p = getattr(g, "player1", None)
        report["tickstat"] = {
            "hook": getattr(g, "_LTR_HOOK", None),
            "last": getattr(g, "_LTR_LAST", None),
            "now": time.time(),
            "probe_fn": bool(globals().get("_LTR_PROBE_FN")),
            "args": bool(globals().get("_LTR_PROBE_ARGS")),
            "method": str(getattr(p, "callServerMethod", None))[:80],
        }
    except Exception as e:
        report["tickstat"] = type(e).__name__ + ":" + str(e)[:80]


def _make_more_hunlings(report):
    try:
        import random as _rnd
        p = _g().player1
        hl = getattr(p, "hunling_logic", None)
        if not isinstance(hl, dict):
            report["more_hl"] = "no hunling_logic"; return
        souls = hl.get("souls")
        if not isinstance(souls, dict) or not souls:
            report["more_hl"] = "no souls"; return
        tpl = None
        for u, rec in souls.items():
            if int(rec.get("id", 0)) == 104:
                tpl = dict(rec); break
        if tpl is None:
            tpl = dict(next(iter(souls.values())))
        have_ids = {int(r.get("id", 0)) for r in souls.values()}
        made = []
        for tid in (100, 101, 102, 103, 105, 106, 107):
            if tid in have_ids:
                continue
            uid = "%024x" % _rnd.getrandbits(96)
            s = dict(tpl)
            s["uid"] = uid; s["id"] = tid; s["star"] = 6; s["lv"] = 20
            s["exp"] = 0; s["time"] = int(time.time())
            s["lock"] = False; s["like"] = False; s["useless"] = False
            s["name"] = ""
            souls[uid] = s
            made.append([tid, uid])
        report["more_hl"] = {"made": made, "total_souls": len(souls)}
    except Exception as e:
        report["more_hl"] = type(e).__name__ + ":" + str(e)[:80]


def _make_one_and_bind(report):
    try:
        import random as _rnd
        p = _g().player1
        hl = getattr(p, "hunling_logic", None)
        souls = hl.get("souls") if isinstance(hl, dict) else None
        if not isinstance(souls, dict) or not souls:
            report["mkbind"] = "no souls"; return
        tpl = None
        for u, rec in souls.items():
            if int(rec.get("id", 0)) == 104:
                tpl = dict(rec); break
        if tpl is None:
            tpl = dict(next(iter(souls.values())))
        uid = "%024x" % _rnd.getrandbits(96)
        s = dict(tpl)
        s["uid"] = uid; s["id"] = 105; s["star"] = 6; s["lv"] = 20
        s["exp"] = 0; s["time"] = int(time.time())
        s["lock"] = False; s["like"] = False; s["useless"] = False
        s["name"] = ""
        souls[uid] = s
        yy = hl.get("yys_hunling")
        if not isinstance(yy, dict):
            yy = {}; hl["yys_hunling"] = yy
        yy["15"] = uid
        report["mkbind"] = {"uid": uid, "id": 105, "yys_hunling": str(yy)[:200]}
    except Exception as e:
        report["mkbind"] = type(e).__name__ + ":" + str(e)[:80]


def _head_look(report):
    try:
        p = _g().player1
        out = {}
        for k in ("headIcon", "headSkin", "head_t", "bubble_head_id"):
            try: out[k] = str(getattr(p, k, None))[:300]
            except Exception as e: out[k] = "err " + type(e).__name__
        out["mods_head"] = [m for m in sys.modules if "head" in m.lower()][:30]
        out["p_head_attrs"] = [k for k in dir(p) if "head" in k.lower()][:40]
        report["headlook"] = out
    except Exception as e:
        report["headlook"] = type(e).__name__ + ":" + str(e)[:80]


def _headskin_find(report):
    try:
        m = sys.modules.get("com.data.cdata.head_skin")
        d = m.data if m is not None else None
        out = []
        for k, v in (d.items() if hasattr(d, "items") else []):
            try:
                nm = str(v.get("name"))
            except Exception:
                nm = str(v)[:60]
            if "百鬼" in nm or "百鬼之主" in str(v):
                out.append([str(k), nm])
        report["headskin_infos"] = {"hits": out[:20], "total": len(d) if hasattr(d, "__len__") else None}
    except Exception as e:
        report["headskin_infos"] = type(e).__name__ + ":" + str(e)[:80]


def _set_headskin(report):
    try:
        p = _g().player1
        before = getattr(p, "headSkin", None)
        p.headSkin = 234
        report["setskin"] = {"before": str(before), "after": str(getattr(p, "headSkin", None)), "type": type(getattr(p, "headSkin", None)).__name__}
    except Exception as e:
        report["setskin"] = type(e).__name__ + ":" + str(e)[:80]


def _headskin_name(report):
    try:
        m = sys.modules.get("com.data.cdata.head_skin")
        d = m.data
        out = {}
        for k in ("234", "344", 234, 344):
            try:
                v = d.get(k) or d.get(str(k))
                if v: out[str(k)] = str(v.get("name"))
            except Exception: pass
        report["hsnm"] = out
    except Exception as e:
        report["hsnm"] = type(e).__name__ + ":" + str(e)[:80]


def _headskin_rpc_sig(report):
    try:
        p = _g().player1
        out = {}
        for fn in ("entity_alter_head_id", "equip_clear_head_skin_newinfo", "entity_alter_head_id_cb"):
            f = getattr(p, fn, None)
            try:
                co = getattr(f, "__code__", None)
                out[fn] = list(co.co_varnames[:co.co_argcount]) if co is not None else str(type(f))
            except Exception as e:
                out[fn] = "err " + type(e).__name__
        report["headsig"] = out
    except Exception as e:
        report["headsig"] = type(e).__name__ + ":" + str(e)[:80]


def _headskin_rpc_call(report):
    try:
        p = _g().player1
        before = getattr(p, "headSkin", None)
        p.entity_alter_head_id(234)
        report["hrpc"] = {"before": str(before), "sent": 234, "now": str(getattr(p, "headSkin", None))}
    except Exception as e:
        report["hrpc"] = type(e).__name__ + ":" + str(e)[:80]


def _lineup_sig(report):
    try:
        p = _g().player1
        out = {}
        for fn in ("lineup_assisant_decode_bin_data", "lineup_assisant_logic"):
            f = getattr(p, fn, None)
            try:
                co = getattr(f, "__code__", None)
                out[fn] = list(co.co_varnames[:co.co_argcount]) if co is not None else str(type(f))
            except Exception as e:
                out[fn] = "err " + type(e).__name__
        report["lsig"] = out
    except Exception as e:
        report["lsig"] = type(e).__name__ + ":" + str(e)[:80]


_IBARA_EQUIPS = ["7743205ac802167bd11b208a", "bc0870c1621f3e5979dd0063",
                 "f2867a563dc0ec8befe91af0", "f547cf4d58441d4f5b7b0c56",
                 "ebf2d805bdbed6427591f39a", "279ff2ae797a11ba41e975fa"]


def _find_ibara_hero(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        hits = []
        for k, v in data.items():
            try: nm = str(v.get("name"))
            except Exception: continue
            if "茨木" in nm:
                hits.append([int(k), nm, str(v.get("rarity")), str(v.get("type"))])
        report["ibarafind"] = hits[:20]
    except Exception as e:
        report["ibarafind"] = type(e).__name__ + ":" + str(e)[:80]


def _write_ibara_scheme(report):
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        row = list(_IBARA_EQUIPS)
        label = "茨木·超神"
        if label in nm:
            i = nm.index(label); d[i] = row
        else:
            i = len(d); d.append(row); nm.append(label)
        while len(y) < len(d):
            y.append([])
        y[i] = []
        dl.saveDrawer(0, i, row, label)
        report["ibarascheme"] = [i, label]
    except Exception as e:
        report["ibarascheme"] = type(e).__name__ + ":" + str(e)[:80]


def _ibara_look(report):
    try:
        p = _g().player1
        out = []
        for uid, h in (getattr(p, "heroes", None) or {}).items():
            try: hid = int(getattr(h, "heroId", 0))
            except Exception: continue
            if hid != 265: continue
            d = {}
            for k in ("heroId", "_level", "_star", "_awake", "skillList", "selectSkills", "_equips", "skin"):
                try: d[k] = str(getattr(h, k, None))[:300]
                except Exception: pass
            try:
                tpl = h.getHeroTemplate()
                d["tpl_skill"] = str(tpl.get("skill"))[:200] if hasattr(tpl, "get") else str(tpl)[:200]
                d["tpl_name"] = str(tpl.get("name")) if hasattr(tpl, "get") else ""
            except Exception as e:
                d["tpl_err"] = type(e).__name__
            out.append([uid, d])
        report["ibaralook"] = out
    except Exception as e:
        report["ibaralook"] = type(e).__name__ + ":" + str(e)[:80]


def _skill_look(report):
    try:
        out = {}
        for mn in ("com.data.cdata.skill", "com.data.cdata.skill_base", "com.data.cdata.hero_skill"):
            m = sys.modules.get(mn)
            if m is None: continue
            d = getattr(m, "data", None)
            if hasattr(d, "get"):
                for k in (2651, 2652, 2653, "2651", "2652", "2653"):
                    try:
                        v = d.get(k)
                        if v: out[mn + ":" + str(k)] = {kk: str(vv)[:200] for kk, vv in list(v.items())[:25]} if hasattr(v, "items") else str(v)[:300]
                    except Exception: pass
        report["skilllook"] = out
    except Exception as e:
        report["skilllook"] = type(e).__name__ + ":" + str(e)[:80]


def _find_skill2653(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            try:
                dd = getattr(m, "__dict__", None)
                if not isinstance(dd, dict): continue
                for k, v in list(dd.items())[:300]:
                    s2 = None
                    try: s2 = str(v)[:200]
                    except Exception: continue
                    if "迁怒" in s2:
                        hits.append([mn, k, s2[:120]]); break
            except Exception: continue
            if len(hits) > 30: break
        report["sk2653"] = hits[:30]
    except Exception as e:
        report["sk2653"] = type(e).__name__ + ":" + str(e)[:80]


_SUSA_EQUIPS = ["34967e9ed988819dc62a5c9c", "1dfe9183f83a16039769c8dd",
               "6198d7487d5f4d3ee9d7c9f5", "3aae4d93b432d59f5985e506",
               "7988c64bed04b9e07e1d7940", "8d08e020887dea40103ac792"]


def _ibara_auto_equip():
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        for h in hs.values():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 265:
                    continue
                eq = getattr(h, "_equips", None)
                if not eq or all(not x for x in eq):
                    h._equips = list(_IBARA_EQUIPS)
            except Exception:
                pass
    except Exception:
        pass


def _find_skill_cfg(report):
    try:
        out = []
        for mn, m in list(sys.modules.items()):
            try:
                dd = getattr(m, "__dict__", None)
                if not isinstance(dd, dict): continue
                for k, v in dd.items():
                    if k.startswith("__"): continue
                    for probe in (v, getattr(v, "data", None)):
                        try:
                            if hasattr(probe, "get") and (probe.get(2653) is not None or probe.get("2653") is not None):
                                out.append([mn, k, str(probe.get(2653) or probe.get("2653"))[:400]])
                                break
                        except Exception:
                            pass
                    if len(out) > 10: break
            except Exception:
                continue
            if len(out) > 10: break
        report["skcfg"] = out[:10]
    except Exception as e:
        report["skcfg"] = type(e).__name__ + ":" + str(e)[:80]


def _force_ibara(report):
    try:
        g = _g()
        try: setattr(g, "_AH_T", 0)
        except Exception: pass
        try: _auto_hero_tick()
        except Exception as e: report["fiberr"] = type(e).__name__ + ":" + str(e)[:60]
        p = getattr(g, "player1", None)
        hs = getattr(p, "heroes", None) or {}
        hit = []
        for u, h in hs.items():
            try:
                if int(getattr(h, "heroId", 0) or 0) == 265:
                    hit.append([u, str(getattr(h, "_equips", None))[:200]])
            except Exception: pass
        report["forceibara"] = {"n": len(hs), "hit": hit}
        report["skillmods"] = [m for m in sys.modules if "skill" in m.lower()][:60]
    except Exception as e:
        report["forceibara"] = type(e).__name__ + ":" + str(e)[:80]


def _ibara_deep(report):
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        out = {}
        for uid, h in hs.items():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 265: continue
            except Exception:
                continue
            keys = [k for k in dir(h) if ("awake" in k.lower() or "skill" in k.lower() or "buff" in k.lower() or "power" in k.lower())]
            d = {}
            for k in keys:
                try: d[k] = str(getattr(h, k, None))[:200]
                except Exception: pass
            try:
                tpl = h.getHeroTemplate()
                d["tpl_keys"] = [kk for kk in tpl.keys()][:60] if hasattr(tpl, "keys") else str(tpl)[:200]
                d["tpl_awake_skill"] = str(tpl.get("awake_skill") or tpl.get("skill_awake") or "")[:200] if hasattr(tpl, "get") else ""
            except Exception as e:
                d["tpl_err"] = type(e).__name__
            out[uid] = d
        report["ibaradeep"] = out
        report["bmods"] = [m for m in sys.modules if "battle" in m.lower()][:40]
    except Exception as e:
        report["ibaradeep"] = type(e).__name__ + ":" + str(e)[:80]


def _ibara_tpl(report):
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        out = {}
        for hid_want in (265, 556):
            for uid, h in hs.items():
                try:
                    if int(getattr(h, "heroId", 0) or 0) != hid_want: continue
                except Exception:
                    continue
                tpl = h.getHeroTemplate()
                d = {}
                for k in ("awakeSkill", "skill", "awakeAttr", "awakeCost", "awakeIncBaseSpeed", "baseSpeed", "name", "awakeIncHpDelta", "awakeIncDefenseDelta"):
                    try: d[k] = str(tpl.get(k))[:200]
                    except Exception: pass
                try: d["awake_attr_m"] = str(h.getAwakeBattleAttr())[:300]
                except Exception as e: d["awake_attr_m"] = type(e).__name__
                out[str(hid_want)] = d
                break
        report["tpl"] = out
    except Exception as e:
        report["tpl"] = type(e).__name__ + ":" + str(e)[:80]


def _find_2653_mods(report):
    try:
        mods = [m for m in sys.modules if "battleengine" in m.lower()]
        out = {"n": len(mods), "names": mods[:30], "hits": []}
        for mn in mods:
            m = sys.modules.get(mn)
            try:
                dd = getattr(m, "__dict__", None)
                if not isinstance(dd, dict): continue
                for k, v in dd.items():
                    if k.startswith("__"): continue
                    sv = None
                    try: sv = str(v)[:4000]
                    except Exception: continue
                    if "迁怒" in sv or "2653" in sv:
                        out["hits"].append([mn, k, sv[:200]])
                        break
            except Exception: continue
        report["m2653"] = out
    except Exception as e:
        report["m2653"] = type(e).__name__ + ":" + str(e)[:80]


def _skillcomp_list(report):
    try:
        report["skillcomps"] = [m for m in sys.modules if "SkillComp" in m][:60]
        report["has2653"] = [m for m in sys.modules if "2653" in m][:20]
        report["has2651"] = [m for m in sys.modules if "2651" in m][:10]
    except Exception as e:
        report["skillcomps"] = type(e).__name__ + ":" + str(e)[:80]


def _skillai_look(report):
    try:
        out = {}
        m = sys.modules.get("battleengine.SkillAi_config")
        if m is None:
            out["m"] = "missing"
        else:
            dd = getattr(m, "__dict__", {}) or {}
            keys = [k for k in dd if not k.startswith("__")][:80]
            out["keys"] = keys
            for k in keys:
                v = dd[k]
                try:
                    if hasattr(v, "get") and (v.get(2653) is not None or v.get("2653") is not None or v.get(2651) is not None):
                        out["found_" + k] = str(v.get(2653) or v.get("2653") or "")[:500]
                except Exception: pass
        report["skai"] = out
    except Exception as e:
        report["skai"] = type(e).__name__ + ":" + str(e)[:80]


def _sk2653_src(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2653")
        out = {}
        f = getattr(m, "__file__", None)
        out["file"] = str(f)[:200]
        try:
            src = open(f, encoding="utf-8").read()
            out["src"] = src[:4000]
        except Exception as e:
            out["src_err"] = type(e).__name__ + ":" + str(e)[:60]
        report["sk2653src"] = out
    except Exception as e:
        report["sk2653src"] = type(e).__name__ + ":" + str(e)[:80]


def _sk2653_code(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2653")
        cls = getattr(m, "SkillComp_2653", None)
        out = {"cls": str(cls)}
        names = [x for x in dir(cls) if not x.startswith("__")]
        out["methods"] = names[:60]
        for n in names:
            try:
                f = getattr(cls, n)
                co = getattr(f, "__code__", None)
                if co is None: continue
                out[n] = {"consts": [str(c)[:80] for c in co.co_consts][:25], "names": list(co.co_names)[:25]}
            except Exception: pass
        report["sk2653code"] = out
    except Exception as e:
        report["sk2653code"] = type(e).__name__ + ":" + str(e)[:80]


def _find_kill_target_attr(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if "battleengine" not in mn.lower(): continue
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in dd.items():
                if "kill_target" in k.lower() or "skill2653" in k.lower():
                    hits.append([mn, k, str(v)[:200]])
        report["kta"] = hits[:30]
        # inspect class attr on SkillComp_2653
        m = sys.modules.get("battleengine.skill.SkillComp_2653")
        cls = getattr(m, "SkillComp_2653", None)
        out = {}
        if cls is not None:
            for k in ("skill2653_kill_target", "skill2653_target"):
                if hasattr(cls, k):
                    out[k] = str(getattr(cls, k))[:200]
        report["kta_cls"] = out
    except Exception as e:
        report["kta"] = type(e).__name__ + ":" + str(e)[:80]


def _dis_2653(report):
    try:
        import io, dis
        m = sys.modules.get("battleengine.skill.SkillComp_2653")
        cls = getattr(m, "SkillComp_2653", None)
        buf = io.StringIO()
        try:
            dis.dis(cls.OnCastHit, file=buf)
        except Exception as e:
            buf.write("dis err " + type(e).__name__ + " " + str(e)[:80])
        report["dis2653"] = buf.getvalue()[:3500]
    except Exception as e:
        report["dis2653"] = type(e).__name__ + ":" + str(e)[:80]


def _names_2651_53(report):
    try:
        mods = [m for m in sys.modules if "skill" in m.lower() and "battleengine" not in m.lower()]
        out = {"mods": mods[:40]}
        # find dicts keyed by 2651/2652/2653 anywhere in cdata modules
        found = []
        for mn in mods:
            m = sys.modules.get(mn)
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in dd.items():
                if k.startswith("__"): continue
                for obj in (v, getattr(v, "data", None)):
                    try:
                        if hasattr(obj, "get"):
                            r = obj.get(2653) or obj.get("2653")
                            if r is not None:
                                found.append([mn, k, str(r)[:300]])
                                break
                    except Exception: pass
        out["found"] = found[:10]
        report["nm2653"] = out
    except Exception as e:
        report["nm2653"] = type(e).__name__ + ":" + str(e)[:80]


def _tips_2651_53(report):
    try:
        m = sys.modules.get("module.ghosts.SkillDescLogic")
        out = {}
        d = getattr(m, "DATA_SKILL_TIPS", None)
        for k in (2651, 2652, 2653, "2651", "2652", "2653"):
            try:
                v = d.get(k) if hasattr(d, "get") else None
                if v: out[str(k)] = str(v)[:300]
            except Exception: pass
        report["tips"] = out
        try:
            __import__("battleengine.skill.SkillComp_2652")
            report["imp2652"] = "ok"
        except Exception as e:
            report["imp2652"] = type(e).__name__ + ":" + str(e)[:80]
    except Exception as e:
        report["tips"] = type(e).__name__ + ":" + str(e)[:80]


def _tips2(report):
    try:
        m = sys.modules.get("module.ghosts.SkillDescLogic")
        d = getattr(m, "DATA_SKILL_TIPS", None)
        out = {"type": type(d).__name__}
        try: out["len"] = len(d)
        except Exception: pass
        comp = []
        try:
            items = d.items() if hasattr(d, "items") else enumerate(d)
            for k, v in items:
                sv = str(v)
                if "2651" in sv or "2652" in sv or "2653" in sv:
                    comp.append([str(k), sv[:200]])
        except Exception as e:
            out["iter_err"] = type(e).__name__
        out["hits"] = comp[:10]
        report["tips2"] = out
    except Exception as e:
        report["tips2"] = type(e).__name__ + ":" + str(e)[:80]


def _skillmod_look(report):
    try:
        m = sys.modules.get("com.data.cdata.skill")
        out = {"attrs": [k for k in dir(m) if not k.startswith("__")][:60]}
        for k in ("data", "skillData", "SKILL", "skill_dict", "skillDict", "DICT"):
            try:
                v = getattr(m, k, None)
                if v is None: continue
                out[k + "_type"] = type(v).__name__
                for kk in (2651, 2652, 2653, "2651", "2652", "2653"):
                    try:
                        r = v.get(kk)
                        if r is not None:
                            out.setdefault("rows", {})[str(kk)] = str(r)[:300]
                    except Exception: pass
            except Exception: pass
        report["skillmod"] = out
    except Exception as e:
        report["skillmod"] = type(e).__name__ + ":" + str(e)[:80]


def _skilldata_rows(report):
    try:
        m = sys.modules.get("com.data.cdata.skill")
        out = {}
        for k in (2651, 2652, 2653):
            try:
                r = m.getSkillData(k)
                out[str(k)] = str(r)[:400] if r is not None else None
            except Exception as e:
                out[str(k)] = "err " + type(e).__name__
            try:
                out[str(k) + "_aw"] = m.isAwakenSkill(k)
            except Exception:
                pass
        report["sdrows"] = out
    except Exception as e:
        report["sdrows"] = type(e).__name__ + ":" + str(e)[:80]


def _awakening_look(report):
    try:
        m = sys.modules.get("com.data.cdata.skill")
        out = {}
        for fn in ("isAwakenSkill", "getSkillData"):
            f = getattr(m, fn, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[fn] = {"consts": [str(c)[:60] for c in co.co_consts][:20], "names": list(co.co_names)[:20]}
        report["awlk"] = out
        try:
            report["awset"] = str(getattr(m, "_awakenSkillSet", None))[:400]
        except Exception as e:
            report["awset"] = type(e).__name__
    except Exception as e:
        report["awlk"] = type(e).__name__ + ":" + str(e)[:80]


def _getsd_sig(report):
    try:
        m = sys.modules.get("com.data.cdata.skill")
        f = m.getSkillData
        co = f.__code__
        out = {"vars": list(co.co_varnames[:co.co_argcount]), "doc": str(getattr(f, "__doc__", None))[:200]}
        for args in ((2652, None), (2652, 5)):
            try:
                r = f(*args)
                out["r" + str(len(args))] = str(r)[:400]
            except Exception as e:
                out["r" + str(len(args))] = type(e).__name__ + ":" + str(e)[:60]
        report["getsd"] = out
    except Exception as e:
        report["getsd"] = type(e).__name__ + ":" + str(e)[:80]


def _getsd_call(report):
    try:
        m = sys.modules.get("com.data.cdata.skill")
        out = {}
        for sid in (2651, 2652, 2653):
            for aw in (True, False):
                try:
                    r = m.getSkillData(sid, 5, aw, False)
                    out["%s_%s" % (sid, aw)] = str(r)[:300]
                except Exception as e:
                    out["%s_%s" % (sid, aw)] = type(e).__name__ + ":" + str(e)[:60]
        report["getsd2"] = out
    except Exception as e:
        report["getsd2"] = type(e).__name__ + ":" + str(e)[:80]


def _fix_ibara_skills(report):
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        out = []
        for uid, h in hs.items():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 265: continue
                h.skillList = [[2651, 5], [2653, 5], [2652, 5]]
                h.selectSkills = [2651, 2653]
                out.append([uid, str(h.skillList), str(h.selectSkills)])
            except Exception as e:
                out.append(["err", type(e).__name__])
        report["fixib"] = out
    except Exception as e:
        report["fixib"] = type(e).__name__ + ":" + str(e)[:80]


def _sk2652_code(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2652")
        cls = getattr(m, "SkillComp_2652", None)
        out = {"cls": str(cls), "methods": [x for x in dir(cls) if not x.startswith("__")][:60]}
        for n in out["methods"]:
            try:
                f = getattr(cls, n)
                co = getattr(f, "__code__", None)
                if co is None: continue
                if n in ("OnCastHit", "EventCastHit", "OnCastStart", "EventCastStart", "OnCastEnd", "EventCastEnd", "OnSkillEnd", "EventSkillEnd", "Reset"):
                    out[n] = {"consts": [str(c)[:80] for c in co.co_consts][:25], "names": list(co.co_names)[:25]}
            except Exception: pass
        report["sk2652code"] = out
    except Exception as e:
        report["sk2652code"] = type(e).__name__ + ":" + str(e)[:80]


def _sk2652_kw(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2652")
        cls = getattr(m, "SkillComp_2652", None)
        out = {}
        for n in dir(cls):
            if n.startswith("__"): continue
            ln = n.lower()
            if not any(w in ln for w in ("kill", "nuhuo", "die", "dead", "hp", "overflow", "spill", "yichu", "energy")): continue
            try:
                f = getattr(cls, n)
                co = getattr(f, "__code__", None)
                if co is None: continue
                out[n] = {"consts": [str(c)[:80] for c in co.co_consts][:20], "names": list(co.co_names)[:20]}
            except Exception: pass
        report["kw2652"] = out
    except Exception as e:
        report["kw2652"] = type(e).__name__ + ":" + str(e)[:80]


def _sk2652_own(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2652")
        cls = getattr(m, "SkillComp_2652", None)
        out = {}
        for n, v in list(cls.__dict__.items()):
            if n.startswith("__"): continue
            co = getattr(v, "__code__", None)
            if co is None: continue
            out[n] = {"consts": [str(c)[:60] for c in co.co_consts][:20], "names": list(co.co_names)[:25]}
        report["own2652"] = out
    except Exception as e:
        report["own2652"] = type(e).__name__ + ":" + str(e)[:80]


def _hook_onkill(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2652")
        cls = getattr(m, "SkillComp_2652", None)
        if getattr(cls.onKill2652, "__name__", "") == "_wrapped_onkill":
            report["onkill"] = "already"; return
        orig = cls.onKill2652
        def _wrapped_onkill(self, *a, **k):
            try:
                path = os.path.join(_SUPDIR or "", "onkill.log")
                with open(path, "a", encoding="utf-8") as fh:
                    ent = getattr(self, "entity", None)
                    fh.write("onKill2652 self=%s ent=%s a=%s k=%s\n" % (str(ent)[:120], str(ent)[:60], str(a)[:200], str(k)[:200]))
                    for name in ("lifeState", "entityType", "targetHpChange", "dmgOverflow"):
                        try: fh.write("   %s=%s\n" % (name, str(getattr(self, name, None))[:80]))
                        except Exception: pass
            except Exception:
                pass
            return orig(self, *a, **k)
        _wrapped_onkill.__name__ = "_wrapped_onkill"
        cls.onKill2652 = _wrapped_onkill
        report["onkill"] = "hooked"
    except Exception as e:
        report["onkill"] = type(e).__name__ + ":" + str(e)[:80]


def _check_onkill_hook(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2652")
        cls = getattr(m, "SkillComp_2652", None)
        report["onkillchk"] = {
            "name": getattr(getattr(cls, "onKill2652", None), "__name__", None),
            "cls_id": id(cls),
            "mod_file": str(getattr(m, "__file__", ""))[-80:],
        }
    except Exception as e:
        report["onkillchk"] = type(e).__name__ + ":" + str(e)[:80]


def _find_onkill_caller(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if "battleengine" not in mn.lower(): continue
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in dd.items():
                if k.startswith("__"): continue
                try: sv = str(v)[:800]
                except Exception: continue
                if "onKill" in sv:
                    hits.append([mn, k, sv[:150]])
            if len(hits) > 30: break
        report["onkillcaller"] = hits[:30]
        report["bmods_now"] = [x for x in sys.modules if "battleengine" in x][:5]
    except Exception as e:
        report["onkillcaller"] = type(e).__name__ + ":" + str(e)[:80]


def _ensure_onkill_hook():
    try:
        if "battleengine" in sys.modules:
            try:
                import importlib
                importlib.import_module("battleengine.skill.SkillComp_2652")
            except Exception:
                pass
        m = sys.modules.get("battleengine.skill.SkillComp_2652")
        if m is None: return
        cls = getattr(m, "SkillComp_2652", None)
        if cls is None: return
        if getattr(getattr(cls, "onKill2652", None), "__name__", "") == "_wrapped_onkill":
            return
        orig = cls.onKill2652
        def _wrapped_onkill(self, *a, **k):
            try:
                path = os.path.join(_SUPDIR or "", "onkill.log")
                with open(path, "a", encoding="utf-8") as fh:
                    fh.write("onKill2652 called a=%s k=%s\n" % (str(a)[:200], str(k)[:200]))
            except Exception:
                pass
            return orig(self, *a, **k)
        _wrapped_onkill.__name__ = "_wrapped_onkill"
        cls.onKill2652 = _wrapped_onkill
    except Exception:
        pass


def _ibara_skill_order_tick():
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        want = [[2651, 5], [2653, 5], [2652, 5]]
        for h in hs.values():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 265: continue
                if list(getattr(h, "skillList", None) or []) != want:
                    h.skillList = [list(x) for x in want]
                    h.selectSkills = [2651, 2653]
            except Exception:
                pass
    except Exception:
        pass


def _kill_methods_all(report):
    try:
        out = {}
        for sid in (2651, 2652, 2653):
            m = sys.modules.get("battleengine.skill.SkillComp_%d" % sid)
            cls = getattr(m, "SkillComp_%d" % sid, None) if m else None
            if cls is None:
                out[sid] = "no class"; continue
            ms = [n for n in cls.__dict__ if "kill" in n.lower() or "overflow" in n.lower()]
            out[sid] = ms
            for n in ms:
                co = getattr(cls.__dict__[n], "__code__", None)
                if co is not None:
                    out["%d_%s" % (sid, n)] = {"consts": [str(c)[:50] for c in co.co_consts][:12], "names": list(co.co_names)[:18]}
        report["killm"] = out
    except Exception as e:
        report["killm"] = type(e).__name__ + ":" + str(e)[:80]


def _ensure_oncalc_hook():
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2651")
        if m is None: return
        cls = getattr(m, "SkillComp_2651", None)
        if cls is None: return
        if getattr(getattr(cls, "OnCalcSkill", None), "__name__", "") == "_wrapped_oncalc":
            return
        orig = cls.OnCalcSkill
        def _wrapped_oncalc(self, *a, **k):
            try:
                path = os.path.join(_SUPDIR or "", "oncalc.log")
                with open(path, "a", encoding="utf-8") as fh:
                    fh.write("OnCalcSkill a=%s k=%s\n" % (str(a)[:200], str(k)[:200]))
            except Exception:
                pass
            return orig(self, *a, **k)
        _wrapped_oncalc.__name__ = "_wrapped_oncalc"
        cls.OnCalcSkill = _wrapped_oncalc
    except Exception:
        pass


def _find_huangchuan(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        hits = []
        for k, v in data.items():
            try: nm = str(v.get("name"))
            except Exception: continue
            if "荒川" in nm:
                hits.append([int(k), nm, str(v.get("rarity")), str(v.get("type"))])
        report["hcfind"] = hits[:20]
    except Exception as e:
        report["hcfind"] = type(e).__name__ + ":" + str(e)[:80]


def _find_susanoo(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        hits = []
        for k, v in data.items():
            try: nm = str(v.get("name"))
            except Exception: continue
            if "须佐" in nm:
                hits.append([int(k), nm, str(v.get("rarity")), str(v.get("type"))])
        report["susafind"] = hits[:20]
    except Exception as e:
        report["susafind"] = type(e).__name__ + ":" + str(e)[:80]


def _write_susa_scheme(report):
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        row = list(_SUSA_EQUIPS)
        label = "须佐·超神"
        if label in nm:
            i = nm.index(label); d[i] = row
        else:
            i = len(d); d.append(row); nm.append(label)
        while len(y) < len(d):
            y.append([])
        y[i] = []
        dl.saveDrawer(0, i, row, label)
        report["susascheme"] = [i, label]
    except Exception as e:
        report["susascheme"] = type(e).__name__ + ":" + str(e)[:80]


def _delete_forged(report):
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        ah = getattr(p, "allHeroes", None)
        removed = []
        for uid in list(hs.keys()):
            try:
                h = hs[uid]
                hid = int(getattr(h, "heroId", 0) or 0)
            except Exception:
                continue
            if hid == 389:
                hs.pop(uid, None)
                removed.append([uid, hid])
        for uid in ("5c81b03a0e6bf15cd6efccf7", "a55017b119288bff85fb7c51"):
            if uid in hs:
                removed.append([uid, int(getattr(hs[uid], "heroId", 0) or 0)])
                hs.pop(uid, None)
        try:
            if isinstance(ah, dict):
                for uid in list(ah.keys()):
                    if uid in hs:
                        continue
                    if int(getattr(ah[uid], "heroId", 0) or 0) == 389:
                        ah.pop(uid, None); removed.append([uid, 389])
        except Exception:
            pass
        report["delforged"] = removed
    except Exception as e:
        report["delforged"] = type(e).__name__ + ":" + str(e)[:80]


def _susa_auto_equip():
    try:
        p = _g().player1
        for h in (getattr(p, "heroes", None) or {}).values():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 389: continue
                eq = getattr(h, "_equips", None)
                if not eq or all(not x for x in eq):
                    h._equips = list(_SUSA_EQUIPS)
            except Exception:
                pass
    except Exception:
        pass


def _susa_add_debug(report):
    try:
        import traceback
        from collections import Counter
        g = _g(); p = g.player1
        hs = getattr(p, "heroes", None) or {}
        cnt = Counter()
        for u, h in hs.items():
            try: cnt[int(getattr(h, "heroId", 0))] += 1
            except Exception: pass
        spare = sum(v - 1 for v in cnt.values() if v > 1)
        out = {"n": len(hs), "spare": spare}
        hd = sys.modules.get("com.HeroData"); cls = getattr(hd, "HeroData", None)
        uid = "d2c9a17f4e5b8630c1f7a2e4"
        try:
            obj = cls({"heroUid": uid, "heroId": 389}, p)
            obj._level = 40; obj._star = 6; obj._awake = 1
            try:
                tpl = obj.getHeroTemplate()
                sks = tpl.get("skill")
                ids = [int(x) for x in sks if x]
                obj.skillList = [[x, 5] for x in ids]
                obj.selectSkills = ids
            except Exception:
                pass
            hs[uid] = obj
            try:
                ah = getattr(p, "allHeroes", None)
                if isinstance(ah, dict): ah[uid] = obj
            except Exception: pass
            out["added"] = True
        except Exception:
            out["added"] = traceback.format_exc()[-500:]
        report["susadebug"] = out
    except Exception:
        report["susadebug"] = traceback.format_exc()[-300:] if 'traceback' in dir() else "err"


def _dedupe_389(report):
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        keep = "c4fbe09776afb17e4ba52b58"
        rm = []
        for uid, h in list(hs.items()):
            try: hid = int(getattr(h, "heroId", 0) or 0)
            except Exception: continue
            if hid == 389 and uid != keep:
                hs.pop(uid, None); rm.append(uid)
        report["dedupe389"] = {"kept": keep if keep in hs else None, "removed": rm, "left": [u for u, h in hs.items() if int(getattr(h, "heroId", 0) or 0) == 389]}
    except Exception as e:
        report["dedupe389"] = type(e).__name__ + ":" + str(e)[:80]


def _team5_look(report):
    try:
        names = ["石长姬", "季", "笼梦祸津神", "因幡辉夜姬", "不见岳"]
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        found = {}
        for k, v in data.items():
            try: nm = str(v.get("name"))
            except Exception: continue
            if nm in names and str(v.get("type")) == "2":
                ent = found.setdefault(nm, [])
                if len(ent) < 4:
                    ent.append([int(k), str(v.get("rarity"))])
        out = {"found": found}
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        have = set()
        for h in hs.values():
            try: have.add(int(getattr(h, "heroId", 0) or 0))
            except Exception: pass
        out["have"] = {n: [i[0] for i in ids if i[0] in have] for n, ids in found.items()}
        # template stat keys for first id each
        stats = {}
        for nm, ids in found.items():
            if not ids: continue
            try:
                h0 = hd.HeroData({"heroUid": "%024x" % 1, "heroId": ids[0][0]}, p)
                tpl = h0.getHeroTemplate()
                d = {}
                for kk in tpl.keys():
                    if any(w in kk.lower() for w in ("atk", "speed", "crit", "hp", "defense")):
                        d[kk] = str(tpl.get(kk))[:40]
                stats[nm] = d
            except Exception as e:
                stats[nm] = "err " + type(e).__name__
        out["stats"] = stats
        report["team5"] = out
    except Exception as e:
        report["team5"] = type(e).__name__ + ":" + str(e)[:80]


def _team5_atk(report):
    try:
        p = _g().player1
        hd = sys.modules.get("com.HeroData")
        out = {}
        for hid, nm in ((608, "石长姬"), (392, "季"), (372, "因幡辉夜姬"), (612, "笼梦祸津神"), (379, "不见岳")):
            h0 = hd.HeroData({"heroUid": "%024x" % 2, "heroId": hid}, p)
            tpl = h0.getHeroTemplate()
            d = {}
            for kk in tpl.keys():
                if "attack" in kk.lower() or "star" in kk.lower() or kk == "baseCritPower" or "baseCritRate" in kk:
                    d[kk] = str(tpl.get(kk))[:30]
            out[str(hid)] = d
        report["team5atk"] = out
    except Exception as e:
        report["team5atk"] = type(e).__name__ + ":" + str(e)[:80]


def _attr_peek(report):
    try:
        p = _g().player1
        hd = sys.modules.get("com.HeroData")
        out = {}
        for hid in (608, 392, 372, 612, 379):
            h0 = hd.HeroData({"heroUid": "%024x" % 3, "heroId": hid}, p)
            try:
                h0._level = 40; h0._star = 6; h0._awake = 1
            except Exception:
                pass
            o = h0.getAwakeBattleAttr()
            d = {}
            for x in ("attack", "baseAttack", "baseSpeed", "baseCritRate", "baseCritPower", "defense", "maxHp", "hp"):
                try: d[x] = getattr(o, x)
                except Exception: pass
            out[str(hid)] = d
        report["attrpeek"] = out
    except Exception as e:
        report["attrpeek"] = type(e).__name__ + ":" + str(e)[:80]


def _set_yys_fire_hunling(report):
    try:
        p = _g().player1
        m = sys.modules.get("module_new.hunling.logic.hunling_data")
        d = m.get_all_data()
        souls = d.get("souls") or {}
        fire = None
        for u, rec in souls.items():
            try:
                if int(rec.get("id", 0)) == 101:
                    fire = u; break
            except Exception: continue
        out = {"fire": fire}
        if fire:
            yy = d.get("yys_hunling")
            if not isinstance(yy, dict):
                yy = {}; d["yys_hunling"] = yy
            yy["15"] = fire
            out["yys_hunling"] = str(yy)[:200]
        report["firehun"] = out
    except Exception as e:
        report["firehun"] = type(e).__name__ + ":" + str(e)[:80]


def _drop_created(report):
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        rm = []
        for uid, h in list(hs.items()):
            try: hid = int(getattr(h, "heroId", 0) or 0)
            except Exception: continue
            if hid in (389, 608, 392, 372, 612):
                hs.pop(uid, None); rm.append([uid, hid])
        report["dropcreated"] = rm
    except Exception as e:
        report["dropcreated"] = type(e).__name__ + ":" + str(e)[:80]


def _sim_server_restore(report):
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        hd = sys.modules.get("com.HeroData"); cls = getattr(hd, "HeroData", None)
        uids = ["790589670c49071451a9e933", "2f4a6923ddbea72f71311613",
                "f72011c3e6bc18e737d683fe", "e915ef05d744bce8b6cad2c4",
                "1d5d969fb473ef810fa6526c"]
        done = []
        for u in uids:
            if u in hs:
                try:
                    hs[u] = cls({"heroUid": u, "heroId": 232}, p)
                    done.append(u)
                except Exception as e:
                    done.append("err:" + type(e).__name__)
        report["simrestore"] = done
    except Exception as e:
        report["simrestore"] = type(e).__name__ + ":" + str(e)[:80]


def _find_geye(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        hits = []
        for k, v in data.items():
            try: nm = str(v.get("name"))
            except Exception: continue
            if "葛叶" in nm:
                hits.append([int(k), nm, str(v.get("rarity")), str(v.get("type"))])
        report["geyefind"] = hits[:20]
        p = _g().player1
        have = []
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) in [x[0] for x in hits]:
                    have.append([u, int(h.heroId), str(getattr(h, "_level", "")), str(getattr(h, "_star", "")), str(getattr(h, "_awake", ""))])
            except Exception: pass
        report["geyehave"] = have
    except Exception as e:
        report["geyefind"] = type(e).__name__ + ":" + str(e)[:80]


_GEYE_EQUIPS = ["108f51780c69c5c3331553f2", "17a7803f17de6d92a41711ac",
                "8fa881a3c54147c53e380bf8", "54028f07ad06586890bbc80f",
                "9ba0722a90e6da6bd7926296", "5f5783eefa5687d6d321a036"]


def _geye_auto_equip():
    try:
        p = _g().player1
        for h in (getattr(p, "heroes", None) or {}).values():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 597: continue
                eq = getattr(h, "_equips", None)
                if not eq or all(not x for x in eq):
                    h._equips = list(_GEYE_EQUIPS)
            except Exception:
                pass
    except Exception:
        pass


def _write_geye_scheme(report):
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        row = list(_GEYE_EQUIPS)
        label = "葛叶·超神"
        if label in nm:
            i = nm.index(label); d[i] = row
        else:
            i = len(d); d.append(row); nm.append(label)
        while len(y) < len(d):
            y.append([])
        y[i] = []
        dl.saveDrawer(0, i, row, label)
        report["geyescheme"] = [i, label]
    except Exception as e:
        report["geyescheme"] = type(e).__name__ + ":" + str(e)[:80]


def _find_yecha(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        hits = []
        for k, v in data.items():
            try: nm = str(v.get("name"))
            except Exception: continue
            if "夜叉" in nm:
                hits.append([int(k), nm, str(v.get("rarity")), str(v.get("type")), str(v.get("skill"))[:80]])
        report["yechafind"] = hits[:20]
        p = _g().player1
        have = []
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) in [x[0] for x in hits]:
                    have.append([u, int(h.heroId), str(getattr(h, "_level", "")), str(getattr(h, "_star", "")), str(getattr(h, "_awake", ""))])
            except Exception: pass
        report["yechahave"] = have
    except Exception as e:
        report["yechafind"] = type(e).__name__ + ":" + str(e)[:80]


def _yecha_skill_look(report):
    try:
        import importlib
        mods = {}
        for mname in ("battleengine.skill.SkillComp_2761", "battleengine.skill.SkillComp_2763", "battleengine.skill.SkillComp_2762"):
            try:
                m = importlib.import_module(mname)
            except Exception as e:
                mods[mname] = "import err " + type(e).__name__
                continue
            cls = getattr(m, mname.rsplit(".", 1)[1], None)
            d = {"cls": str(cls)}
            if cls is not None:
                d["methods"] = [x for x in dir(cls) if not x.startswith("__")][:60]
                own = []
                dc = getattr(cls, "__dict__", {})
                for n, v in dc.items():
                    if n.startswith("__"): continue
                    co = getattr(v, "__code__", None)
                    if co is None: continue
                    own.append([n, [str(c)[:60] for c in co.co_consts][:25], list(co.co_names)[:25]])
                d["own"] = own[:20]
            mods[mname] = d
        report["yechaskill"] = mods
    except Exception as e:
        report["yechaskill"] = type(e).__name__ + ":" + str(e)[:80]


def _yecha_random_info(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2763")
        if m is None:
            report["yrnd"] = "no module"; return
        out = {"random": repr(getattr(m, "random", None))[:200], "type": type(getattr(m, "random", None)).__name__}
        cls = getattr(m, "SkillComp_2763", None)
        for fn in ("OnBulletHit", "Impact"):
            f = getattr(cls, fn, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[fn + "_consts"] = [repr(c)[:60] for c in co.co_consts]
                out[fn + "_names"] = list(co.co_names)
        report["yrnd"] = out
    except Exception as e:
        report["yrnd"] = type(e).__name__ + ":" + str(e)[:80]


def _dis_yecha(report):
    try:
        import io, dis
        m = sys.modules.get("battleengine.skill.SkillComp_2763")
        out = {"has_random": "random" in getattr(m, "__dict__", {}),
               "dir_random": [k for k in dir(m) if "random" in k.lower()][:20]}
        cls = getattr(m, "SkillComp_2763", None)
        buf = io.StringIO()
        try:
            dis.dis(cls.OnBulletHit, file=buf)
        except Exception as e:
            buf.write("diserr " + type(e).__name__)
        out["dis"] = buf.getvalue()[:3000]
        report["disy"] = out
    except Exception as e:
        report["disy"] = type(e).__name__ + ":" + str(e)[:80]


def _yrnd_src(report):
    try:
        out = {}
        for mn in ("battleengine.skill.SkillComp_2763", "battleengine.skill.SkillComp", "battleengine.skill"):
            m = sys.modules.get(mn)
            if m is None:
                out[mn] = "missing"; continue
            hits = {}
            for k, v in list(getattr(m, "__dict__", {}).items()):
                if "random" in k.lower():
                    hits[k] = [type(v).__name__, str(v)[:100]]
            out[mn] = hits
        report["yrndsrc"] = out
    except Exception as e:
        report["yrndsrc"] = type(e).__name__ + ":" + str(e)[:80]


def _yrnd_src2(report):
    try:
        import builtins
        out = {"builtin_random": hasattr(builtins, "random"), "builtin_val": str(getattr(builtins, "random", None))[:120]}
        m = sys.modules.get("battleengine.skill.SkillComp_2763")
        keys = [k for k in getattr(m, "__dict__", {}) if not k.startswith("__")]
        out["modkeys"] = keys[:80]
        try:
            out["mod_rand_keys"] = [k for k in keys if "rand" in k.lower()]
        except Exception: pass
        report["yrndsrc2"] = out
    except Exception as e:
        report["yrndsrc2"] = type(e).__name__ + ":" + str(e)[:80]


def _find_be_random(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if "battleengine" not in mn.lower(): continue
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in dd.items():
                if k.startswith("__"): continue
                if "random" in k.lower():
                    hits.append([mn, k, type(v).__name__, str(v)[:120]])
                try:
                    if isinstance(v, type) and ("random" in dir(v)):
                        hits.append([mn, k + ".random", "attr", str(getattr(v, "random", None))[:120]])
                except Exception: pass
        report["bernd"] = hits[:40]
    except Exception as e:
        report["bernd"] = type(e).__name__ + ":" + str(e)[:80]


def _rp2_look(report):
    try:
        m = sys.modules.get("random_py2")
        out = {"dir": [k for k in dir(m) if not k.startswith("__")][:80]}
        for k in ("random", "randint", "randrange", "random_py2"):
            try: out[k] = str(getattr(m, k, None))[:120]
            except Exception: pass
        report["rp2"] = out
    except Exception as e:
        report["rp2"] = type(e).__name__ + ":" + str(e)[:80]


def _ensure_yecha_hook():
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_2763")
        if m is None: return
        cls = getattr(m, "SkillComp_2763", None)
        if cls is None: return
        rp = sys.modules.get("random_py2")
        if rp is None: return
        for fn in ("OnBulletHit", "Impact"):
            orig = getattr(cls, fn, None)
            if orig is None: continue
            if getattr(orig, "__name__", "") == "_wrapped_yecha":
                # unwrap the old wrapper to get the real original
                real = None
                try:
                    for c in (getattr(orig, "__closure__", None) or ()):
                        v = c.cell_contents
                        if callable(v) and getattr(v, "__name__", "") == fn:
                            real = v; break
                except Exception:
                    pass
                if real is None:
                    continue
                orig = real
            def mk(orig, rp=rp):
                def w(self, *a, **k):
                    saved = {}
                    base = getattr(rp, "random", None)
                    def roll(pass_val, fail_val):
                        try:
                            u = base() if base is not None else 0.0
                            return pass_val if u < 0.9 else fail_val
                        except Exception:
                            return pass_val
                    try:
                        for nm in ("random", "randint", "randrange", "uniform"):
                            if hasattr(rp, nm):
                                saved[nm] = getattr(rp, nm)
                        if "random" in saved:
                            rp.random = lambda: roll(0.0, 0.999)
                        if "randint" in saved:
                            rp.randint = lambda a_, b_: roll(a_, b_)
                        if "randrange" in saved:
                            rp.randrange = lambda a_, b_=None: roll(a_, (b_ if b_ is not None else a_ - 1))
                        if "uniform" in saved:
                            rp.uniform = lambda a_, b_: roll(a_, b_)
                    except Exception:
                        pass
                    try:
                        return orig(self, *a, **k)
                    finally:
                        try:
                            for nm, v in saved.items():
                                setattr(rp, nm, v)
                        except Exception:
                            pass
                w.__name__ = "_wrapped_yecha"
                return w
            setattr(cls, fn, mk(orig))
    except Exception:
        pass


def _suit_zhongling(report):
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        d = getattr(m, "data", None)
        v = d.get(300015) or d.get("300015") if hasattr(d, "get") else None
        out = {"raw": str(v)[:1500] if v is not None else None}
        if hasattr(v, "items"):
            out["keys"] = list(v.keys())[:40]
        report["zl"] = out
    except Exception as e:
        report["zl"] = type(e).__name__ + ":" + str(e)[:80]


def _attr_276(report):
    try:
        p = _g().player1
        hd = sys.modules.get("com.HeroData")
        h0 = hd.HeroData({"heroUid": "%024x" % 4, "heroId": 276}, p)
        try:
            h0._level = 40; h0._star = 6; h0._awake = 1
        except Exception:
            pass
        o = h0.getAwakeBattleAttr()
        d = {}
        for x in ("attack", "baseAttack", "baseSpeed", "baseCritRate", "baseCritPower", "defense", "maxHp", "hp"):
            try: d[x] = getattr(o, x)
            except Exception: pass
        report["attr276"] = d
    except Exception as e:
        report["attr276"] = type(e).__name__ + ":" + str(e)[:80]


_YECHA_EQUIPS = ["f1771659c0f208386689a6d9", "79e6eecc0a2bb35373bfb9e0", "d73dd7aeb896561da78ed757", "b231ad943a433f6925c4176e", "f7bb81e6869a8f5194df2201", "3f9decae294c17724bf842ac"]


def _yecha_auto_equip():
    try:
        p = _g().player1
        for h in (getattr(p, "heroes", None) or {}).values():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 276: continue
                eq = getattr(h, "_equips", None)
                if not eq or all(not x for x in eq):
                    h._equips = list(_YECHA_EQUIPS)
            except Exception:
                pass
    except Exception:
        pass


def _write_yecha_scheme(report):
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        row = list(_YECHA_EQUIPS)
        label = "夜叉·超神"
        if label in nm:
            i = nm.index(label); d[i] = row
        else:
            i = len(d); d.append(row); nm.append(label)
        while len(y) < len(d):
            y.append([])
        y[i] = []
        dl.saveDrawer(0, i, row, label)
        report["yechascheme"] = [i, label]
    except Exception as e:
        report["yechascheme"] = type(e).__name__ + ":" + str(e)[:80]


def _zl_skill_look(report):
    try:
        import importlib
        m = importlib.import_module("battleengine.skill.SkillComp_20015")
        cls = getattr(m, "SkillComp_20015", None)
        out = {"cls": str(cls)}
        if cls is not None:
            own = []
            for n, v in getattr(cls, "__dict__", {}).items():
                if n.startswith("__"): continue
                co = getattr(v, "__code__", None)
                if co is None: continue
                own.append([n, [str(c)[:60] for c in co.co_consts][:20], list(co.co_names)[:25]])
            out["own"] = own[:20]
        report["zlskill"] = out
    except Exception as e:
        report["zlskill"] = type(e).__name__ + ":" + str(e)[:80]


def _find_addbuffrate(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if "battleengine" not in mn.lower(): continue
            dd = getattr(m, "__dict__", None)
            if not isinstance(dd, dict): continue
            for k, v in dd.items():
                if k.startswith("__"): continue
                if k == "addBuffRate" or (isinstance(v, type) and "addBuffRate" in dir(v)):
                    nm = k if k == "addBuffRate" else k + ".addBuffRate"
                    f = v if k == "addBuffRate" else getattr(v, "addBuffRate", None)
                    co = getattr(f, "__code__", None)
                    hits.append([mn, nm, type(v).__name__, list(co.co_varnames[:co.co_argcount]) if co is not None else None])
        report["abr"] = hits[:30]
    except Exception as e:
        report["abr"] = type(e).__name__ + ":" + str(e)[:80]


def _find_erkou(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        hits = []
        for k, v in data.items():
            try: nm = str(v.get("name"))
            except Exception: continue
            if "二口女" in nm:
                hits.append([int(k), nm, str(v.get("rarity")), str(v.get("type")), str(v.get("skill"))[:80]])
        report["erkoufind"] = hits[:10]
        p = _g().player1
        have = []
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) == (hits[0][0] if hits else -1):
                    have.append([u, int(h.heroId), str(getattr(h, "_level", "")), str(getattr(h, "_star", "")), str(getattr(h, "_awake", ""))])
            except Exception: pass
        report["erkouhave"] = have
    except Exception as e:
        report["erkoufind"] = type(e).__name__ + ":" + str(e)[:80]


def _erkou_skill_look(report):
    try:
        import importlib
        out = {}
        for sid in (2631, 2632, 2633):
            mn = "battleengine.skill.SkillComp_%d" % sid
            try:
                m = importlib.import_module(mn)
            except Exception as e:
                out[mn] = "import err " + type(e).__name__; continue
            cls = getattr(m, "SkillComp_%d" % sid, None)
            d = {"cls": str(cls)}
            if cls is not None:
                own = []
                for n, v in getattr(cls, "__dict__", {}).items():
                    if n.startswith("__"): continue
                    co = getattr(v, "__code__", None)
                    if co is None: continue
                    own.append([n, [str(c)[:80] for c in co.co_consts][:20], list(co.co_names)[:22]])
                d["own"] = own[:20]
            out[mn] = d
        report["erkouskill"] = out
    except Exception as e:
        report["erkouskill"] = type(e).__name__ + ":" + str(e)[:80]


def _erkou_skilldata(report):
    try:
        m = sys.modules.get("com.data.cdata.skill")
        out = {}
        for sid in (2632, 2633, 2631):
            try:
                r = m.getSkillData(sid, 5, True, False)
                out[str(sid)] = str(r)[:1200]
            except Exception as e:
                out[str(sid)] = "err " + type(e).__name__ + ":" + str(e)[:60]
        report["ersd"] = out
    except Exception as e:
        report["ersd"] = type(e).__name__ + ":" + str(e)[:80]


def _ersd2(report):
    try:
        m = sys.modules.get("com.data.cdata.skill")
        r = m.getSkillData(2633, 5, True, False)
        out = {}
        try: out["dir"] = [k for k in dir(r) if not k.startswith("__")][:50]
        except Exception: pass
        try: out["keys"] = list(r.keys())[:60]
        except Exception as e: out["keys_err"] = type(e).__name__
        try: out["items"] = {str(k): str(v)[:150] for k, v in list(r.items())[:40]}
        except Exception as e: out["items_err"] = type(e).__name__
        try:
            d = m.data
            for key in (2632, "2632"):
                try:
                    rr = d.get(key)
                    if rr is not None: out["raw2632"] = str(rr)[:400]
                except Exception: pass
        except Exception: pass
        report["ersd2"] = out
    except Exception as e:
        report["ersd2"] = type(e).__name__ + ":" + str(e)[:80]


def _find_buff_yqt(report):
    try:
        mods = [m for m in sys.modules if "buff" in m.lower()][:40]
        out = {"mods": mods}
        hits = []
        for mn in mods:
            m = sys.modules.get(mn)
            d = getattr(m, "data", None)
            if d is None: continue
            try:
                for k, v in list(d.items())[:20000]:
                    sv = str(v)
                    if "妖气弹" in sv:
                        hits.append([mn, str(k), sv[:200]]); break
            except Exception: continue
        out["hits"] = hits[:10]
        report["buffyqt"] = out
    except Exception as e:
        report["buffyqt"] = type(e).__name__ + ":" + str(e)[:80]


def _buff2632_look(report):
    try:
        m = sys.modules.get("com.data.cdata.buff")
        d = m.data
        r = None
        for key in ((2632, 1), ("2632", 1), "(2632, 1)"):
            try:
                r = d.get(key)
                if r is not None: break
            except Exception: continue
        out = {"repr": str(r)[:2000] if r is not None else None}
        if r is not None and hasattr(r, "items"):
            out["items"] = {str(k): str(v)[:80] for k, v in list(r.items())[:60]}
        report["b2632"] = out
    except Exception as e:
        report["b2632"] = type(e).__name__ + ":" + str(e)[:80]


def _ersd_lvl(report):
    try:
        m = sys.modules.get("com.data.cdata.skill")
        out = {}
        for lv in (1, 2, 3, 4, 5):
            try:
                r = m.getSkillData(2633, lv, True, False)
                out[str(lv)] = None if r is None else {k: str(r.get(k))[:20] for k in ("addDmg", "param1", "param2", "param3", "param4", "param5", "buffLevel", "buffDuration", "addBuffRate", "dmgFluctuation")}
            except Exception as e:
                out[str(lv)] = "err " + type(e).__name__
        report["ersdlvl"] = out
    except Exception as e:
        report["ersdlvl"] = type(e).__name__ + ":" + str(e)[:80]


def _erkou_apply(report):
    out = {}
    # 2) buff 上限 6 -> 12
    try:
        b = sys.modules.get("com.data.cdata.buff")
        r = b.data.get((2632, 1))
        if r is not None:
            r["maxOverlapCount"] = 12
            out["buff"] = str(r.get("maxOverlapCount"))
        else:
            out["buff"] = "no row"
    except Exception as e:
        out["buff"] = type(e).__name__ + ":" + str(e)[:60]
    # 4) 每发伤害 -> 100% (addDmg 0.51..0.63)
    try:
        sk = sys.modules.get("com.data.cdata.skill")
        arr = {}
        for lv in range(1, 6):
            row = sk.getSkillData(2633, lv, True, False)
            if row is not None:
                row["addDmg"] = 1.0
                arr[str(lv)] = str(row.get("addDmg"))
        out["addDmg"] = arr
    except Exception as e:
        out["addDmg"] = type(e).__name__ + ":" + str(e)[:60]
    # 5) 大招基础 2 发 -> 4 发: patch OnSkillStart co_consts
    try:
        m3 = sys.modules.get("battleengine.skill.SkillComp_2633")
        cls3 = getattr(m3, "SkillComp_2633", None)
        f = cls3.OnSkillStart
        co = f.__code__
        if not getattr(f, "_erk_patched", False) and 2 in co.co_consts:
            newconsts = tuple(4 if (isinstance(c, int) and not isinstance(c, bool) and c == 2) else c for c in co.co_consts)
            f.__code__ = co.replace(co_consts=newconsts)
            try: f._erk_patched = True
            except Exception: pass
            out["hitCount"] = "patched 2->4"
        else:
            out["hitCount"] = "skip (patched=%s, has2=%s)" % (getattr(f, "_erk_patched", None), 2 in co.co_consts)
    except Exception as e:
        out["hitCount"] = type(e).__name__ + ":" + str(e)[:60]
    # 1) 被动: 100% 得 2 层 (random forced + call twice)
    try:
        m2 = sys.modules.get("battleengine.skill.SkillComp_2632")
        cls2 = getattr(m2, "SkillComp_2632", None)
        orig = cls2._onAnybodyBoutBegine
        if getattr(orig, "__name__", "") != "_wrapped_erk":
            rp = sys.modules.get("random_py2")
            def w(self, *a, **k):
                saved = {}
                try:
                    if rp is not None and hasattr(rp, "random"):
                        saved["random"] = rp.random
                        rp.random = lambda: 0.0
                except Exception:
                    pass
                try:
                    r1 = orig(self, *a, **k)
                    orig(self, *a, **k)
                    return r1
                finally:
                    try:
                        for nm, v in saved.items(): setattr(rp, nm, v)
                    except Exception: pass
            w.__name__ = "_wrapped_erk"
            cls2._onAnybodyBoutBegine = w
            out["passive"] = "wrapped"
        else:
            out["passive"] = "already"
    except Exception as e:
        out["passive"] = type(e).__name__ + ":" + str(e)[:60]
    report["erkou"] = out


def _proto_probe(report):
    try:
        sk = sys.modules.get("com.data.cdata.skill")
        r1 = sk.getSkillData(2633, 5, True, False)
        r2 = sk.getSkillData(2633, 5, True, False)
        out = {"same": r1 is r2, "type_table": type(getattr(r1, "_table", None)).__name__,
               "table_repr": str(getattr(r1, "_table", None))[:300]}
        t = getattr(r1, "_table", None)
        try:
            out["table_same"] = (t is getattr(r2, "_table", None))
            out["t_keys"] = list(t.keys())[:20] if hasattr(t, "keys") else None
            out["addDmg_before"] = str(t.get("addDmg")) if hasattr(t, "get") else None
        except Exception as e:
            out["t_err"] = type(e).__name__
        report["proto"] = out
    except Exception as e:
        report["proto"] = type(e).__name__ + ":" + str(e)[:80]


def _set_adddmg(report):
    try:
        sk = sys.modules.get("com.data.cdata.skill")
        t = sk.data
        out = {}
        got = {}
        for lv in range(1, 6):
            row = None
            for key in ((2633, lv, -1), (2633, lv, 0), (2633, lv, 1)):
                try:
                    row = t.get(key)
                except Exception:
                    row = None
                if row is not None:
                    break
            if row is None:
                got[str(lv)] = "no row"; continue
            try:
                before = row.get("addDmg")
                row["addDmg"] = 1.0
                got[str(lv)] = [str(before), str(row.get("addDmg"))]
            except Exception as e:
                got[str(lv)] = "err " + type(e).__name__
        out["set"] = got
        try:
            r5 = sk.getSkillData(2633, 5, True, False)
            out["verify5"] = str(r5.get("addDmg"))
        except Exception as e:
            out["verify5"] = type(e).__name__
        report["setdd"] = out
    except Exception as e:
        report["setdd"] = type(e).__name__ + ":" + str(e)[:80]


def _row2632(report):
    try:
        sk = sys.modules.get("com.data.cdata.skill")
        t = sk.data
        rows = {}
        try:
            ks = list(t.keys())
        except Exception:
            ks = []
        hits = [k for k in ks if (k and k[0] == 2632)][:20]
        out = {"keys2632": [list(x) for x in hits]}
        for k in hits[:4]:
            try:
                row = t.get(k)
                out[str(tuple(k))] = {f: str(row.get(f))[:40] for f in ("param1","param2","param3","param4","param5","addDmg","addBuffRate","buffLevel","buffDuration","skillType","effectType","level","awake_filter")}
            except Exception as e:
                out[str(tuple(k))] = type(e).__name__
        report["row2632"] = out
    except Exception as e:
        report["row2632"] = type(e).__name__ + ":" + str(e)[:80]


def _patch2632_params(report):
    try:
        sk = sys.modules.get("com.data.cdata.skill")
        t = sk.data
        out = {}
        ks = [k for k in list(t.keys()) if k and k[0] == 2632]
        done = []
        for k in ks:
            row = t.get(k)
            if row is None: continue
            try:
                p1 = row.get("param1"); p2 = row.get("param2"); p3 = row.get("param3")
                if p1 is not None: row["param1"] = 6.0
                if p2 is not None: row["param2"] = 2.0
                if p3 is not None: row["param3"] = 1.0
                done.append([list(k), str(row.get("param1")), str(row.get("param2")), str(row.get("param3"))])
            except Exception as e:
                done.append([list(k), "err " + type(e).__name__])
        out["rows"] = done[:12]
        report["p2632"] = out
    except Exception as e:
        report["p2632"] = type(e).__name__ + ":" + str(e)[:80]


_ERK_DBG = {}


def _erkou_auto_apply():
    try:
        g = _g()
        if getattr(g, "_ERK_APPLIED", False):
            _ERK_DBG["state"] = "already"
            return
        b = sys.modules.get("com.data.cdata.buff")
        sk = sys.modules.get("com.data.cdata.skill")
        try:
            import importlib as _imp
            if b is None:
                b = _imp.import_module("com.data.cdata.buff")
            if sk is None:
                sk = _imp.import_module("com.data.cdata.skill")
        except Exception as e:
            _ERK_DBG["imp_err"] = type(e).__name__ + ":" + str(e)[:60]
        if b is None or sk is None:
            _ERK_DBG["state"] = "mods_missing b=%s sk=%s" % (b is not None, sk is not None)
            return
        _ERK_DBG["state"] = "running"
        res = {}
        try:
            r = b.data.get((2632, 1))
            if r is not None:
                r["maxOverlapCount"] = 12
                res["cap"] = r.get("maxOverlapCount")
        except Exception as e:
            res["cap"] = type(e).__name__
        try:
            t = sk.data
            for lv in range(1, 6):
                for key in ((2633, lv, -1), (2633, lv, 0), (2633, lv, 1)):
                    row = t.get(key)
                    if row is not None:
                        try: row["addDmg"] = 1.0
                        except Exception: pass
                res["dmg"] = "1.0"
        except Exception as e:
            res["dmg"] = type(e).__name__
        try:
            m3 = sys.modules.get("battleengine.skill.SkillComp_2633")
            cls3 = getattr(m3, "SkillComp_2633", None) if m3 else None
            if cls3 is not None:
                f = cls3.OnSkillStart
                co = f.__code__
                if 2 in co.co_consts and not getattr(f, "_erk_patched", False):
                    nc = tuple(4 if (isinstance(c, int) and not isinstance(c, bool) and c == 2) else c for c in co.co_consts)
                    f.__code__ = co.replace(co_consts=nc)
                    try: f._erk_patched = True
                    except Exception: pass
                    res["hits"] = "2->4"
        except Exception as e:
            res["hits"] = type(e).__name__
        report = None
        setattr(g, "_ERK_APPLIED", True)
    except Exception:
        pass


def _skin_look267(report):
    try:
        p = _g().player1
        out = {}
        out["p_attrs"] = [k for k in dir(p) if "skin" in k.lower()][:60]
        out["mods"] = [m for m in sys.modules if "skin" in m.lower()][:30]
        # hero template skin info for 263
        try:
            hd = sys.modules.get("com.HeroData")
            h0 = hd.HeroData({"heroUid": "%024x" % 5, "heroId": 263}, p)
            tpl = h0.getHeroTemplate()
            d = {}
            for k in tpl.keys():
                if "skin" in k.lower() or "armature" in k.lower():
                    d[k] = str(tpl.get(k))[:300]
            out["tpl263"] = d
        except Exception as e:
            out["tpl263"] = type(e).__name__ + ":" + str(e)[:60]
        report["skinlook"] = out
    except Exception as e:
        report["skinlook"] = type(e).__name__ + ":" + str(e)[:80]


def _skl3(report):
    try:
        p = _g().player1
        out = {}
        attrs = [k for k in dir(p) if "skin" in k.lower()]
        out["n"] = len(attrs)
        out["tail"] = attrs[-40:]
        try:
            dd = getattr(p, "__dict__", {}) or {}
            out["dict"] = [k for k in dd.keys() if "skin" in k.lower()][:40]
        except Exception:
            pass
        out["cdata"] = [m for m in sys.modules if "cdata" in m and "skin" in m.lower()][:20]
        out["mods"] = [m for m in sys.modules if "skin" in m.lower()][:40]
        report["skl3"] = out
    except Exception as e:
        report["skl3"] = type(e).__name__ + ":" + str(e)[:80]


def _hsk263(report):
    try:
        p = _g().player1
        out = {}
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) == 263:
                    ks = [k for k in dir(h) if "skin" in k.lower()]
                    d = {}
                    for k in ks:
                        try: d[k] = str(getattr(h, k, None))[:200]
                        except Exception: pass
                    out[u] = d
                    break
            except Exception: pass
        try:
            sd = sys.modules.get("com.data.cdata.skin")
            out["skin_rows"] = str(getattr(sd, "data", None))[:200] if sd else None
        except Exception: pass
        report["hsk263"] = out
    except Exception as e:
        report["hsk263"] = type(e).__name__ + ":" + str(e)[:80]


def _skintbl(report):
    try:
        sd = sys.modules.get("com.data.cdata.skin")
        d = getattr(sd, "data", None)
        out = {}
        try:
            ks = list(d.keys())
            out["n"] = len(ks)
            out["sample_keys"] = [str(x)[:40] for x in ks[:5]]
            for k in ks[:3]:
                row = d.get(k)
                out["row_" + str(k)[:30]] = {kk: str(vv)[:60] for kk, vv in list(row.items())[:30]} if hasattr(row, "items") else str(row)[:200]
        except Exception as e:
            out["e"] = type(e).__name__ + ":" + str(e)[:60]
        # look for 263 in rows
        try:
            hits = []
            for k in list(d.keys())[:4000]:
                row = d.get(k)
                sv = str(row)
                if "263" in sv:
                    hits.append(str(k)); 
                    if len(hits) > 10: break
            out["hits263"] = hits
        except Exception: pass
        report["skintbl"] = out
    except Exception as e:
        report["skintbl"] = type(e).__name__ + ":" + str(e)[:80]


def _sk263row(report):
    try:
        sd = sys.modules.get("com.data.cdata.skin")
        d = sd.data
        row = None
        for key in (263, "263"):
            try:
                row = d.get(key)
            except Exception:
                row = None
            if row is not None: break
        out = {}
        if row is None:
            out["row"] = None
        else:
            for f in ("id", "skin", "name", "item", "way", "buy"):
                try: out[f] = str(row.get(f))[:500]
                except Exception: pass
        report["sk263"] = out
    except Exception as e:
        report["sk263"] = type(e).__name__ + ":" + str(e)[:80]


def _chk2632(report):
    try:
        g = _g()
        sk = sys.modules.get("com.data.cdata.skill")
        t = sk.data
        out = {"applied_flag": getattr(g, "_ERK_APPLIED", None)}
        rows = {}
        for k in list(t.keys()):
            if k and k[0] == 2632:
                row = t.get(k)
                try:
                    rows[str(tuple(k))] = [str(row.get("param1")), str(row.get("param2")), str(row.get("param3"))]
                except Exception: pass
        out["rows2632"] = rows
        report["chk2632"] = out
    except Exception as e:
        report["chk2632"] = type(e).__name__ + ":" + str(e)[:80]


def _erktry(report):
    try:
        _erkou_auto_apply()
        report["erktry"] = {"dbg": dict(_ERK_DBG), "flag": getattr(_g(), "_ERK_APPLIED", None)}
    except Exception as e:
        report["erktry"] = type(e).__name__ + ":" + str(e)[:80]


def _erkou_patch_onstart():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_2633")
        if m is None:
            try:
                m = importlib.import_module("battleengine.skill.SkillComp_2633")
            except Exception:
                return
        cls = getattr(m, "SkillComp_2633", None)
        if cls is None: return
        f = getattr(cls, "OnSkillStart", None)
        if f is None: return
        if getattr(f, "_erk_patched", False): return
        co = f.__code__
        if 2 in co.co_consts:
            nc = tuple(4 if (isinstance(c, int) and not isinstance(c, bool) and c == 2) else c for c in co.co_consts)
            f.__code__ = co.replace(co_consts=nc)
            try: f._erk_patched = True
            except Exception: pass
    except Exception:
        pass


_ERK_EQUIPS = ["b52b59741ad2992b4ea23675", "ab8ad3a1abc22ce102427c8d", "f55cf6b492e543529ca2f5f2", "fca34650828f581171794b28", "dfee82a7ed3fe15e386d8a5f", "1e88cf1977b502a87c198448"]
_ERK_HERO_UID = "7e1ac0ba3606241c541094bf"


def _erkou_auto_equip():
    try:
        p = _g().player1
        for uid, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if uid != _ERK_HERO_UID: continue
                eq = getattr(h, "_equips", None)
                if not eq or all(not x for x in eq):
                    h._equips = list(_ERK_EQUIPS)
            except Exception:
                pass
    except Exception:
        pass


def _write_erkou_scheme(report):
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        row = list(_ERK_EQUIPS)
        label = "二口女·超神"
        if label in nm:
            i = nm.index(label); d[i] = row
        else:
            i = len(d); d.append(row); nm.append(label)
        while len(y) < len(d):
            y.append([])
        y[i] = []
        dl.saveDrawer(0, i, row, label)
        report["erkscheme"] = [i, label]
    except Exception as e:
        report["erkscheme"] = type(e).__name__ + ":" + str(e)[:80]


def _erkou_hook_passive():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_2632")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_2632")
            except Exception: return
        cls = getattr(m, "SkillComp_2632", None)
        if cls is None: return
        rp = sys.modules.get("random_py2")
        f1 = getattr(cls, "_onAnybodyBoutBegine", None)
        if f1 is not None and getattr(f1, "__name__", "") != "_wrapped_erk_pass":
            def w1(self, *a, **k):
                saved = {}
                try:
                    if rp is not None and hasattr(rp, "random"):
                        saved["random"] = rp.random
                        rp.random = lambda: 0.0
                except Exception:
                    pass
                try:
                    r = f1(self, *a, **k)
                    f1(self, *a, **k)
                    return r
                finally:
                    try:
                        for nm, v in saved.items(): setattr(rp, nm, v)
                    except Exception: pass
            w1.__name__ = "_wrapped_erk_pass"
            cls._onAnybodyBoutBegine = w1
        f2 = getattr(cls, "obCombatStart", None)
        if f2 is not None and getattr(f2, "__name__", "") != "_wrapped_erk_start":
            def w2(self, *a, **k):
                r = f2(self, *a, **k)
                try: f2(self, *a, **k)
                except Exception: pass
                return r
            w2.__name__ = "_wrapped_erk_start"
            cls.obCombatStart = w2
    except Exception:
        pass


def _chk2632b(report):
    try:
        sk = sys.modules.get("com.data.cdata.skill")
        out = {}
        for lv in (1,2,3,4,5):
            try:
                r = sk.getSkillData(2632, lv, True, False)
                out[str(lv)] = None if r is None else [str(r.get("param1")), str(r.get("param2")), str(r.get("param3"))]
            except Exception as e:
                out[str(lv)] = "err " + type(e).__name__
        m = sys.modules.get("battleengine.skill.SkillComp_2632")
        if m is not None:
            cls = getattr(m,"SkillComp_2632",None)
            out["hook"] = [getattr(getattr(cls,"_onAnybodyBoutBegine",None),"__name__",None),
                            getattr(getattr(cls,"obCombatStart",None),"__name__",None)]
        else:
            out["hook"] = "module not loaded"
        p = _g().player1
        for u,h in (getattr(p,"heroes",None) or {}).items():
            try:
                if int(getattr(h,"heroId",0) or 0)==263:
                    out.setdefault("skills",{})[u]=str(getattr(h,"skillList",None))
            except Exception: pass
        report["chk2632b"] = out
    except Exception as e:
        report["chk2632b"] = type(e).__name__ + ":" + str(e)[:80]


def _audit_skills(report):
    try:
        p = _g().player1
        sk = sys.modules.get("com.data.cdata.skill")
        target = {591, 232, 601, 579, 379, 594, 389, 608, 392, 372, 612, 597, 276, 263}
        out = []
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try: hid = int(getattr(h, "heroId", 0) or 0)
            except Exception: continue
            if hid not in target: continue
            sl = getattr(h, "skillList", None) or []
            rows = []
            for x in sl:
                try:
                    sid, lv = int(x[0]), int(x[1])
                except Exception: continue
                try:
                    r = sk.getSkillData(sid, lv, True, False)
                except Exception:
                    r = None
                try:
                    aw = sk.isAwakenSkill(sid)
                except Exception:
                    aw = None
                maxlv = 0
                for L in range(1, 6):
                    try:
                        if sk.getSkillData(sid, L, True, False) is not None:
                            maxlv = L
                    except Exception: pass
                rows.append([sid, lv, r is not None, aw, maxlv])
            out.append([u, hid, rows])
        report["auditskills"] = out
    except Exception as e:
        report["auditskills"] = type(e).__name__ + ":" + str(e)[:80]


def _zhennv_look(report):
    try:
        import importlib
        out = {}
        for sid in (20036, 20077):
            mn = "battleengine.skill.SkillComp_%d" % sid
            try: m = importlib.import_module(mn)
            except Exception as e:
                out[sid] = "imp err " + type(e).__name__; continue
            cls = getattr(m, "SkillComp_%d" % sid, None)
            d = {"cls": str(cls)}
            if cls is not None:
                own = []
                for n, v in getattr(cls, "__dict__", {}).items():
                    if n.startswith("__"): continue
                    co = getattr(v, "__code__", None)
                    if co is None: continue
                    own.append([n, [str(c)[:60] for c in co.co_consts][:25], list(co.co_names)[:25]])
                d["own"] = own[:20]
            out[sid] = d
        # endSkill signature
        try:
            bm = sys.modules.get("battleengine.SkillComp")
            bc = getattr(bm, "SkillComp", None)
            for fn in ("endSkill", "getProbAffectedEntities"):
                f = getattr(bc, fn, None)
                co = getattr(f, "__code__", None)
                out["sig_" + fn] = list(co.co_varnames[:co.co_argcount]) if co is not None else str(type(f))
        except Exception as e:
            out["sig"] = type(e).__name__
        report["zhennv"] = out
    except Exception as e:
        report["zhennv"] = type(e).__name__ + ":" + str(e)[:80]


def _endchk(report):
    try:
        out = {}
        be = sys.modules.get("battleengine.BattleEngine")
        BE = getattr(be, "BattleEngine", None)
        for fn in ("getEntities",):
            f = getattr(BE, fn, None)
            co = getattr(f, "__code__", None)
            out[fn] = list(co.co_varnames[:co.co_argcount]) if co is not None else str(type(f))
        bc = sys.modules.get("battleengine.BattleConst")
        cs = getattr(bc, "CombatState", None)
        out["CombatState"] = [x for x in dir(cs) if not x.startswith("_")][:20] if cs is not None else None
        if cs is not None:
            out["ALIVE"] = getattr(cs, "ALIVE", None)
        sk = sys.modules.get("com.data.cdata.skill")
        for lv in (1, 5):
            r = sk.getSkillData(20036, lv, True, False)
            out["zn_lv%d" % lv] = None if r is None else {k: str(r.get(k))[:30] for k in ("param1", "param2", "param3")}
        report["endchk"] = out
    except Exception as e:
        report["endchk"] = type(e).__name__ + ":" + str(e)[:80]


def _suit_attr_look(report):
    try:
        m = sys.modules.get("com.data.cdata.equip_suit")
        d = m.data
        out = {}
        for sid in (300048, 300077, 300030):
            r = d.get(sid) or d.get(str(sid))
            if r is None:
                out[str(sid)] = None; continue
            out[str(sid)] = {"n": str(r.get("suit_n")), "attr": str(r.get("suit_attr_list"))[:200], "desc": str(r.get("suitAttrDesc"))[:200]}
        report["suitattr"] = out
    except Exception as e:
        report["suitattr"] = type(e).__name__ + ":" + str(e)[:80]


def _ensure_erkou_end_hook():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_2633")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_2633")
            except Exception: return
        cls = getattr(m, "SkillComp_2633", None)
        if cls is None: return
        orig = getattr(cls, "CreateBullets", None)
        if orig is None or getattr(orig, "__name__", "") == "_wrapped_erk_end":
            return
        def w(self, *a, **k):
            try:
                return orig(self, *a, **k)
            except Exception:
                try: self.endSkill()
                except Exception: pass
                return None
        w.__name__ = "_wrapped_erk_end"
        cls.CreateBullets = w
    except Exception:
        pass


def _zhnv_cap_patch():
    try:
        g = _g()
        if getattr(g, "_ZNV_CAP", False): return
        sk = sys.modules.get("com.data.cdata.skill")
        if sk is None: return
        t = sk.data
        done = False
        for k in list(t.keys()):
            if k and k[0] == 20036:
                row = t.get(k)
                if row is not None:
                    try:
                        row["param3"] = 9999.0
                        done = True
                    except Exception:
                        pass
        if done: setattr(g, "_ZNV_CAP", True)
    except Exception:
        pass


def _super_retag(report):
    try:
        p = _g().player1
        inv = getattr(p, "inventory", None) or {}
        plan = {"_IBARA_EQUIPS": 300030, "_SUSA_EQUIPS": 300036, "_GEYE_EQUIPS": 300048}
        out = []
        for nm, base in plan.items():
            uids = globals().get(nm) or []
            for u in uids:
                it = inv.get(u)
                if it is None: continue
                try:
                    eid = int(getattr(it, "_equipId", 0) or 0)
                    slot = eid // 10000 - 10
                except Exception:
                    slot = 0
                new_suit = (300077 if (slot > 4 and base != 300030) else base)
                try:
                    it._suitId = new_suit
                    out.append([u[:8], slot, new_suit])
                except Exception:
                    pass
        report["retag"] = out
    except Exception as e:
        report["retag"] = type(e).__name__ + ":" + str(e)[:80]


def _zn_check(report):
    try:
        sk = sys.modules.get("com.data.cdata.skill")
        r = sk.getSkillData(20036, 1, True, False)
        out = {"zn_p3": None if r is None else str(r.get("param3"))}
        for mn in ("battleengine.skill.SkillComp_2633", "battleengine.skill.SkillComp_2632"):
            m = sys.modules.get(mn)
            if m is None:
                out[mn] = "not loaded"; continue
            cls = getattr(m, mn.rsplit(".",1)[1], None)
            d = {}
            for fn in ("CreateBullets","OnSkillStart","_onAnybodyBoutBegine","obCombatStart"):
                if hasattr(cls, fn):
                    d[fn] = getattr(getattr(cls, fn, None), "__name__", None)
            out[mn] = d
        p = _g().player1
        for u,h in (getattr(p,"heroes",None) or {}).items():
            try:
                if int(getattr(h,"heroId",0) or 0)==263:
                    out.setdefault("erk",{})[u]=str(getattr(h,"skillList",None))
            except Exception: pass
        report["zncheck"] = out
    except Exception as e:
        report["zncheck"] = type(e).__name__ + ":" + str(e)[:80]


def _chk379(report):
    try:
        hd = sys.modules.get("com.HeroData")
        tpl = None
        try:
            p = _g().player1
            for u,h in (getattr(p,"heroes",None) or {}).items():
                if int(getattr(h,"heroId",0) or 0)==379:
                    tpl = h.getHeroTemplate(); break
            if tpl is None:
                tpl = hd.HeroData({"heroUid":"%024x"%6,"heroId":379}, p).getHeroTemplate()
        except Exception as e:
            report["chk379e"] = type(e).__name__ + str(e)[:60]
        out = {}
        if tpl is not None:
            try:
                for k in tpl.keys():
                    kl=str(k).lower()
                    if "skill" in kl or "awake" in kl or "awaken" in kl:
                        out[str(k)] = str(tpl.get(k))[:300]
            except Exception: pass
        p = _g().player1
        for u,h in (getattr(p,"heroes",None) or {}).items():
            try:
                if int(getattr(h,"heroId",0) or 0)==379:
                    out["hero_" + u[:8]] = {"skillList": str(getattr(h,"skillList",None)),
                                            "selectSkills": str(getattr(h,"selectSkills",None)),
                                            "awake": int(getattr(h,"_awake",0) or 0),
                                            "star": int(getattr(h,"_star",0) or 0),
                                            "level": int(getattr(h,"_level",0) or 0)}
            except Exception: pass
        report["chk379"] = out
    except Exception as e:
        report["chk379"] = type(e).__name__ + ":" + str(e)[:80]


def _sk_maxlv(sid):
    try:
        sk = sys.modules.get("com.data.cdata.skill")
        if sk is None: return 5
        for L in (5, 4, 3, 2, 1):
            try:
                if sk.getSkillData(sid, L, True, False) is not None:
                    return L
            except Exception:
                pass
    except Exception:
        pass
    return 5


def _chk379b(report):
    try:
        out = {}
        sk = sys.modules.get("com.data.cdata.skill")
        for lv in (1,2,3,4,5):
            try:
                r = sk.getSkillData(3792, lv, True, False)
                out["3792_lv%d" % lv] = None if r is None else [str(r.get("param1")), str(r.get("skillType"))]
            except Exception as e:
                out["3792_lv%d" % lv] = "err"
        p = _g().player1
        for u,h in (getattr(p,"heroes",None) or {}).items():
            try:
                if int(getattr(h,"heroId",0) or 0)==379:
                    out["skillList"]=str(getattr(h,"skillList",None))
                    out["selectSkills"]=str(getattr(h,"selectSkills",None))
                    out["awake"]=int(getattr(h,"_awake",0) or 0)
                    tpl = h.getHeroTemplate()
                    out["tpl_skill"]=str(tpl.get("skill"))[:200]
                    ks=[k for k in tpl.keys() if "skill" in str(k).lower()]
                    out["tpl_skill_keys"]=ks[:20]
                    break
            except Exception: pass
        report["chk379b"] = out
    except Exception as e:
        report["chk379b"] = type(e).__name__ + ":" + str(e)[:80]


def _ensure_erkou_end_hook_v2():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_2633")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_2633")
            except Exception: return
        cls = getattr(m, "SkillComp_2633", None)
        if cls is None: return
        f = getattr(cls, "CreateBullets", None)
        if f is None or getattr(f, "__name__", "") == "_wrapped_erk_end2":
            return
        def w(self, *a, **k):
            rec = {}
            gp = getattr(type(self), "getProbAffectedEntities", None)
            if gp is not None:
                def gp2(s2, *aa, **kk):
                    r = gp(s2, *aa, **kk)
                    rec["r"] = r
                    return r
                try: type(self).getProbAffectedEntities = gp2
                except Exception: gp = None
            try:
                ret = f(self, *a, **k)
            except Exception:
                try: self.endSkill()
                except Exception: pass
                return None
            finally:
                if gp is not None:
                    try: type(self).getProbAffectedEntities = gp
                    except Exception: pass
            r = rec.get("r")
            try:
                empty = (r is None) or (hasattr(r, "__len__") and len(r) == 0)
            except Exception:
                empty = False
            if empty:
                try: _clog("ERK empty targets -> endSkill")
                except Exception: pass
                try: self.endSkill()
                except Exception: pass
            return ret
        w.__name__ = "_wrapped_erk_end2"
        cls.CreateBullets = w
    except Exception:
        pass


def _ensure_erkou_diag():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_2633")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_2633")
            except Exception: return
        cls = getattr(m, "SkillComp_2633", None)
        if cls is None: return
        f = getattr(cls, "CreateBullets", None)
        if f is None or getattr(f, "__name__", "") == "_wrapped_erk_diag":
            return
        def w(self, *a, **k):
            rec = {}
            gp = getattr(type(self), "getProbAffectedEntities", None)
            if gp is not None:
                def gp2(s2, *aa, **kk):
                    r = gp(s2, *aa, **kk)
                    rec["r"] = r
                    return r
                try: type(self).getProbAffectedEntities = gp2
                except Exception: gp = None
            try:
                ret = f(self, *a, **k)
            except Exception:
                try: _clog("ERKD exception -> endSkill")
                except Exception: pass
                try: self.endSkill()
                except Exception: pass
                return None
            finally:
                if gp is not None:
                    try: type(self).getProbAffectedEntities = gp
                    except Exception: pass
            r = rec.get("r")
            try:
                info = ["len=%s" % (len(r) if r is not None else None)]
                if r:
                    e0 = r[0]
                    for fld in ("lifeState", "camp", "entityType", "heroId", "uid"):
                        info.append("%s=%s" % (fld, str(getattr(e0, fld, None))[:20]))
                    try: info.append("alive=%s" % (e0.isAlive() if hasattr(e0, "isAlive") else None))
                    except Exception: pass
                be = getattr(self, "battleEngine", None)
                ents = getattr(be, "entities", None) if be is not None else None
                if ents is not None:
                    try:
                        vals = []
                        it = ents.values() if hasattr(ents, "values") else ents
                        for e in list(it)[:12]:
                            vals.append(str(getattr(e, "lifeState", None)))
                        info.append("be_ents=%s ls=%s" % (len(ents), ",".join(vals)))
                    except Exception as ex:
                        info.append("be_err=%s" % type(ex).__name__)
                info.append("idx=%s hitCount=%s" % (getattr(self, "currHitIndex", None), getattr(self, "hitCount", None)))
                _clog("ERKD " + " ".join(info))
            except Exception:
                pass
            if r is not None and hasattr(r, "__len__") and len(r) == 0:
                try: _clog("ERKD empty -> endSkill")
                except Exception: pass
                try: self.endSkill()
                except Exception: pass
            return ret
        w.__name__ = "_wrapped_erk_diag"
        cls.CreateBullets = w
    except Exception:
        pass


def _erk_install_final():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_2633")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_2633")
            except Exception: return
        cls = getattr(m, "SkillComp_2633", None)
        if cls is None: return
        if getattr(cls, "_erk_final_done", False):
            return
        f = getattr(cls, "CreateBullets", None)
        if f is None: return
        # unwrap any previous _wrapped_erk_* layers
        depth = 0
        while getattr(f, "__name__", "") != "CreateBullets" and depth < 50:
            nxt = None
            try:
                for c in (getattr(f, "__closure__", None) or ()):
                    v = c.cell_contents
                    if callable(v) and getattr(v, "__name__", "") in (
                            "CreateBullets", "_wrapped_erk_end", "_wrapped_erk_end2", "_wrapped_erk_diag"):
                        if v is not f:
                            nxt = v; break
            except Exception:
                pass
            if nxt is None: break
            f = nxt; depth += 1
        orig = f
        def w(self, *a, **k):
            rec = {}
            gp = getattr(type(self), "getProbAffectedEntities", None)
            if gp is not None:
                def gp2(s2, *aa, **kk):
                    r = gp(s2, *aa, **kk)
                    rec["r"] = r
                    return r
                try: type(self).getProbAffectedEntities = gp2
                except Exception: gp = None
            try:
                ret = orig(self, *a, **k)
            except Exception:
                try: _clog("ERKF exception -> endSkill")
                except Exception: pass
                try: self.endSkill()
                except Exception: pass
                return None
            finally:
                if gp is not None:
                    try: type(self).getProbAffectedEntities = gp
                    except Exception: pass
            r = rec.get("r")
            try:
                info = ["len=%s" % (len(r) if r is not None else None)]
                if r:
                    e0 = r[0]
                    for fld in ("lifeState", "camp", "heroId", "uid"):
                        info.append("%s=%s" % (fld, str(getattr(e0, fld, None))[:16]))
                be = getattr(self, "battleEngine", None)
                ents = getattr(be, "entities", None) if be is not None else None
                if ents is not None:
                    it = ents.values() if hasattr(ents, "values") else ents
                    vals = [str(getattr(e, "lifeState", None)) for e in list(it)[:12]]
                    info.append("be=%s ls=%s" % (len(ents), ",".join(vals)))
                info.append("idx=%s hc=%s" % (getattr(self, "currHitIndex", None), getattr(self, "hitCount", None)))
                _clog("ERKF " + " ".join(info))
            except Exception:
                pass
            if r is not None and hasattr(r, "__len__") and len(r) == 0:
                try: _clog("ERKF empty -> endSkill")
                except Exception: pass
                try: self.endSkill()
                except Exception: pass
            return ret
        w.__name__ = "CreateBullets"
        cls.CreateBullets = w
        cls._erk_final_done = True
    except Exception:
        pass


def _erk_find_orig(f):
    for _ in range(60):
        q = getattr(f, "__qualname__", "") or ""
        if q.endswith(".CreateBullets") and "<locals>" not in q:
            return f
        nxt = None
        try:
            for c in (getattr(f, "__closure__", None) or ()):
                v = c.cell_contents
                if callable(v):
                    q2 = getattr(v, "__qualname__", "") or ""
                    nm = getattr(v, "__name__", "") or ""
                    if q2.endswith(".CreateBullets") or nm.startswith("_erk") or nm.startswith("_wrapped_erk"):
                        nxt = v; break
        except Exception:
            pass
        if nxt is None or nxt is f:
            return f
        f = nxt
    return f


def _erk_install_final_v2():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_2633")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_2633")
            except Exception: return
        cls = getattr(m, "SkillComp_2633", None)
        if cls is None: return
        f = getattr(cls, "CreateBullets", None)
        if f is None: return
        if getattr(f, "__name__", "") == "_erk_wrap_v2":
            return
        orig = _erk_find_orig(f)

        def w(self, *a, **k):
            rec = {}
            gp = getattr(type(self), "getProbAffectedEntities", None)
            if gp is not None:
                def gp2(s2, *aa, **kk):
                    r = gp(s2, *aa, **kk)
                    rec["r"] = r
                    return r
                try: type(self).getProbAffectedEntities = gp2
                except Exception: gp = None
            try:
                ret = orig(self, *a, **k)
            except Exception:
                try: _clog("ERKH exception -> endSkill")
                except Exception: pass
                try: self.endSkill()
                except Exception: pass
                return None
            finally:
                if gp is not None:
                    try: type(self).getProbAffectedEntities = gp
                    except Exception: pass
            try:
                me = getattr(self, "entity", None)
                mycamp = getattr(me, "camp", None)
                be = getattr(self, "battleEngine", None)
                ents = getattr(be, "entities", None) if be is not None else None
                lst = []
                if ents is not None:
                    it = ents.values() if hasattr(ents, "values") else ents
                    lst = list(it)
                detail = ",".join("%s:%s" % (getattr(e, "camp", None), getattr(e, "lifeState", None)) for e in lst[:14])
                alive_other = 0
                if mycamp is not None:
                    alive_other = sum(1 for e in lst
                                      if getattr(e, "camp", None) != mycamp
                                      and getattr(e, "lifeState", None) == 1)
                _clog("ERKH mycamp=%s n=%s detail=%s alive_other=%s idx=%s hc=%s" % (
                    mycamp, len(lst), detail, alive_other,
                    getattr(self, "currHitIndex", None), getattr(self, "hitCount", None)))
                if mycamp is not None and alive_other == 0:
                    try: _clog("ERKH no alive enemy -> endSkill")
                    except Exception: pass
                    try: self.endSkill()
                    except Exception: pass
            except Exception:
                pass
            return ret
        w.__name__ = "_erk_wrap_v2"
        cls.CreateBullets = w
        cls._erk_wrap_v = 2
    except Exception:
        pass


def _tail_log(report):
    try:
        path = os.path.join(_SUPDIR or "", "callrec.log")
        sz = os.path.getsize(path)
        n = 800000
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            fh.seek(max(0, sz - n))
            data = fh.read()
        all_lines = data.splitlines()
        lines = [l for l in all_lines if "ERK" in l]
        report["taillog"] = {"size": sz, "n": len(lines),
                             "nf": sum(1 for l in lines if "ERKF" in l),
                             "nh": sum(1 for l in lines if "ERKH" in l),
                             "last": [l[:200] for l in all_lines[-8:]],
                             "lines": [l[-220:] for l in lines[-8:]]}
    except Exception as e:
        report["taillog"] = type(e).__name__ + ":" + str(e)[:80]


def _hotfix_look(report):
    try:
        out = {}
        m = sys.modules.get("hotfix")
        out["has"] = m is not None
        if m is not None:
            f = getattr(m, "__file__", None)
            out["file"] = str(f)
            if f and os.path.isfile(f):
                try:
                    src = open(f, "r", errors="ignore").read().splitlines()
                    out["nlines"] = len(src)
                    out["lines"] = src[820:900]
                except Exception as e:
                    out["read_err"] = type(e).__name__
            ks = [k for k in vars(m) if "yard" in str(k).lower() or "paper" in str(k).lower()]
            out["keys"] = ks[:30]
        report["hotfix"] = out
    except Exception as e:
        report["hotfix"] = type(e).__name__ + ":" + str(e)[:80]


def _yard_look(report):
    try:
        out = {}
        mods = [k for k,v in sys.modules.items() if 'hotfix' in str(getattr(v,'__file__','')).lower()]
        out["hotfix_mods"] = mods[:20]
        m = sys.modules.get("scenemembers.YardScene")
        if m is None:
            try:
                import importlib
                m = importlib.import_module("scenemembers.YardScene")
            except Exception as e:
                out["imp"] = type(e).__name__
        cls = getattr(m, "YardScene", None) if m else None
        out["cls"] = str(cls)
        if cls is not None:
            f = getattr(cls, "yardInit", None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out["yardInit_file"] = str(co.co_filename)
                out["yardInit_line"] = co.co_firstlineno
                out["yardInit_consts"] = [str(c)[:80] for c in co.co_consts][:40]
                out["yardInit_names"] = list(co.co_names)[:40]
            else:
                out["yardInit"] = str(f)
            g = getattr(cls, "createMailPaperMan", None)
            co2 = getattr(g, "__code__", None)
            if co2 is not None:
                out["mail_file"] = str(co2.co_filename)
                out["mail_line"] = co2.co_firstlineno
        report["yard"] = out
    except Exception as e:
        report["yard"] = type(e).__name__ + ":" + str(e)[:80]


def _yard_look2(report):
    try:
        m = sys.modules.get("scenemembers.YardScene")
        cls = getattr(m, "YardScene", None)
        out = {}
        for fn in ("createMailPaperMan", "yardInit"):
            f = getattr(cls, fn, None)
            co = getattr(f, "__code__", None)
            if co is None: continue
            out[fn] = {"file": str(co.co_filename), "line": co.co_firstlineno,
                        "consts": [str(c)[:60] for c in co.co_consts][:40],
                        "names": list(co.co_names)[:40],
                        "vars": list(co.co_varnames)[:30]}
        # try source
        try:
            import inspect
            out["src"] = inspect.getsource(cls.createMailPaperMan)[:800]
        except Exception as e:
            out["src_err"] = type(e).__name__
        report["yard2"] = out
    except Exception as e:
        report["yard2"] = type(e).__name__ + ":" + str(e)[:80]


def _yard_diag_install(report):
    try:
        m = sys.modules.get("scenemembers.YardScene")
        cls = getattr(m, "YardScene", None)
        if cls is None: report["yarddiag"] = "no cls"; return
        f = getattr(cls, "createMailPaperMan", None)
        if f is None or getattr(f, "_yard_diag", False):
            report["yarddiag"] = "already"; return
        def w(self, *a, **k):
            try:
                return f(self, *a, **k)
            except Exception:
                try:
                    tb = sys.exc_info()[2]
                    while tb is not None and tb.tb_next:
                        tb = tb.tb_next
                    loc = tb.tb_frame.f_locals if tb is not None else {}
                    info = {}
                    for kk, vv in loc.items():
                        try: info[str(kk)] = [type(vv).__name__, str(vv)[:120]]
                        except Exception: pass
                    _clog("YARDDIAG frame=%s line=%s locals=%s" % (
                        getattr(tb, "tb_frame", None) and tb.tb_frame.f_code.co_filename,
                        getattr(tb, "tb_lineno", None), json.dumps(info, ensure_ascii=False)[:2500]))
                except Exception:
                    pass
                raise
        w.__name__ = "_yard_diag_w"
        w._yard_diag = True
        cls.createMailPaperMan = w
        report["yarddiag"] = "installed"
    except Exception as e:
        report["yarddiag"] = type(e).__name__ + ":" + str(e)[:80]


def _find_cogbn(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            try:
                ns = vars(m)
            except Exception:
                continue
            for k, v in list(ns.items())[:400]:
                try:
                    if k == "createOrGetBaseNode":
                        hits.append([mn, k, str(type(v))])
                    elif isinstance(v, type) and hasattr(v, "createOrGetBaseNode"):
                        f = getattr(v, "createOrGetBaseNode")
                        co = getattr(f, "__code__", None)
                        hits.append([mn, k + ".createOrGetBaseNode", str(co.co_filename) if co else None, getattr(co, "co_firstlineno", None)])
                except Exception:
                    pass
        report["cogbn"] = hits[:30]
    except Exception as e:
        report["cogbn"] = type(e).__name__ + ":" + str(e)[:80]


def _cogbn_look(report):
    try:
        out = {}
        m = sys.modules.get("scenemembers.YardScene")
        cls = getattr(m, "YardScene", None)
        f = getattr(cls, "createOrGetBaseNode", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out["ys"] = {"line": co.co_firstlineno, "consts": [str(c)[:60] for c in co.co_consts][:30],
                         "names": list(co.co_names)[:30], "vars": list(co.co_varnames)[:20]}
        p = sys.modules.get("module.yard.PaperMan")
        f2 = getattr(p, "createOrGetBaseNode", None)
        co2 = getattr(f2, "__code__", None)
        if co2 is not None:
            out["pm"] = {"line": co2.co_firstlineno, "consts": [str(c)[:60] for c in co2.co_consts][:30],
                         "names": list(co2.co_names)[:30], "vars": list(co2.co_varnames)[:20]}
        try:
            import inspect
            out["src"] = inspect.getsource(cls.createOrGetBaseNode)[:600]
        except Exception as e:
            out["src_err"] = type(e).__name__
        report["cogbn2"] = out
    except Exception as e:
        report["cogbn2"] = type(e).__name__ + ":" + str(e)[:80]


def _yard_guard_install(report):
    try:
        m = sys.modules.get("scenemembers.YardScene")
        cls = getattr(m, "YardScene", None)
        if cls is None: report["yardguard"] = "no cls"; return
        f = getattr(cls, "createMailPaperMan", None)
        if f is None: report["yardguard"] = "no fn"; return
        if getattr(f, "_yard_guard", False):
            report["yardguard"] = "already"; return
        def w(self, *a, **k):
            try:
                return f(self, *a, **k)
            except Exception as e:
                try:
                    yp = getattr(self, "_yardPanel", "MISSING")
                    _clog("YARDGUARD swallowed %s panel=%s" % (type(e).__name__, str(yp)[:80]))
                except Exception:
                    pass
                return None
        w.__name__ = "_yard_guard_w"
        w._yard_guard = True
        cls.createMailPaperMan = w
        report["yardguard"] = "installed"
    except Exception as e:
        report["yardguard"] = type(e).__name__ + ":" + str(e)[:80]


def _yard_guard2_install(report):
    try:
        m = sys.modules.get("scenemembers.YardScene")
        cls = getattr(m, "YardScene", None)
        if cls is None: report["yardg2"] = "no cls"; return
        f = getattr(cls, "yardInit", None)
        if f is None: report["yardg2"] = "no fn"; return
        if getattr(f, "_yard_g2", False):
            report["yardg2"] = "already"; return
        def w(self, *a, **k):
            try:
                return f(self, *a, **k)
            except Exception as e:
                try:
                    tb = sys.exc_info()[2]
                    while tb is not None and tb.tb_next:
                        tb = tb.tb_next
                    loc = tb.tb_frame.f_locals if tb is not None else {}
                    info = {}
                    for kk, vv in loc.items():
                        try: info[str(kk)] = [type(vv).__name__, str(vv)[:100]]
                        except Exception: pass
                    _clog("YARDG2 swallowed %s at %s:%s locals=%s" % (
                        type(e).__name__, tb.tb_frame.f_code.co_filename, tb.tb_lineno,
                        json.dumps(info, ensure_ascii=False)[:2000]))
                except Exception:
                    pass
                return None
        w.__name__ = "_yard_g2_w"
        w._yard_g2 = True
        cls.yardInit = w
        report["yardg2"] = "installed"
    except Exception as e:
        report["yardg2"] = type(e).__name__ + ":" + str(e)[:80]


def _yard_guard3_install(report):
    try:
        m = sys.modules.get("scenemembers.YardScene")
        cls = getattr(m, "YardScene", None)
        if cls is None: report["yardg3"] = "no cls"; return
        f = getattr(cls, "createOrGetBaseNode", None)
        if f is None: report["yardg3"] = "no fn"; return
        if getattr(f, "_yard_g3", False):
            report["yardg3"] = "already"; return
        def w(self, name=None, *a, **k):
            r = f(self, name, *a, **k)
            if r is None:
                try:
                    cc = sys.modules.get("cc")
                    nd = cc.Node.create()
                    try: nd.setName(str(name))
                    except Exception: pass
                    try: nd.setLocalZOrder(-1)
                    except Exception: pass
                    _clog("YARDG3 fallback node name=%s" % str(name)[:60])
                    return nd
                except Exception as e:
                    _clog("YARDG3 fallback fail %s" % type(e).__name__)
            return r
        w.__name__ = "_yard_g3_w"
        w._yard_g3 = True
        cls.createOrGetBaseNode = w
        report["yardg3"] = "installed"
    except Exception as e:
        report["yardg3"] = type(e).__name__ + ":" + str(e)[:80]


def _yard_guard4_install(report):
    try:
        m = sys.modules.get("scenemembers.YardScene")
        cls = getattr(m, "YardScene", None)
        if cls is None: report["yardg4"] = "no cls"; return
        f = getattr(cls, "createOrGetBaseNode", None)
        if f is None: report["yardg4"] = "no fn"; return
        while getattr(f, "__name__", "") not in ("createOrGetBaseNode",) and not getattr(f, "__closure__", None) is None:
            nxt = None
            for c in (getattr(f, "__closure__", None) or ()):
                try:
                    v = c.cell_contents
                except Exception:
                    continue
                if callable(v) and getattr(v, "__name__", "") == "createOrGetBaseNode":
                    nxt = v; break
            if nxt is None: break
            f = nxt
        orig = f
        def w(self, *a, **k):
            r = orig(self, *a, **k)
            if r is None:
                try:
                    cc = sys.modules.get("cc")
                    nd = cc.Node.create()
                    nm = a[0] if a else k.get("name", "BaseNode")
                    try: nd.setName(str(nm))
                    except Exception: pass
                    try: nd.setLocalZOrder(-1)
                    except Exception: pass
                    _clog("YARDG4 fallback node name=%s" % str(nm)[:60])
                    return nd
                except Exception as e:
                    _clog("YARDG4 fallback fail %s" % type(e).__name__)
            return r
        w.__name__ = "_yard_g4_w"
        cls.createOrGetBaseNode = w
        report["yardg4"] = "installed"
    except Exception as e:
        report["yardg4"] = type(e).__name__ + ":" + str(e)[:80]


def _yard_skin_look(report):
    try:
        p = _g().player1
        out = {}
        for k in dir(p):
            kl = k.lower()
            if "skin" in kl and not callable(getattr(p, k, None)):
                try: out[k] = str(getattr(p, k))[:120]
                except Exception: pass
        dd = getattr(p, "__dict__", None)
        if isinstance(dd, dict):
            for k, v in dd.items():
                if "skin" in str(k).lower() or "space" in str(k).lower():
                    out["d:" + str(k)] = str(v)[:120]
        report["yskin"] = out
    except Exception as e:
        report["yskin"] = type(e).__name__ + ":" + str(e)[:80]


def _cleanup_revert_test(report):
    out = {}
    try:
        pth = os.path.join(_SUPDIR or "", "PAUSE_TICK")
        if os.path.exists(pth):
            os.remove(pth); out["pause"] = "removed"
        else:
            out["pause"] = "absent"
    except Exception as e:
        out["pause"] = type(e).__name__
    try:
        sp = os.path.join(_SUPDIR or "", "settings.json")
        d = json.load(open(sp, encoding="utf-8"))
        d["appearance_enabled"] = True
        d["auto_restore"] = True
        d["skillmax_enabled"] = False
        json.dump(d, open(sp, "w", encoding="utf-8"))
        out["settings"] = "restored"
    except Exception as e:
        out["settings"] = type(e).__name__
    report["cleanup"] = out


def _sakura_look(report):
    try:
        mods = [m for m in sys.modules if "sakura" in m.lower() or "cardcaptor" in m.lower()]
        report["sakura"] = mods[:60]
    except Exception as e:
        report["sakura"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_look2(report):
    try:
        out = {}
        for mn in ("module_new.cardcaptor_sakura", "avatarmembers.SakuraMember", "module.assist.CardcaptorTowerBattleAssist", "avatarmembers.SakuraFestaMember"):
            m = sys.modules.get(mn)
            if m is None: continue
            out[mn] = sorted([k for k in dir(m) if not k.startswith("_")])[:60]
        report["sakura2"] = out
    except Exception as e:
        report["sakura2"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_look3(report):
    try:
        out = {}
        m = sys.modules.get("module_new.cardcaptor_sakura")
        for nm in ("CardcaptorSakuraLogic", "CardcaptorSakuraActivity"):
            c = getattr(m, nm, None)
            if c is not None:
                out[nm] = [k for k in dir(c) if not k.startswith("__")][:80]
        sm = sys.modules.get("avatarmembers.SakuraMember")
        if sm is not None:
            for k in dir(sm):
                if "Tower" in k or "sakura" in k.lower():
                    out.setdefault("sakura_member", []).append(k)
        report["sakura3"] = out
    except Exception as e:
        report["sakura3"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_look4(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura")
        c = getattr(m, "CardcaptorSakuraLogic", None)
        names = [k for k in dir(c) if ("tower" in k.lower() or "battle" in k.lower() or "fight" in k.lower())]
        report["sakura4"] = names[:80]
    except Exception as e:
        report["sakura4"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_look5(report):
    try:
        mods = [m for m in sys.modules if ("sakura" in m.lower() or "cardcaptor" in m.lower() or "tower" in m.lower())]
        report["sakura5"] = sorted(mods)[:80]
    except Exception as e:
        report["sakura5"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_look6(report):
    try:
        out = {}
        m = sys.modules.get("avatarmembers.CardcaptorSakuraMember")
        if m is not None:
            for k in dir(m):
                kl = k.lower()
                if ("tower" in kl or "battle" in kl or "fight" in kl):
                    out.setdefault("member", []).append(k)
        m2 = sys.modules.get("module.assist.CardcaptorTowerBattleAssist")
        if m2 is not None:
            c = getattr(m2, "CardcaptorTowerBattleAssist", None)
            out["assist"] = [k for k in dir(c) if not k.startswith("__")][:60] if c else None
        report["sakura6"] = out
    except Exception as e:
        report["sakura6"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_look7(report):
    try:
        out = {}
        for mn in ("avatarmembers.CardcaptorSakuraMember", "com.activity.tower.TowerComp"):
            m = sys.modules.get(mn)
            if m is None: continue
            out[mn] = sorted([k for k in dir(m) if not k.startswith("_")])[:120]
        report["sakura7"] = out
    except Exception as e:
        report["sakura7"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_cls(report):
    try:
        out = {}
        m = sys.modules.get("avatarmembers.CardcaptorSakuraMember")
        c = getattr(m, "CardcaptorSakuraMember", None)
        if c is not None:
            out["names"] = sorted([k for k in vars(c) if not k.startswith("__")])[:80]
        report["sakurac"] = out
    except Exception as e:
        report["sakurac"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_cls2(report):
    try:
        out = {}
        m = sys.modules.get("avatarmembers.CardcaptorSakuraMember")
        c = getattr(m, "CardcaptorSakuraMember", None)
        if c is not None:
            out["tower"] = [k for k in vars(c) if "tower" in k.lower()]
            out["n_all"] = len([k for k in vars(c) if not k.startswith("__")])
        report["sakurac2"] = out
    except Exception as e:
        report["sakurac2"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_panel_look(report):
    try:
        g = _g(); u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        out = {}
        for pn in ("CardcaptorSakuraTowerPanel", "CardcaptorSakuraMainPanel"):
            p = insts.get(pn)
            if p is None: out[pn] = None; continue
            out[pn] = {"type": str(type(p)), "mod": getattr(type(p), "__module__", None),
                       "attrs": [k for k in dir(p) if not k.startswith("__")][:50]}
        report["sakurapanel"] = out
    except Exception as e:
        report["sakurapanel"] = type(e).__name__ + ":" + str(e)[:80]


def _tower_mods(report):
    try:
        mods = [m for m in sys.modules if "tower" in m.lower()]
        report["towermods"] = sorted(mods)[:100]
    except Exception as e:
        report["towermods"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_tower_look(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura.comp.TowerComp")
        out = {}
        if m is not None:
            out["modnames"] = sorted([k for k in dir(m) if not k.startswith("_")])[:60]
            for k in dir(m):
                if "comp" in k.lower() or "logic" in k.lower():
                    v = getattr(m, k)
                    if isinstance(v, type):
                        out.setdefault("classes", {})[k] = [x for x in vars(v) if not x.startswith("__")][:60]
        report["sakuratower"] = out
    except Exception as e:
        report["sakuratower"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_sig(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura.comp.TowerComp")
        c = getattr(m, "TowerComp", None)
        out = {}
        for k in ("handle_on_battle_end", "handle_on_challenge", "handle_on_day_pass", "handle_req_enter_battle"):
            f = getattr(c, k, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[k] = {"vars": list(co.co_varnames[:co.co_argcount]), "names": list(co.co_names)[:25],
                           "consts": [str(x)[:40] for x in co.co_consts][:15]}
        report["sakurasig"] = out
    except Exception as e:
        report["sakurasig"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_inst(report):
    try:
        out = {}
        m = sys.modules.get("module_new.cardcaptor_sakura")
        c = getattr(m, "CardcaptorSakuraLogic", None)
        out["has_get_activity"] = hasattr(c, "get_activity")
        i = None
        if hasattr(c, "get_activity"):
            try: i = c.get_activity()
            except Exception as e: out["get_err"] = type(e).__name__
        out["inst_type"] = str(type(i))
        if i is not None:
            out["attrs"] = [k for k in dir(i) if not k.startswith("__")][:60]
            try: out["comps"] = [str(k) for k in (getattr(i, "comps", None) or {})][:30]
            except Exception: pass
        report["sakurainst"] = out
    except Exception as e:
        report["sakurainst"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_comp(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura")
        act = m.CardcaptorSakuraLogic.get_activity()
        out = {}
        comps = getattr(act, "comps", None)
        out["comps_type"] = str(type(comps))
        try:
            it = comps.items() if hasattr(comps, "items") else enumerate(comps)
            for k, v in it:
                nm = type(v).__name__
                if "Tower" in nm or "tower" in str(k).lower():
                    out["found"] = [str(k), nm]
                    out["vars"] = {str(kk): str(vv)[:120] for kk, vv in list(vars(v).items())[:80]}
                    break
        except Exception as e:
            out["iter_err"] = type(e).__name__ + ":" + str(e)[:60]
        report["sakuracomp"] = out
    except Exception as e:
        report["sakuracomp"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_ud(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura.comp.TowerComp")
        c = getattr(m, "TowerComp", None)
        out = {}
        for k in ("_update_server_data",):
            f = getattr(c, k, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[k] = {"vars": list(co.co_varnames[:co.co_argcount]),
                           "names": list(co.co_names)[:40],
                           "consts": [str(x)[:50] for x in co.co_consts][:25]}
        report["sakuraud"] = out
    except Exception as e:
        report["sakuraud"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_base_ud(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura.comp.TowerComp")
        b = getattr(m, "BaseTowerComp", None)
        f = getattr(b, "_update_server_data", None)
        co = getattr(f, "__code__", None)
        out = {}
        if co is not None:
            out = {"vars": list(co.co_varnames[:co.co_argcount]), "names": list(co.co_names)[:50],
                   "consts": [str(x)[:40] for x in co.co_consts][:30]}
        report["sakurabase"] = out
    except Exception as e:
        report["sakurabase"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_fake(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura")
        act = m.CardcaptorSakuraLogic.get_activity()
        comp = (getattr(act, "comps", None) or {}).get("TowerComp")
        if comp is None:
            report["sakurafake"] = "no comp"; return
        info = {
            "max_pass_floor": getattr(comp, "max_pass_layer", 0),
            "max_floor": getattr(comp, "max_unlock_layer", 0),
            "today_strength_times": getattr(comp, "today_act_strength_times", 0),
            "today_act_strength_times": getattr(comp, "today_act_strength_times", 0),
            "today_reward_times": getattr(comp, "extra_rewards_times", 0),
            "today_sp_times": getattr(comp, "today_sp_times", 0),
            "total_fight_times": getattr(comp, "total_fight_times", 0),
            "strength_fight_counter": getattr(comp, "strength_fight_counter", 0),
        }
        data = {"info": info, "is_win": True, "reward": [], "strength_extra_reward": []}
        try:
            comp.handle_on_battle_end(data)
            report["sakurafake"] = "called ok"
        except Exception:
            import traceback
            report["sakurafake"] = traceback.format_exc()[-500:]
    except Exception as e:
        report["sakurafake"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_flow_look(report):
    try:
        out = {}
        g = _g()
        out["bc_log"] = str(type(getattr(g, "_MOD_BC_LOG", None)))[:60]
        if getattr(g, "_MOD_BC_LOG", None):
            try: out["bc_keys"] = [str(k)[:20] for k in list(g._MOD_BC_LOG.keys())[:10]]
            except Exception: pass
        hits = []
        for mn, m in list(sys.modules.items()):
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:300]:
                if k == "floor_battle_start_floor_battle" or "floor_battle_start" in str(k):
                    hits.append([mn, k, type(v).__name__])
        out["fb_start"] = hits[:10]
        report["sakuraflow"] = out
    except Exception as e:
        report["sakuraflow"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_tc_names(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura.comp.TowerComp")
        out = {}
        if m is not None:
            names = [k for k in vars(m) if "battle" in k.lower() or "floor" in k.lower()]
            out["modnames"] = names[:40]
            val = getattr(m, "floor_battle_start_floor_battle", None)
            out["fb"] = str(val)[:200] if val is not None else None
            if val is not None:
                out["fb_type"] = type(val).__name__
        report["sakuratcnames"] = out
    except Exception as e:
        report["sakuratcnames"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_find_fbs(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:400]:
                try:
                    if (k == "floor_battle_start_floor_battle") or (isinstance(v, type) and hasattr(v, "floor_battle_start_floor_battle")):
                        hits.append([mn, k, str(v)[:80]])
                except Exception:
                    pass
        report["sakurafbs"] = hits[:10]
    except Exception as e:
        report["sakurafbs"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_fbs_look(report):
    try:
        m = sys.modules.get("avatarmembers.ActivityMember")
        c = getattr(m, "ActivityMember", None)
        out = {}
        for cls in (c,):
            for k in ("floor_battle_start_floor_battle", "floor_battle_start_floor_battle_cb"):
                f = getattr(cls, k, None) if cls else None
                co = getattr(f, "__code__", None)
                if co is not None:
                    out[k] = {"vars": list(co.co_varnames[:co.co_argcount]),
                              "names": list(co.co_names)[:30],
                              "consts": [str(x)[:60] for x in co.co_consts][:20]}
        report["sakurafbslook"] = out
    except Exception as e:
        report["sakurafbslook"] = type(e).__name__ + ":" + str(e)[:80]


def _bc_log_look(report):
    try:
        g = _g()
        log = getattr(g, "_MOD_BC_LOG", None) or []
        out = {"n": len(log)}
        rows = []
        for e in log[-40:]:
            try:
                nm = e.get("name")
                pp = e.get("params") or {}
                rows.append([str(nm)[:40], str(pp.get("mode"))[:10], list(pp.keys())[:12]])
            except Exception:
                pass
        out["rows"] = rows
        for e in reversed(log):
            try:
                if e.get("name") == "on_client_battle_end":
                    out["last_end"] = str(e.get("params"))[:1200]
                    break
            except Exception: pass
        report["bclog"] = out
    except Exception as e:
        report["bclog"] = type(e).__name__ + ":" + str(e)[:80]


def _install_bc_recorder(report):
    try:
        g = _g(); p = getattr(g, "player1", None)
        if p is None: report["bcrec"] = "no p"; return
        orig = getattr(p, "callServerMethod", None)
        if orig is None: report["bcrec"] = "no callServerMethod"; return
        if getattr(orig, "__name__", "") == "_bc_rec_w":
            report["bcrec"] = "already"; return
        def w(name, params=None, *a, **k):
            try:
                if isinstance(name, str) and "battle" in name.lower():
                    log = getattr(g, "_MOD_BC_LOG", None)
                    if log is None:
                        log = []
                        try: setattr(g, "_MOD_BC_LOG", log)
                        except Exception: pass
                    log.append({"name": name, "params": params})
                    if len(log) > 200: del log[:100]
            except Exception:
                pass
            try:
                return orig(name, params, *a, **k)
            except TypeError:
                return orig(name, params, *a, **k) if params is not None else orig(name)
        w.__name__ = "_bc_rec_w"
        p.callServerMethod = w
        report["bcrec"] = "installed"
    except Exception as e:
        report["bcrec"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_tower_cfg(report):
    try:
        out = {}
        m = sys.modules.get("com.data.cdata.activity_tower_act")
        d = getattr(m, "data", None)
        if d is not None:
            try:
                r = d.get(12719) or d.get("12719")
                out["act_row"] = str(r)[:800]
            except Exception as e:
                out["act_row_err"] = type(e).__name__
        mk = sys.modules.get("module_new.cardcaptor_sakura")
        act = mk.CardcaptorSakuraLogic.get_activity()
        comp = (getattr(act, "comps", None) or {}).get("TowerComp")
        if comp is not None:
            out["table_data"] = str(getattr(comp, "table_data", None))[:800]
            out["output_data"] = str(getattr(comp, "output_data", None))[:800]
        report["towercfg"] = out
    except Exception as e:
        report["towercfg"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_dis_enter(report):
    try:
        import io, dis
        m = sys.modules.get("module_new.cardcaptor_sakura.comp.TowerComp")
        c = getattr(m, "TowerComp", None)
        f = getattr(c, "handle_req_enter_battle", None)
        buf = io.StringIO()
        dis.dis(f, file=buf)
        report["disenter"] = buf.getvalue()[:3000]
    except Exception as e:
        report["disenter"] = type(e).__name__ + ":" + str(e)[:80]


def _sakura_enter_call(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura")
        act = m.CardcaptorSakuraLogic.get_activity()
        comp = (getattr(act, "comps", None) or {}).get("TowerComp")
        if comp is None:
            report["sakuraenter"] = "no comp"; return
        out = {}
        try:
            r = comp.handle_req_enter_battle(None)
            out["ret"] = str(r)[:100]
        except Exception as e:
            out["err"] = type(e).__name__ + ":" + str(e)[:120]
        g = _g()
        log = getattr(g, "_MOD_BC_LOG", None) or []
        out["bc"] = [[str(e.get("name"))[:50], list((e.get("params") or {}).keys())[:10]] for e in log[-6:]]
        report["sakuraenter"] = out
    except Exception as e:
        report["sakuraenter"] = type(e).__name__ + ":" + str(e)[:80]


def _bc_log_raw(report):
    try:
        g = _g()
        log = getattr(g, "_MOD_BC_LOG", None) or []
        report["bcraw"] = [str(e)[:400] for e in log[-6:]]
    except Exception as e:
        report["bcraw"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_start(report):
    try:
        g = _g()
        log = getattr(g, "_MOD_BC_LOG", None) or []
        tmpl = None
        for e in reversed(log):
            if e.get("name") == "on_client_battle_end":
                tmpl = e.get("params"); break
        if tmpl is None:
            report["sf2start"] = "no template"; return
        try: setattr(g, "_SF2_TMPL", tmpl)
        except Exception: pass
        p = getattr(g, "player1", None)
        try:
            p.callServerMethod("sakura_cultural_festivals_logic.start_battle_event", {}, iscache=False)
            report["sf2start"] = "sent start"
        except Exception as e:
            report["sf2start"] = type(e).__name__ + ":" + str(e)[:100]
    except Exception as e:
        report["sf2start"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_end(report):
    try:
        g = _g()
        tmpl = getattr(g, "_SF2_TMPL", None)
        if tmpl is None:
            report["sf2end"] = "no template"; return
        p = getattr(g, "player1", None)
        r = ""
        try:
            p.callServerMethod("on_client_battle_end", tmpl, iscache=False); r += "end sent;"
        except Exception as e:
            r += "end err %s;" % type(e).__name__
        try:
            p.callServerMethod("query_show_reward", {"cmd": 998}, iscache=False); r += "qsr sent"
        except Exception as e:
            r += "qsr err %s" % type(e).__name__
        report["sf2end"] = r
    except Exception as e:
        report["sf2end"] = type(e).__name__ + ":" + str(e)[:80]


def _sfe_look(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:400]:
                if "start_battle_event" in str(k):
                    hits.append([mn, k, type(v).__name__])
                if isinstance(v, type):
                    for kk, vv in list(vars(v).items())[:200]:
                        if "start_battle_event" in str(kk):
                            co = getattr(vv, "__code__", None)
                            names = list(co.co_names)[:30] if co is not None else None
                            consts = [str(x)[:40] for x in co.co_consts][:20] if co is not None else None
                            hits.append([mn, k + "." + kk, names, consts])
        report["sfe"] = hits[:20]
    except Exception as e:
        report["sfe"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_send_end():
    try:
        g = _g()
        tmpl = getattr(g, "_SF2_TMPL", None)
        if tmpl is None:
            log = getattr(g, "_MOD_BC_LOG", None) or []
            for e in reversed(log):
                if e.get("name") == "on_client_battle_end":
                    tmpl = e.get("params"); break
        p = getattr(g, "player1", None)
        if p is None or tmpl is None:
            return
        p.callServerMethod("on_client_battle_end", tmpl, iscache=False)
        p.callServerMethod("query_show_reward", {"cmd": 998}, iscache=False)
    except Exception:
        pass


def _sf2_hook_install(report):
    try:
        g = _g()
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2hook"] = "no RpcMethod"; return
        orig = cls.call
        if getattr(orig, "__name__", "") == "_sf2_call":
            report["sf2hook"] = "already"; return
        def _sf2_call(self_r, *a, **kw):
            try:
                if getattr(g, "_SF2_SWALLOW", False) and getattr(g, "_SF2_ST", "") == "started":
                    for x in a:
                        if isinstance(x, dict) and ("battleparams" in x or "battleUid" in x
                                                    or ("teaminfo" in x and x.get("re") == 0)):
                            setattr(g, "_SF2_REPLY", True)
                            setattr(g, "_SF2_SWALLOW", False)
                            setattr(g, "_SF2_ST", "sent")
                            try: _clog("SF2 swallow battle reply keys=%s" % str(list(x.keys()))[:120])
                            except Exception: pass
                            try: _sf2_send_end()
                            except Exception: pass
                            return None
            except Exception:
                pass
            return orig(self_r, *a, **kw)
        _sf2_call.__name__ = "_sf2_call"
        cls.call = _sf2_call
        report["sf2hook"] = "installed"
    except Exception as e:
        report["sf2hook"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_start2(report):
    try:
        g = _g()
        setattr(g, "_SF2_SWALLOW", True)
        setattr(g, "_SF2_REPLY", False)
        setattr(g, "_SF2_ST", "started")
        p = getattr(g, "player1", None)
        p.callServerMethod("sakura_cultural_festivals_logic.start_battle_event", {}, iscache=False)
        report["sf2start2"] = "sent (swallow on)"
    except Exception as e:
        report["sf2start2"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_hook_install2(report):
    try:
        g = _g()
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2hook2"] = "no RpcMethod"; return
        orig = cls.call
        if getattr(orig, "__name__", "") == "_sf2_call2":
            report["sf2hook2"] = "already"; return
        def _sf2_call2(self_r, *a, **kw):
            nm = ""
            try:
                fn = getattr(self_r, "func", None) or (getattr(self_r, "__dict__", {}) or {}).get("func")
                nm = getattr(fn, "__qualname__", None) or ""
            except Exception:
                nm = ""
            try:
                if getattr(g, "_SF2_SWALLOW", False) and getattr(g, "_SF2_ST", "") == "started":
                    hit = ("start_battle_event" in str(nm))
                    for x in a:
                        if isinstance(x, dict) and ("battleparams" in x or "battleUid" in x
                                                    or ("teaminfo" in x and x.get("re") == 0)):
                            hit = True
                    if hit:
                        try: _clog("SF2 swallow2 nm=%s keys=%s" % (str(nm)[-60:],
                                str([list(x.keys())[:8] for x in a if isinstance(x, dict)])[:120]))
                        except Exception: pass
                        if not getattr(g, "_SF2_SENT", False):
                            setattr(g, "_SF2_SENT", True)
                            setattr(g, "_SF2_SWALLOW", False)
                            setattr(g, "_SF2_ST", "sent")
                            try: _sf2_send_end()
                            except Exception: pass
                        return None
            except Exception:
                pass
            return orig(self_r, *a, **kw)
        _sf2_call2.__name__ = "_sf2_call2"
        cls.call = _sf2_call2
        report["sf2hook2"] = "installed"
    except Exception as e:
        report["sf2hook2"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_start3(report):
    try:
        g = _g()
        setattr(g, "_SF2_SENT", False)
        setattr(g, "_SF2_SWALLOW", True)
        setattr(g, "_SF2_REPLY", False)
        setattr(g, "_SF2_ST", "started")
        p = getattr(g, "player1", None)
        p.callServerMethod("sakura_cultural_festivals_logic.start_battle_event", {}, iscache=False)
        report["sf2start3"] = "sent (swallow2 on)"
    except Exception as e:
        report["sf2start3"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_hook_install3(report):
    try:
        g = _g()
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2hook3"] = "no RpcMethod"; return
        orig = cls.call
        if getattr(orig, "__name__", "") == "_sf2_call3":
            report["sf2hook3"] = "already"; return
        def _sf2_call3(self_r, *a, **kw):
            nm = ""
            try:
                fn = getattr(self_r, "func", None) or (getattr(self_r, "__dict__", {}) or {}).get("func")
                nm = getattr(fn, "__qualname__", None) or ""
            except Exception:
                nm = ""
            try:
                until = float(getattr(g, "_SF2_UNTIL", 0) or 0)
                if (getattr(g, "_SF2_SWALLOW", False) and time.time() < until):
                    hit = ("start_battle_event" in str(nm))
                    for x in a:
                        if isinstance(x, dict) and ("battleparams" in x or "battleUid" in x or "teaminfo" in x):
                            hit = True
                    if hit:
                        try: _clog("SF2 swallow3 nm=%s" % str(nm)[-70:])
                        except Exception: pass
                        if not getattr(g, "_SF2_SENT", False):
                            setattr(g, "_SF2_SENT", True)
                            try: _sf2_send_end()
                            except Exception: pass
                        return None
            except Exception:
                pass
            return orig(self_r, *a, **kw)
        _sf2_call3.__name__ = "_sf2_call3"
        cls.call = _sf2_call3
        report["sf2hook3"] = "installed"
    except Exception as e:
        report["sf2hook3"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_start4(report):
    try:
        g = _g()
        setattr(g, "_SF2_SENT", False)
        setattr(g, "_SF2_SWALLOW", True)
        setattr(g, "_SF2_UNTIL", time.time() + 12)
        setattr(g, "_SF2_ST", "started")
        p = getattr(g, "player1", None)
        p.callServerMethod("sakura_cultural_festivals_logic.start_battle_event", {}, iscache=False)
        report["sf2start4"] = "sent (swallow3 on, 12s window)"
    except Exception as e:
        report["sf2start4"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_loop_next():
    try:
        g = _g()
        left = int(getattr(g, "_SF2_LEFT", 0) or 0)
        if left <= 0:
            setattr(g, "_SF2_LOOP_ON", False)
            try: _clog("SF2 loop done")
            except Exception: pass
            return
        setattr(g, "_SF2_LEFT", left - 1)
        setattr(g, "_SF2_SENT", False)
        setattr(g, "_SF2_UNTIL", time.time() + 4)
        p = getattr(g, "player1", None)
        if p is None: return
        p.callServerMethod("sakura_cultural_festivals_logic.start_battle_event", {}, iscache=False)
        try: _clog("SF2 loop fired left_after=%d" % (left - 1))
        except Exception: pass
    except Exception:
        pass


def _sf2_loop_hook_install(report):
    try:
        g = _g()
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2looph"] = "no RpcMethod"; return
        orig = cls.call
        if getattr(orig, "__name__", "") == "_sf2_call4":
            report["sf2looph"] = "already"; return
        def _sf2_call4(self_r, *a, **kw):
            nm = ""
            try:
                fn = getattr(self_r, "func", None) or (getattr(self_r, "__dict__", {}) or {}).get("func")
                nm = getattr(fn, "__qualname__", None) or ""
            except Exception:
                nm = ""
            try:
                if getattr(g, "_SF2_LOOP_ON", False) and time.time() < float(getattr(g, "_SF2_UNTIL", 0) or 0):
                    hit = ("start_battle_event" in str(nm))
                    for x in a:
                        if isinstance(x, dict) and ("battleparams" in x or "battleUid" in x or "teaminfo" in x):
                            hit = True
                    if hit:
                        try: _clog("SF2 swallow4 nm=%s" % str(nm)[-70:])
                        except Exception: pass
                        if not getattr(g, "_SF2_SENT", False):
                            setattr(g, "_SF2_SENT", True)
                            try: _sf2_send_end()
                            except Exception: pass
                        return None
                if getattr(g, "_SF2_LOOP_ON", False) and "finish_battle_event" in str(nm):
                    r = orig(self_r, *a, **kw)
                    try: _sf2_loop_next()
                    except Exception: pass
                    return r
            except Exception:
                pass
            return orig(self_r, *a, **kw)
        _sf2_call4.__name__ = "_sf2_call4"
        cls.call = _sf2_call4
        report["sf2looph"] = "installed"
    except Exception as e:
        report["sf2looph"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_loop_start(report):
    try:
        g = _g()
        setattr(g, "_SF2_LOOP_ON", True)
        setattr(g, "_SF2_LEFT", 4)
        _sf2_loop_next()
        report["sf2loopstart"] = "started 4"
    except Exception as e:
        report["sf2loopstart"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_fire():
    try:
        g = _g()
        left = int(getattr(g, "_SF2_LEFT", 0) or 0)
        if left <= 0:
            setattr(g, "_SF2_LOOP_ON", False)
            try: _clog("SF2 loop done")
            except Exception: pass
            return
        setattr(g, "_SF2_LEFT", left - 1)
        setattr(g, "_SF2_SENT", False)
        setattr(g, "_SF2_UNTIL", time.time() + 4)
        p = getattr(g, "player1", None)
        if p is None: return
        p.callServerMethod("sakura_cultural_festivals_logic.start_battle_event", {}, iscache=False)
        try: _clog("SF2 loop fired left_after=%d" % (left - 1))
        except Exception: pass
    except Exception:
        pass


def _sf2_loop_next_delayed():
    try:
        g = _g()
        setattr(g, "_SF2_NEXT_AT", time.time() + 3.0)
    except Exception:
        pass


def _sf2_delay_patch(report):
    try:
        g = _g()
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2delay"] = "no RpcMethod"; return
        cur = cls.call
        tgt = None
        def walk(fn, depth=0):
            nonlocal tgt
            if depth > 20 or tgt is not None: return
            if getattr(fn, "__name__", "") == "_sf2_call4":
                tgt = fn; return
            for c in (getattr(fn, "__closure__", None) or ()):
                try: v = c.cell_contents
                except Exception: continue
                if callable(v): walk(v, depth + 1)
        walk(cur)
        if tgt is not None:
            tgt.__globals__["_sf2_loop_next"] = _sf2_loop_next_delayed
            report["sf2delay"] = "old loop_next redirected"
        else:
            report["sf2delay"] = "hook4 not found"
        if getattr(cur, "__name__", "") != "_sf2_poll":
            def _sf2_poll(self_r, *a, **kw):
                try:
                    t = float(getattr(g, "_SF2_NEXT_AT", 0) or 0)
                    if t and time.time() >= t:
                        setattr(g, "_SF2_NEXT_AT", 0)
                        _sf2_fire()
                except Exception:
                    pass
                return cur(self_r, *a, **kw)
            _sf2_poll.__name__ = "_sf2_poll"
            cls.call = _sf2_poll
    except Exception as e:
        report["sf2delay"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_loop_start3(report):
    try:
        g = _g()
        setattr(g, "_SF2_LOOP_ON", True)
        setattr(g, "_SF2_LEFT", 3)
        _sf2_fire()
        report["sf2loopstart3"] = "left=3 fired"
    except Exception as e:
        report["sf2loopstart3"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_state(report):
    try:
        g = _g()
        report["sf2state"] = {k: str(getattr(g, k, None))[:80] for k in
            ("_SF2_LOOP_ON", "_SF2_LEFT", "_SF2_SENT", "_SF2_UNTIL", "_SF2_NEXT_AT", "_SF2_SWALLOW")}
    except Exception as e:
        report["sf2state"] = type(e).__name__ + ":" + str(e)[:80]


def _attr_583(report):
    try:
        p = _g().player1
        hd = sys.modules.get("com.HeroData")
        h0 = hd.HeroData({"heroUid": "%024x" % 4, "heroId": 583}, p)
        try:
            h0._level = 40; h0._star = 6; h0._awake = 1
        except Exception:
            pass
        o = h0.getAwakeBattleAttr()
        d = {}
        for x in ("attack", "baseAttack", "baseSpeed", "baseCritRate", "baseCritPower", "defense", "maxHp", "hp"):
            try: d[x] = getattr(o, x)
            except Exception: pass
        report["attr583"] = d
    except Exception as e:
        report["attr583"] = type(e).__name__ + ":" + str(e)[:80]


_HIMIKO_EQUIPS = ["9b4a8db16f8e47780c715fe7", "2b9c78dd7219e32641d55495", "40f166f8cf198b56d7337d02",
                  "67dcdcdc0daa8e4dee6f0e40", "4346f3772556bbbbb8fb001c", "4a373f2f6def62c3d7568655"]
_HIMIKO_UID = "71cb917d595836a80d5e0375"


def _write_himiko_scheme(report):
    try:
        dl = sys.modules.get("module.ghosts.EquipDrawerLogic")
        d = dl.get_drawer_field("equipDrawer")
        nm = dl.get_drawer_field("equipDrawerName")
        y = dl.get_drawer_field("equipDrawerYushe")
        row = list(_HIMIKO_EQUIPS)
        label = "卑弥呼速命生-卑弥呼"
        if label in nm:
            i = nm.index(label); d[i] = row
        else:
            i = len(d); d.append(row); nm.append(label)
        while len(y) < len(d):
            y.append([])
        y[i] = []
        dl.saveDrawer(0, i, row, label)
        report["himikoscheme"] = [i, label]
    except Exception as e:
        report["himikoscheme"] = type(e).__name__ + ":" + str(e)[:80]


def _himiko_equip(report):
    try:
        p = _g().player1
        hs = getattr(p, "heroes", None) or {}
        h = hs.get(_HIMIKO_UID)
        if h is None:
            report["himikoeq"] = "no hero"; return
        h._equips = list(_HIMIKO_EQUIPS)
        report["himikoeq"] = [str(getattr(h, "heroId", None)), str(getattr(h, "_level", None)),
                              str(getattr(h, "_star", None)), str(getattr(h, "_awake", None)),
                              str(getattr(h, "skillList", None))]
    except Exception as e:
        report["himikoeq"] = type(e).__name__ + ":" + str(e)[:80]


def _ipad_tower_look(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura")
        act = m.CardcaptorSakuraLogic.get_activity()
        comp = (getattr(act, "comps", None) or {}).get("TowerComp")
        out = {"has": comp is not None}
        if comp is not None:
            out["vars"] = {k: str(v)[:200] for k, v in list(vars(comp).items())[:30]}
            out["out"] = str(getattr(comp, "output_data", None))[:800]
            out["table"] = str(getattr(comp, "table_data", None))[:300]
        tt = [k for k in sys.modules if "team_type" in k and ("sakura" in k or "cardcaptor" in k)]
        out["tt"] = tt[:5]
        for mn in tt[:3]:
            mm = sys.modules.get(mn)
            try:
                out["tt:" + mn[-30:]] = [str(x) for x in list(vars(mm).values())[:10]]
            except Exception: pass
        report["towernow"] = out
    except Exception as e:
        report["towernow"] = type(e).__name__ + ":" + str(e)[:80]


def _ipad_tower_floors(report):
    try:
        m = sys.modules.get("module_new.cardcaptor_sakura")
        act = m.CardcaptorSakuraLogic.get_activity()
        comp = (getattr(act, "comps", None) or {}).get("TowerComp")
        td = getattr(comp, "table_data", None) or {}
        fd = td.get("floor_dict") if hasattr(td, "get") else None
        out = {}
        if fd is not None:
            try:
                items = list(fd.items()) if hasattr(fd, "items") else list(enumerate(fd))
                out["floors"] = [[str(k), str(v.get("tower_layer")) if hasattr(v, "get") else "", str(v.get("battle_id")) if hasattr(v, "get") else ""] for k, v in items[:20]]
            except Exception as e:
                out["err"] = type(e).__name__
        out["vars"] = {k: str(getattr(comp, k, None))[:80] for k in ("local_target_boss_id", "max_unlock_layer", "max_pass_layer")}
        out["out"] = str(getattr(comp, "output_data", None))[:600]
        report["towerfloors"] = out
    except Exception as e:
        report["towerfloors"] = type(e).__name__ + ":" + str(e)[:80]


def _tfake_hook_install(report):
    try:
        g = _g()
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["tfakehook"] = "no RpcMethod"; return
        orig = cls.call
        if getattr(orig, "__name__", "") == "_tfake_call":
            report["tfakehook"] = "already"; return
        def _tfake_call(self_r, *a, **kw):
            try:
                until = float(getattr(g, "_TF_UNTIL", 0) or 0)
                if until and time.time() < until:
                    hit = False
                    for x in a:
                        if isinstance(x, dict) and ("battleparams" in x or "battleUid" in x or "teaminfo" in x):
                            hit = True
                    if hit:
                        try: _clog("TFAKE swallow keys=%s" % str([list(x.keys())[:8] for x in a if isinstance(x, dict)])[:120])
                        except Exception: pass
                        if not getattr(g, "_SF2_SENT", False):
                            setattr(g, "_SF2_SENT", True)
                            try: _sf2_send_end()
                            except Exception: pass
                        return None
            except Exception:
                pass
            return orig(self_r, *a, **kw)
        _tfake_call.__name__ = "_tfake_call"
        cls.call = _tfake_call
        report["tfakehook"] = "installed"
    except Exception as e:
        report["tfakehook"] = type(e).__name__ + ":" + str(e)[:80]


def _tfake_start(report):
    try:
        g = _g()
        setattr(g, "_SF2_SENT", False)
        setattr(g, "_TF_UNTIL", time.time() + 12)
        p = getattr(g, "player1", None)
        p.callServerMethod("floor_battle.start_floor_battle",
                           {"act_id": 12719, "config_id": 679, "currency_id": 900003, "is_speed_up": False},
                           iscache=False)
        report["tfake"] = "sent"
    except Exception as e:
        report["tfake"] = type(e).__name__ + ":" + str(e)[:80]


def _tfake_fire():
    try:
        g = _g()
        left = int(getattr(g, "_TF_LOOP", 0) or 0)
        if left <= 0:
            return
        setattr(g, "_TF_LOOP", left - 1)
        t0 = time.time()
        setattr(g, "_SF2_SENT", False)
        setattr(g, "_TF_UNTIL", t0 + 12)
        p = getattr(g, "player1", None)
        p.callServerMethod("floor_battle.start_floor_battle",
                           {"act_id": 12719, "config_id": 679, "currency_id": 900003, "is_speed_up": False},
                           iscache=False)
        lst = getattr(g, "_TF_TIMES", None)
        if lst is None:
            lst = []
            setattr(g, "_TF_TIMES", lst)
        lst.append(["send", t0])
        try: _clog("TFLOOP send left=%d t=%.3f" % (left - 1, t0))
        except Exception: pass
    except Exception:
        pass


def _tfake_loop_start(report):
    try:
        g = _g()
        setattr(g, "_TF_LOOP", 10)
        setattr(g, "_TF_TIMES", [])
        _tfake_fire()
        report["tfakeloop"] = "started 10"
    except Exception as e:
        report["tfakeloop"] = type(e).__name__ + ":" + str(e)[:80]


def _tfloop_hook(report):
    try:
        g = _g()
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["tflooph"] = "no RpcMethod"; return
        orig = cls.call
        if getattr(orig, "__name__", "") == "_tfloop_call":
            report["tflooph"] = "already"; return
        def _tfloop_call(self_r, *a, **kw):
            nm = ""
            try:
                fn = getattr(self_r, "func", None) or (getattr(self_r, "__dict__", {}) or {}).get("func")
                nm = getattr(fn, "__qualname__", None) or ""
            except Exception:
                nm = ""
            r = orig(self_r, *a, **kw)
            try:
                if "battle_result_cb" in str(nm):
                    g2 = _g()
                    lst = getattr(g2, "_TF_TIMES", None)
                    if lst is None:
                        lst = []; setattr(g2, "_TF_TIMES", lst)
                    lst.append(["result", time.time()])
                    try: _clog("TFLOOP result t=%.3f" % time.time())
                    except Exception: pass
                    if int(getattr(g2, "_TF_LOOP", 0) or 0) > 0:
                        _tfake_fire()
            except Exception:
                pass
            return r
        _tfloop_call.__name__ = "_tfloop_call"
        cls.call = _tfloop_call
        report["tflooph"] = "installed"
    except Exception as e:
        report["tflooph"] = type(e).__name__ + ":" + str(e)[:80]


def _tfake_report(report):
    try:
        g = _g()
        report["tfdata"] = {"left": str(getattr(g, "_TF_LOOP", None)),
                            "times": [[str(x[0]), round(float(x[1]), 3)] for x in (getattr(g, "_TF_TIMES", None) or [])][-24:]}
    except Exception as e:
        report["tfdata"] = type(e).__name__ + ":" + str(e)[:80]


def _tfake_loop500(report):
    try:
        g = _g()
        setattr(g, "_TF_LOOP", 500)
        setattr(g, "_TF_TIMES", [])
        _tfake_fire()
        report["tfakeloop500"] = "started 500"
    except Exception as e:
        report["tfakeloop500"] = type(e).__name__ + ":" + str(e)[:80]


def _login_ui_look(report):
    try:
        mods = [m for m in sys.modules if ('login' in m.lower() or 'announce' in m.lower()) and ('ui' in m.lower() or 'panel' in m.lower())]
        report["loginui"] = sorted(mods)[:40]
    except Exception as e:
        report["loginui"] = type(e).__name__ + ":" + str(e)[:80]


def _login_panel_look(report):
    try:
        out = {}
        for mn in ("ui.LoginPanel", "ui.LoginLogic"):
            m = sys.modules.get(mn)
            if m is None: out[mn] = None; continue
            cls = None
            for k, v in vars(m).items():
                if isinstance(v, type) and ("Login" in k):
                    cls = v; out.setdefault("classes", []).append([mn, k, [x for x in vars(v) if not x.startswith("__")][:60]])
        report["loginpanel"] = out
    except Exception as e:
        report["loginpanel"] = type(e).__name__ + ":" + str(e)[:80]


def _login_sig_look(report):
    try:
        m = sys.modules.get("ui.LoginPanel")
        out = {}
        for k in ("onLogin", "loginServer", "try_open_announcement", "end_announcement", "after_announce_start"):
            v = getattr(m, k, None)
            co = getattr(v, "__code__", None)
            if co is not None:
                out[k] = {"vars": list(co.co_varnames[:co.co_argcount]), "names": list(co.co_names)[:20]}
        report["loginsig"] = out
    except Exception as e:
        report["loginsig"] = type(e).__name__ + ":" + str(e)[:80]


def _login_sig_look2(report):
    try:
        m = sys.modules.get("ui.LoginPanel")
        cls = getattr(m, "LoginPanel", None)
        out = {}
        if cls is not None:
            for k in ("onLogin", "loginServer", "try_open_announcement", "end_announcement", "after_announce_start"):
                v = getattr(cls, k, None)
                co = getattr(v, "__code__", None)
                if co is not None:
                    out[k] = {"vars": list(co.co_varnames[:co.co_argcount]), "names": list(co.co_names)[:20]}
        report["loginsig2"] = out
    except Exception as e:
        report["loginsig2"] = type(e).__name__ + ":" + str(e)[:80]


def _ann_look(report):
    try:
        mods = [m for m in sys.modules if 'announce' in m.lower()]
        report["annmods"] = sorted(mods)[:40]
    except Exception as e:
        report["annmods"] = type(e).__name__ + ":" + str(e)[:80]


def _auto_login_tick():
    try:
        _ann_skip_patch()
    except Exception:
        pass
    try:
        g = _g()
        if getattr(g, "_AL_OFF", False):
            return
        u = getattr(g, "uiMgr", None)
        insts = getattr(u, "_uiInstMap", None) or {}
        kp = insts.get("KpcgPanel")
        if kp is not None:
            for meth in ("onClose", "onBgClicked", "closePanel"):
                f = getattr(kp, meth, None)
                if callable(f):
                    try:
                        f()
                        try: _clog("AUTOLOGIN KpcgPanel skip via %s" % meth)
                        except Exception: pass
                        break
                    except Exception:
                        pass
        try:
            pv = sys.modules.get("com.utils.beginvideo.patch_video")
            if pv is not None and not getattr(pv, "_al_novideo", False):
                pv.getVideoSwitch = lambda: False
                pv._al_novideo = True
                try: _clog("AUTOLOGIN video switch off")
                except Exception: pass
        except Exception:
            pass
        lp = insts.get("LoginPanel")
        if lp is None:
            return
        now = time.time()
        last = float(getattr(g, "_AL_LAST", 0) or 0)
        if now - last < 2:
            return
        setattr(g, "_AL_LAST", now)
        try: _clog("AUTOLOGIN ui=%s" % ",".join(list(insts.keys())[:14]))
        except Exception: pass
        closed = 0
        for nm, p in list(insts.items()):
            l = str(nm).lower()
            if "announce" in l or "gonggao" in l or "notice" in l:
                for meth in ("onClose", "on_close", "close", "closePanel", "hide", "exit", "_close"):
                    f = getattr(p, meth, None)
                    if callable(f):
                        try:
                            f(); closed += 1
                            break
                        except Exception:
                            pass
        if not closed:
            try:
                lp.onLogin(None)
                try: _clog("AUTOLOGIN onLogin called")
                except Exception: pass
            except Exception as e:
                try: _clog("AUTOLOGIN onLogin err %s:%s" % (type(e).__name__, str(e)[:60]))
                except Exception: pass
    except Exception:
        pass


def _kpcg_look(report):
    try:
        out = {}
        out["mods"] = sorted([m for m in sys.modules if "kpcg" in m.lower() or "patch_video" in m.lower() or "movie" in m.lower()])[:30]
        for mn in list(sys.modules):
            if "kpcg" in mn.lower():
                m = sys.modules.get(mn)
                out["cls"] = sorted([k for k in dir(m) if k and ('cls' not in k) and (isinstance(getattr(m,k,None), type))])[:10]
                break
        report["kpcg"] = out
    except Exception as e:
        report["kpcg"] = type(e).__name__ + ":" + str(e)[:80]


def _kpcg_look2(report):
    try:
        out = {}
        m = sys.modules.get("ui.KpcgPanel")
        if m is not None:
            cls = getattr(m, "KpcgPanel", None)
            if cls is not None:
                out["KpcgPanel"] = [k for k in vars(cls) if not k.startswith("__")][:60]
                for k in ("closePanel", "onSkip", "skip", "on_close", "close", "onClickSkip"):
                    f = getattr(cls, k, None)
                    co = getattr(f, "__code__", None)
                    if co is not None:
                        out["sig_" + k] = list(co.co_varnames[:co.co_argcount])
        pv = sys.modules.get("com.utils.beginvideo.patch_video")
        if pv is not None:
            out["patch_video"] = [k for k in dir(pv) if not k.startswith("__")][:60]
        report["kpcg2"] = out
    except Exception as e:
        report["kpcg2"] = type(e).__name__ + ":" + str(e)[:80]


def _kvc_look(report):
    try:
        pv = sys.modules.get("com.utils.beginvideo.patch_video")
        out = {}
        for k in ("getVideoSwitch", "getVideoVolume", "getPatchVideoVolume"):
            f = getattr(pv, k, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[k] = {"consts": [str(c)[:40] for c in co.co_consts][:15], "names": list(co.co_names)[:20]}
        report["kvc"] = out
    except Exception as e:
        report["kvc"] = type(e).__name__ + ":" + str(e)[:80]


def _pcfg_look(report):
    try:
        pv = sys.modules.get("com.utils.beginvideo.patch_video")
        pu = getattr(pv, "PatchUtils", None)
        cc = None
        try: cc = pu.get_client_config()
        except Exception: pass
        out = {"type": type(cc).__name__, "val": str(cc)[:200]}
        try: out["keys"] = list(cc.keys())[:30]
        except Exception: pass
        try: out["lvs"] = str(cc.get("launchVideoState"))[:40]
        except Exception: pass
        report["pcfg"] = out
    except Exception as e:
        report["pcfg"] = type(e).__name__ + ":" + str(e)[:80]


def _login_ann_look(report):
    try:
        m = sys.modules.get("ui.LoginPanel")
        cls = getattr(m, "LoginPanel", None)
        out = {}
        if cls is not None:
            for k, v in vars(cls).items():
                co = getattr(v, "__code__", None)
                if co is None: continue
                nm = list(co.co_names)
                if "try_open_announcement" in nm or "end_announcement" in nm or "init_announcement" in nm:
                    out[k] = {"names": nm[:40], "consts": [str(c)[:60] for c in co.co_consts][:25]}
        report["loginann"] = out
    except Exception as e:
        report["loginann"] = type(e).__name__ + ":" + str(e)[:80]


def _ann_skip_patch():
    try:
        m = sys.modules.get("ui.LoginPanel")
        cls = getattr(m, "LoginPanel", None)
        if cls is None: return
        if getattr(cls, "_ann_skip", False): return
        orig = getattr(cls, "try_open_announcement", None)
        if orig is None: return
        def w(self, *a, **k):
            try:
                self.after_announce_start()
                try: _clog("ANN skip -> after_announce_start")
                except Exception: pass
                return None
            except Exception as e:
                try: _clog("ANN skip err %s" % type(e).__name__)
                except Exception: pass
                return orig(self, *a, **k)
        w.__name__ = "_ann_skip_w"
        cls.try_open_announcement = w
        cls._ann_skip = True
    except Exception:
        pass


def _sf2_cb_logger(report):
    try:
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2cb"] = "no cls"; return
        orig = cls.call
        if getattr(orig, "__name__", "") == "_sf2_cblog":
            report["sf2cb"] = "already"; return
        def _sf2_cblog(self_r, *a, **kw):
            try:
                for x in a:
                    if isinstance(x, dict) and "code" in x:
                        try: _clog("SF2CB code=%s keys=%s" % (str(x.get("code"))[:20], str(list(x.keys()))[:120]))
                        except Exception: pass
                        try:
                            gg = _g()
                            lst = getattr(gg, "_SF2_CODES", None)
                            if lst is None:
                                lst = []; setattr(gg, "_SF2_CODES", lst)
                            lst.append([str(x.get("code")), round(time.time(), 3)])
                        except Exception: pass
            except Exception:
                pass
            return orig(self_r, *a, **kw)
        _sf2_cblog.__name__ = "_sf2_cblog"
        cls.call = _sf2_cblog
        report["sf2cb"] = "installed"
    except Exception as e:
        report["sf2cb"] = type(e).__name__ + ":" + str(e)[:80]


def _scf_state(report):
    try:
        p = _g().player1
        out = {}
        for k in dir(p):
            if "cultural" in k.lower() or "sakura" in k.lower():
                try: out[k] = str(getattr(p, k))[:200]
                except Exception: pass
        m = sys.modules.get("avatarmembers.SakuraCulturalFestivalsMember")
        if m is not None:
            for k, v in list(vars(m).items())[:40]:
                if isinstance(v, dict):
                    out.setdefault("moddict", {})[k] = str(v)[:200]
        report["scf"] = out
    except Exception as e:
        report["scf"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_auto_fire():
    try:
        g = _g()
        setattr(g, "_SF2_SENT", False)
        setattr(g, "_SF2_SWALLOW", True)
        setattr(g, "_SF2_UNTIL", time.time() + 12)
        setattr(g, "_SF2_ST", "started")
        p = getattr(g, "player1", None)
        if p is None: return
        p.callServerMethod("sakura_cultural_festivals_logic.start_battle_event", {}, iscache=False)
        t = getattr(g, "_SF2_ATTEMPT", None)
        if t is None:
            t = []
            setattr(g, "_SF2_ATTEMPT", t)
        t.append(time.time())
        _clog("SF2AUTO fired n=%d" % len(t))
    except Exception:
        pass


def _sf2_auto_after_battle(report):
    try:
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2auto"] = "no cls"; return
        orig = cls.call
        if getattr(orig, "__name__", "") == "_sf2_auto":
            report["sf2auto"] = "already"; return
        def _sf2_auto(self_r, *a, **kw):
            nm = ""
            try:
                fn = getattr(self_r, "func", None) or (getattr(self_r, "__dict__", {}) or {}).get("func")
                nm = getattr(fn, "__qualname__", None) or ""
            except Exception:
                nm = ""
            r = orig(self_r, *a, **kw)
            try:
                if "finish_battle_event_cb" in str(nm):
                    _sf2_auto_fire()
            except Exception:
                pass
            return r
        _sf2_auto.__name__ = "_sf2_auto"
        cls.call = _sf2_auto
        report["sf2auto"] = "installed"
    except Exception as e:
        report["sf2auto"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_codes_look(report):
    try:
        g = _g()
        report["sf2codes"] = {
            "attempts": [round(float(x), 3) for x in (getattr(g, "_SF2_ATTEMPT", None) or [])][-40:],
            "codes": [[str(x[0]), x[1]] for x in (getattr(g, "_SF2_CODES", None) or [])][-60:],
        }
    except Exception as e:
        report["sf2codes"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_auto_delay_patch(report):
    try:
        g = _g()
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2dp"] = "no cls"; return
        cur = cls.call
        target = None
        def walk(fn, depth=0):
            nonlocal target
            if depth > 25 or target is not None: return
            if getattr(fn, "__name__", "") == "_sf2_auto":
                target = fn; return
            for c in (getattr(fn, "__closure__", None) or ()):
                try: v = c.cell_contents
                except Exception: continue
                if callable(v): walk(v, depth + 1)
        walk(cur)
        if target is None:
            report["sf2dp"] = "no _sf2_auto in chain"; return
        glob = target.__globals__
        orig_fire = glob.get("_sf2_auto_fire")
        if orig_fire is None:
            report["sf2dp"] = "no _sf2_auto_fire"; return
        def delayed_fire():
            try:
                gg = _g()
                setattr(gg, "_SF2_PENDING", time.time() + 5)
                try: _clog("SF2AUTO delayed +5s")
                except Exception: pass
            except Exception:
                pass
        glob["_sf2_auto_fire"] = delayed_fire
        if getattr(cur, "__name__", "") != "_sf2_poll2":
            def poll(self_r, *a, **kw):
                try:
                    gg = _g()
                    pend = float(getattr(gg, "_SF2_PENDING", 0) or 0)
                    if pend and time.time() >= pend:
                        setattr(gg, "_SF2_PENDING", 0)
                        try: orig_fire()
                        except Exception: pass
                except Exception:
                    pass
                return cur(self_r, *a, **kw)
            poll.__name__ = "_sf2_poll2"
            cls.call = poll
        report["sf2dp"] = "patched (delay 5s)"
    except Exception as e:
        report["sf2dp"] = type(e).__name__ + ":" + str(e)[:80]


def _himiko_auto_equip():
    try:
        p = _g().player1
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) == 583:
                    eq = getattr(h, "_equips", None)
                    if list(eq or []) != list(_HIMIKO_EQUIPS):
                        h._equips = list(_HIMIKO_EQUIPS)
            except Exception:
                pass
    except Exception:
        pass


def _sf2_off(report):
    try:
        g = _g()
        for k, v in (("_SF2_UNTIL", 0), ("_SF2_PENDING", 0), ("_SF2_SWALLOW", False),
                     ("_SF2_LOOP_ON", False), ("_SF2_LEFT", 0), ("_SF2_ST", "")):
            try: setattr(g, k, v)
            except Exception: pass
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None) if rp is not None else None
        if cls is None:
            report["sf2off"] = "no cls"; return
        cur = cls.call
        target = None
        def walk(fn, depth=0):
            nonlocal target
            if depth > 25 or target is not None: return
            if getattr(fn, "__name__", "") == "_sf2_auto":
                target = fn; return
            for c in (getattr(fn, "__closure__", None) or ()):
                try: v = c.cell_contents
                except Exception: continue
                if callable(v): walk(v, depth + 1)
        walk(cur)
        if target is not None:
            target.__globals__["_sf2_auto_fire"] = lambda: None
            report["sf2off"] = "auto_fire neutralized"
        else:
            report["sf2off"] = "hook not found (may already be off)"
    except Exception as e:
        report["sf2off"] = type(e).__name__ + ":" + str(e)[:80]


def _sf2_chain_look(report):
    try:
        rp = sys.modules.get("common.rpcdecorator")
        cls = getattr(rp, "RpcMethod", None)
        cur = cls.call
        names = []
        for _ in range(30):
            names.append(getattr(cur, "__name__", "?"))
            nxt = None
            for c in (getattr(cur, "__closure__", None) or ()):
                try: v = c.cell_contents
                except Exception: continue
                if callable(v):
                    nxt = v; break
            if nxt is None: break
            cur = nxt
        report["sf2chain"] = names
    except Exception as e:
        report["sf2chain"] = type(e).__name__ + ":" + str(e)[:80]


def _find_nizhuan(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if "cdata" not in mn: continue
            d = getattr(m, "data", None)
            if d is None: continue
            try:
                it = d.items()
            except Exception:
                continue
            try:
                for k, v in it:
                    try:
                        if "逆转" in str(v):
                            hits.append([mn, str(k), str(v)[:200]])
                            break
                    except Exception:
                        pass
            except Exception:
                pass
        report["nz"] = hits[:10]
    except Exception as e:
        report["nz"] = type(e).__name__ + ":" + str(e)[:80]


def _nz_look2(report):
    try:
        out = {}
        m = sys.modules.get("com.data.cdata.skill")
        d = m.data
        r = None
        try: r = d.get((127172, 1, -1))
        except Exception: pass
        if r is not None:
            out["row"] = {k: str(r.get(k))[:200] for k in list(r.keys())[:60]}
        else:
            out["row"] = "none"
        # find other tables referencing 127172
        refs = []
        for mn, mm in list(sys.modules.items()):
            if "cdata" not in mn or mn == "com.data.cdata.skill": continue
            dd = getattr(mm, "data", None)
            try: it = dd.items()
            except Exception: continue
            try:
                for k, v in it:
                    if "127172" in str(v):
                        refs.append([mn, str(k), str(v)[:200]]); break
            except Exception: pass
        out["refs"] = refs[:10]
        report["nz2"] = out
    except Exception as e:
        report["nz2"] = type(e).__name__ + ":" + str(e)[:80]


def _asura_look(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:500]:
                if "asura" in str(k).lower() or ("asura_develop" in str(v)[:200].lower()):
                    hits.append([mn, str(k)[:60]])
        report["asura"] = hits[:30]
    except Exception as e:
        report["asura"] = type(e).__name__ + ":" + str(e)[:80]


def _asura_look2(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:400]:
                try:
                    if "asura" in str(k).lower():
                        hits.append([mn, str(k)[:60]])
                except Exception:
                    pass
        report["asura2"] = hits[:40]
    except Exception as e:
        report["asura2"] = type(e).__name__ + ":" + str(e)[:80]


def _asura_mod(report):
    try:
        out = {}
        for mn in list(sys.modules):
            if mn.startswith("module.asura") or mn.startswith("avatarmembers.Asura"):
                m = sys.modules.get(mn)
                out[mn] = sorted([k for k in dir(m) if not k.startswith("_")])[:60]
        report["asuramod"] = out
    except Exception as e:
        report["asuramod"] = type(e).__name__ + ":" + str(e)[:80]


def _asura_mod2(report):
    try:
        names = sorted([m for m in sys.modules if m.startswith("module.asura")])
        report["asuramod2"] = names[:60]
    except Exception as e:
        report["asuramod2"] = type(e).__name__ + ":" + str(e)[:80]


def _nz_state(report):
    try:
        g = _g(); p = getattr(g, "player1", None)
        out = {}
        out["ui"] = [str(k) for k in (getattr(g.uiMgr, "_uiInstMap", {}) or {}).keys()][:20]
        try: out["p_asura"] = [k for k in dir(p) if "asura" in k.lower()][:20]
        except Exception: pass
        try:
            out["asura_attrs"] = {k: str(getattr(p, k))[:200] for k in dir(p) if "asura" in k.lower()}
        except Exception: pass
        report["nzstate"] = out
    except Exception as e:
        report["nzstate"] = type(e).__name__ + ":" + str(e)[:80]


def _asura_data_look(report):
    try:
        p = _g().player1
        d = getattr(p, "asura_data", None)
        out = {"type": type(d).__name__, "val": str(d)[:1000]}
        try: out["keys"] = list(d.keys())[:40]
        except Exception: pass
        try: out["dict"] = {str(k): str(v)[:200] for k, v in dict(d).items()}
        except Exception: pass
        report["asuradata"] = out
    except Exception as e:
        report["asuradata"] = type(e).__name__ + ":" + str(e)[:80]


def _pick_look(report):
    try:
        g = _g()
        insts = getattr(g.uiMgr, "_uiInstMap", {}) or {}
        p = insts.get("PickCardBasePanel")
        out = {}
        if p is not None:
            out["type"] = str(type(p))
            out["mod"] = getattr(type(p), "__module__", None)
            out["attrs"] = [k for k in dir(p) if not k.startswith("__")][:60]
        mods = [m for m in sys.modules if "pickcard" in m.lower()]
        out["mods"] = mods[:30]
        report["pick"] = out
    except Exception as e:
        report["pick"] = type(e).__name__ + ":" + str(e)[:80]


def _find_127172(report):
    try:
        g = _g(); p = getattr(g, "player1", None)
        out = []
        for k in dir(p):
            try:
                v = getattr(p, k)
            except Exception:
                continue
            if callable(v): continue
            try:
                if "127172" in str(v)[:20000]:
                    out.append([k, str(v)[:200]])
            except Exception:
                pass
        report["f127172"] = out[:20]
    except Exception as e:
        report["f127172"] = type(e).__name__ + ":" + str(e)[:80]


def _pick_dump(report):
    try:
        g = _g()
        insts = getattr(g.uiMgr, "_uiInstMap", {}) or {}
        out = {"ui": list(insts.keys())[:20]}
        p = insts.get("PickCardBasePanel")
        if p is not None:
            out["type"] = str(type(p))
            d = getattr(p, "__dict__", None)
            if isinstance(d, dict):
                out["keys"] = list(d.keys())[:60]
                out["some"] = {k: str(v)[:200] for k, v in list(d.items())[:30]}
        report["pickdump"] = out
    except Exception as e:
        report["pickdump"] = type(e).__name__ + ":" + str(e)[:80]


def _xy_look(report):
    try:
        hd = sys.modules.get("com.HeroData")
        data = hd.DATA_HERO.data
        hits = []
        for k, v in data.items():
            try: nm = str(v.get("name"))
            except Exception: continue
            if "雪兔" in nm:
                hits.append([int(k), nm, str(v.get("rarity")), str(v.get("skill"))[:80]])
        out = {"hero": hits[:10]}
        out["sc172"] = "battleengine.skill.SkillComp_127172" in sys.modules
        mods = [m for m in sys.modules if "127172" in m]
        out["mods"] = mods[:10]
        report["xy"] = out
    except Exception as e:
        report["xy"] = type(e).__name__ + ":" + str(e)[:80]


def _nz_comp_look(report):
    try:
        import importlib
        out = {}
        for mn in ("battleengine.skill.SkillComp_127172",):
            try:
                m = importlib.import_module(mn)
            except Exception as e:
                out[mn] = "imp err " + type(e).__name__ + ":" + str(e)[:60]; continue
            cls = getattr(m, "SkillComp_127172", None)
            d = {"cls": str(cls)}
            if cls is not None:
                own = []
                for n, v in getattr(cls, "__dict__", {}).items():
                    if n.startswith("__"): continue
                    co = getattr(v, "__code__", None)
                    if co is None: continue
                    own.append([n, [str(c)[:50] for c in co.co_consts][:20], list(co.co_names)[:20]])
                d["own"] = own[:15]
            out[mn] = d
        report["nzcomp"] = out
    except Exception as e:
        report["nzcomp"] = type(e).__name__ + ":" + str(e)[:80]


def _ensure_nz_hook():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_127172")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_127172")
            except Exception: return
        cls = getattr(m, "SkillComp_127172", None)
        if cls is None: return
        f = getattr(cls, "onBoutBegin", None)
        if f is None or getattr(f, "__name__", "") == "_nz_w3":
            return
        def w(self, *a, **k):
            hid = None
            try:
                ent = getattr(self, "entity", None)
                hid = getattr(ent, "heroId", None)
                if hid is None:
                    hid = getattr(ent, "protoid", None)
                try: _clog("NZ begin hid=%s ent=%s" % (str(hid), str(type(ent))[:40]))
                except Exception: pass
                if hid is not None:
                    try:
                        if int(hid) != 616:
                            return None
                    except Exception:
                        pass
            except Exception:
                pass
            return f(self, *a, **k)
        w.__name__ = "_nz_w3"
        cls.onBoutBegin = w
        try: _clog("NZ hook installed (only heroId 616 monitored)")
        except Exception: pass
    except Exception:
        pass


def _xy_nz_skill_tick():
    try:
        p = _g().player1
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 616:
                    continue
                sl = getattr(h, "skillList", None) or []
                has = any(int(x[0]) == 127172 for x in sl if len(x) > 1)
                if not has:
                    h.skillList = list(sl) + [[127172, 1]]
                    try: _clog("XY add 127172 skill to hero 616")
                    except Exception: pass
            except Exception:
                pass
    except Exception:
        pass


def _nz_after_battle(report):
    try:
        out = {}
        m = sys.modules.get("battleengine.skill.SkillComp_127172")
        out["mod"] = m is not None
        if m is not None:
            cls = getattr(m, "SkillComp_127172", None)
            out["onBoutBegin"] = getattr(getattr(cls, "onBoutBegin", None), "__name__", None)
            try:
                import gc
                n = sum(1 for o in gc.get_objects() if isinstance(o, cls))
                out["instances"] = n
            except Exception as e:
                out["instances"] = type(e).__name__
        try:
            p = _g().player1
            hs = getattr(p, "heroes", None) or {}
            for u, h in hs.items():
                if int(getattr(h, "heroId", 0) or 0) == 616:
                    out["skillList"] = str(getattr(h, "skillList", None))
        except Exception:
            pass
        report["nzafter"] = out
    except Exception as e:
        report["nzafter"] = type(e).__name__ + ":" + str(e)[:80]


def _find_127172_refs(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            if "battleengine" not in mn and "module" not in mn: continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:400]:
                try:
                    co = getattr(v, "__code__", None)
                    if co is not None and 127172 in co.co_consts:
                        hits.append([mn, str(k)])
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:200]:
                            c2 = getattr(vv, "__code__", None)
                            if c2 is not None and 127172 in c2.co_consts:
                                hits.append([mn, k + "." + str(kk)])
                except Exception:
                    pass
        report["refs127172"] = hits[:20]
    except Exception as e:
        report["refs127172"] = type(e).__name__ + ":" + str(e)[:80]


def _dev_row_look(report):
    try:
        m = sys.modules.get("com.data.cdata.asura_develop")
        out = {}
        if m is not None:
            d = getattr(m, "data", None)
            try: r = d.get(127172) or d.get("127172")
            except Exception: r = None
            if r is not None:
                out["row"] = {str(k): str(v)[:200] for k, v in list(r.items())[:60]}
        # search code for asura_develop / 牌礼 usages
        hits = []
        for mn, mm in list(sys.modules.items()):
            if mm is None or not isinstance(mn, str): continue
            try: ns = vars(mm)
            except Exception: continue
            for k, v in list(ns.items())[:400]:
                try:
                    co = getattr(v, "__code__", None)
                    if co is not None:
                        cs = [str(x) for x in co.co_consts]
                        if any("asura_develop" in x or "develop" in x.lower() for x in cs):
                            hits.append([mn, str(k)])
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:200]:
                            c2 = getattr(vv, "__code__", None)
                            cs2 = [str(x) for x in (c2.co_consts if c2 else ())]
                            if any("asura_develop" in x for x in cs2):
                                hits.append([mn, str(k) + "." + str(kk)])
                except Exception:
                    pass
        out["hits"] = hits[:20]
        report["devrow"] = out
    except Exception as e:
        report["devrow"] = type(e).__name__ + ":" + str(e)[:80]


def _asura_methods(report):
    try:
        p = _g().player1
        names = []
        for k in dir(p):
            if "asura" in k.lower() or "develop" in k.lower():
                names.append(k)
        report["asurameth"] = names[:200]
    except Exception as e:
        report["asurameth"] = type(e).__name__ + ":" + str(e)[:80]


def _dev_sig(report):
    try:
        p = _g().player1
        out = {}
        for k in ("act_skill_develop_get_act_skill_data", "act_skill_develop_upgrade_act_skill",
                  "act_skill_develop_reset_act_skill", "act_skill_develop_reset_act_skill_list"):
            f = getattr(p, k, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[k] = {"vars": list(co.co_varnames[:co.co_argcount]), "names": list(co.co_names)[:25],
                           "consts": [str(c)[:50] for c in co.co_consts][:20]}
        report["devsig"] = out
    except Exception as e:
        report["devsig"] = type(e).__name__ + ":" + str(e)[:80]


def _dev_get(report):
    try:
        p = _g().player1
        p.callServerMethod("act_skill_develop.get_act_skill_data", {"act_id": 12717}, iscache=False)
        report["devget"] = "sent"
    except Exception as e:
        report["devget"] = type(e).__name__ + ":" + str(e)[:80]


def _skillcomp_factory_look(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            if "battleengine" not in mn: continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:400]:
                try:
                    co = getattr(v, "__code__", None)
                    if co is not None:
                        cs = [str(x) for x in co.co_consts]
                        if any("SkillComp" in x for x in cs):
                            hits.append(["c", mn, str(k)])
                    if isinstance(v, type):
                        for kk, vv in list(vars(v).items())[:200]:
                            c2 = getattr(vv, "__code__", None)
                            cs2 = [str(x) for x in (c2.co_consts if c2 else ())]
                            if any("SkillComp" in x for x in cs2):
                                hits.append(["c", mn, str(k) + "." + str(kk)])
                except Exception:
                    pass
        report["scfactory"] = hits[:30]
    except Exception as e:
        report["scfactory"] = type(e).__name__ + ":" + str(e)[:80]


def _skillmgr_look(report):
    try:
        mods = [m for m in sys.modules if "skill" in m.lower() and ("mgr" in m.lower() or "manager" in m.lower() or "compmgr" in m.lower())]
        out = {"mods": mods[:20]}
        for mn in mods[:5]:
            m = sys.modules.get(mn)
            try: out[mn] = sorted([k for k in dir(m) if not k.startswith("_")])[:60]
            except Exception: pass
        # also search for modules referencing 'SkillComp_'
        hits = []
        for mn, mm in list(sys.modules.items()):
            if mm is None or not isinstance(mn, str): continue
            try: ns = vars(mm)
            except Exception: continue
            for k, v in list(ns.items())[:300]:
                co = getattr(v, "__code__", None)
                try:
                    if co is not None and any("SkillComp_" in str(x) for x in co.co_consts):
                        hits.append([mn, str(k)])
                except Exception:
                    pass
        out["hits"] = hits[:20]
        report["skillmgr"] = out
    except Exception as e:
        report["skillmgr"] = type(e).__name__ + ":" + str(e)[:80]


def _skillmgr_look2(report):
    try:
        out = {}
        mods = [m for m in sys.modules if "skill" in m.lower() and ("mgr" in m.lower() or "manager" in m.lower())]
        out["mods"] = mods[:20]
        hits = []
        for mn, mm in list(sys.modules.items()):
            if mm is None or not isinstance(mn, str): continue
            if "battleengine" not in mn: continue
            try: ns = vars(mm).keys()
            except Exception: continue
            for k in list(ns)[:300]:
                try:
                    v = vars(mm).get(k)
                    co = getattr(v, "__code__", None)
                    if co is not None and any("SkillComp_" in str(x) for x in co.co_consts):
                        hits.append([mn, str(k)])
                except Exception:
                    pass
        out["hits"] = hits[:20]
        # look at entity classes with skill-related attrs
        for mn in ("battleengine.entity.BattleEntity",):
            mm = sys.modules.get(mn)
            if mm is not None:
                for k in vars(mm).keys():
                    if "skill" in str(k).lower():
                        out.setdefault("ent_skill_attrs", []).append(k)
        report["skillmgr2"] = out
    except Exception as e:
        report["skillmgr2"] = type(e).__name__ + ":" + str(e)[:80]


def _be_skillcomp_look(report):
    try:
        m = sys.modules.get("battleengine.entity.BattleEntity")
        out = {}
        if m is not None:
            cls = getattr(m, "BattleEntity", None)
            v = vars(cls).get("SkillComp") if cls is not None else None
            out["type"] = str(type(v))
            try: out["repr"] = str(v)[:200]
            except Exception: pass
            try: out["attrs"] = [k for k in dir(v) if not k.startswith("__")][:60]
            except Exception as e: out["attrs_err"] = type(e).__name__
        report["beskillcomp"] = out
    except Exception as e:
        report["beskillcomp"] = type(e).__name__ + ":" + str(e)[:80]


def _battle_616_look(report):
    try:
        eng = _cur_battle_engine()
        out = {"eng": str(type(eng))[:60]}
        ents = getattr(eng, "entities", None) if eng is not None else None
        lst = list(ents.values()) if hasattr(ents, "values") else list(ents or [])
        out["n"] = len(lst)
        info = []
        e616 = None
        for e in lst[:20]:
            try:
                hid = getattr(e, "heroId", None)
                ks = []
                try: ks = [k for k in vars(e).keys() if "skill" in str(k).lower()][:15]
                except Exception: pass
                info.append([type(e).__name__, str(hid), ks])
                if str(hid) == "616":
                    e616 = e
            except Exception: pass
        out["ents"] = info
        if e616 is not None:
            try: out["v616"] = list(vars(e616).keys())[:60]
            except Exception: pass
            try: out["sk616"] = [k for k in dir(e616) if "skill" in k.lower()][:40]
            except Exception: pass
            try: out["sc616"] = str(getattr(e616, "SkillComp", None))[:200]
            except Exception: pass
        report["b616"] = out
    except Exception as e:
        report["b616"] = type(e).__name__ + ":" + str(e)[:80]


def _battle_616_look2(report):
    try:
        eng = _cur_battle_engine()
        ents = getattr(eng, "entities", None) if eng is not None else None
        lst = list(ents.values()) if hasattr(ents, "values") else list(ents or [])
        out = []
        for e in lst[:20]:
            d = {"cls": type(e).__name__}
            for k in ("heroId", "protoid", "protoId", "uid", "camp", "_heroId"):
                try: d[k] = str(getattr(e, k, None))[:30]
                except Exception: pass
            try: d["keys_sample"] = [k for k in vars(e).keys() if "hero" in str(k).lower() or "proto" in str(k).lower()][:20]
            except Exception: pass
            try: d["skill_attr"] = [k for k in vars(e).keys() if "skill" in str(k).lower()][:30]
            except Exception: pass
            out.append(d)
        report["b616b"] = out
    except Exception as e:
        report["b616b"] = type(e).__name__ + ":" + str(e)[:80]


def _battle_616_look3(report):
    try:
        eng = _cur_battle_engine()
        ents = getattr(eng, "entities", None) if eng is not None else None
        lst = list(ents.values()) if hasattr(ents, "values") else list(ents or [])
        out = {"n": len(lst), "rows": []}
        e616 = None
        for e in lst[:20]:
            d = {"cls": type(e).__name__}
            try:
                vv = vars(e)
                for k in ("protoid", "protoId", "heroId", "heroUid", "uid", "camp"):
                    if k in vv:
                        d[k] = str(vv[k])[:30]
                # find any field whose value is 616
                for k, v in list(vv.items())[:200]:
                    try:
                        if v == 616 or str(v) == "616":
                            d.setdefault("has616", []).append(str(k))
                    except Exception: pass
                d["keys"] = [str(x) for x in list(vv.keys())[:60]]
            except Exception as ex:
                d["err"] = type(ex).__name__
            out["rows"].append(d)
            if d.get("has616"):
                e616 = e
        if e616 is not None:
            try: out["v616_keys"] = [str(x) for x in list(vars(e616).keys())[:80]]
            except Exception: pass
            try: out["ad"] = str(getattr(e616, "_disableActivitySkill", None))[:60]
            except Exception: pass
        report["b616c"] = out
    except Exception as e:
        report["b616c"] = type(e).__name__ + ":" + str(e)[:80]


def _battle_616_look4(report):
    try:
        eng = _cur_battle_engine()
        ents = getattr(eng, "entities", None) if eng is not None else None
        lst = list(ents.values()) if hasattr(ents, "values") else list(ents or [])
        e616 = None
        for e in lst:
            try:
                if getattr(e, "protoid", None) == 616:
                    e616 = e; break
            except Exception: pass
        out = {}
        if e616 is not None:
            vv = vars(e616)
            out["names"] = [str(k) for k in vv.keys() if any(x in str(k).lower() for x in ("activity", "skill", "comp"))][:80]
            d = {}
            for k in list(vv.keys()):
                kl = str(k).lower()
                if "activity" in kl or "skill" in kl:
                    try: d[str(k)] = [type(vv[k]).__name__, str(vv[k])[:80]]
                    except Exception: pass
            out["vals"] = d
        report["b616d"] = out
    except Exception as e:
        report["b616d"] = type(e).__name__ + ":" + str(e)[:80]


def _battle_616_look5(report):
    try:
        eng = _cur_battle_engine()
        ents = getattr(eng, "entities", None) if eng is not None else None
        lst = list(ents.values()) if hasattr(ents, "values") else list(ents or [])
        e616 = None
        for e in lst:
            try:
                if getattr(e, "protoid", None) == 616:
                    e616 = e; break
            except Exception: pass
        out = {}
        if e616 is not None:
            smd = getattr(e616, "skillMapDict", None)
            out["smd_type"] = type(smd).__name__
            try: out["smd_keys"] = [str(k) for k in list(smd.keys())[:40]]
            except Exception: pass
            try: out["smd_val_type"] = type(list(smd.values())[0]).__name__ if smd else None
            except Exception: pass
            isk = getattr(e616, "initSkills", None)
            out["initSkills"] = str(isk)[:300] if not isinstance(isk, (list, tuple, dict)) else str(isk)[:300]
            try:
                sm = getattr(e616, "SkillMgrComp", None)
                out["skillmgr_attrs"] = [k for k in dir(sm) if "skill" in k.lower()][:40] if sm else None
            except Exception: pass
        try:
            bm = sys.modules.get("battleengine.SkillComp")
            bc = getattr(bm, "SkillComp", None)
            co = getattr(bc.__init__, "__code__", None)
            out["sc_init"] = list(co.co_varnames[:co.co_argcount])[:12] if co else None
        except Exception: pass
        report["b616e"] = out
    except Exception as e:
        report["b616e"] = type(e).__name__ + ":" + str(e)[:80]


def _skillmgr_sig(report):
    try:
        eng = _cur_battle_engine()
        ents = getattr(eng, "entities", None) if eng is not None else None
        lst = list(ents.values()) if hasattr(ents, "values") else list(ents or [])
        e616 = None
        for e in lst:
            try:
                if getattr(e, "protoid", None) == 616:
                    e616 = e; break
            except Exception: pass
        out = {}
        if e616 is not None:
            sm = getattr(e616, "SkillMgrComp", None)
            for k in ("addSkill", "createSkillComp", "add_soul_card_skill"):
                f = getattr(sm, k, None)
                co = getattr(f, "__code__", None)
                if co is not None:
                    out[k] = {"vars": list(co.co_varnames[:co.co_argcount])[:12], "names": list(co.co_names)[:25],
                               "consts": [str(c)[:40] for c in co.co_consts][:15]}
        report["smgj"] = out
    except Exception as e:
        report["smgj"] = type(e).__name__ + ":" + str(e)[:80]


def _add_nz_to_616(report):
    try:
        eng = _cur_battle_engine()
        ents = getattr(eng, "entities", None) if eng is not None else None
        lst = list(ents.values()) if hasattr(ents, "values") else list(ents or [])
        e616 = None
        for e in lst:
            try:
                if getattr(e, "protoid", None) == 616:
                    e616 = e; break
            except Exception: pass
        if e616 is None:
            report["addnz"] = "no 616"; return
        sm = getattr(e616, "SkillMgrComp", None)
        try:
            r = sm.addSkill(127172, 1)
            report["addnz"] = "addSkill ok " + str(r)[:60]
        except Exception as e:
            report["addnz"] = type(e).__name__ + ":" + str(e)[:120]
        try:
            report["smd"] = [str(k) for k in list(getattr(e616, "skillMapDict", {}).keys())[:20]]
        except Exception: pass
    except Exception as e:
        report["addnz"] = type(e).__name__ + ":" + str(e)[:80]


def _nz_battle_tick():
    try:
        eng = _cur_battle_engine()
        if eng is None:
            return
        if getattr(eng, "_nz_added", False):
            return
        ents = getattr(eng, "entities", None)
        lst = list(ents.values()) if hasattr(ents, "values") else list(ents or [])
        for e in lst:
            try:
                if getattr(e, "protoid", None) == 616:
                    sm = getattr(e, "SkillMgrComp", None)
                    if sm is not None:
                        sm.addSkill(127172, 1)
                        try: _clog("NZ battle addSkill 127172 to 616")
                        except Exception: pass
                        try: setattr(eng, "_nz_added", True)
                        except Exception: pass
                    return
            except Exception:
                pass
    except Exception:
        pass


def _ensure_nz_force():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_127172")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_127172")
            except Exception: return
        cls = getattr(m, "SkillComp_127172", None)
        if cls is None: return
        for fn in ("onAfterDoSkillCalc", "onBoutEnd"):
            f = getattr(cls, fn, None)
            if f is None or getattr(f, "__name__", "") == "_nz_force":
                continue
            def mk(f):
                def w(self, *a, **k):
                    try: self.dealt_damage_this_bout = False
                    except Exception: pass
                    r = f(self, *a, **k)
                    try: self.dealt_damage_this_bout = False
                    except Exception: pass
                    return r
                w.__name__ = "_nz_force"
                return w
            setattr(cls, fn, mk(f))
    except Exception:
        pass


def _ensure_nz_diag():
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_127172")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_127172")
            except Exception: return
        cls = getattr(m, "SkillComp_127172", None)
        if cls is None: return
        try:
            f = cls.onBoutBegin
            if getattr(f, "__name__", "") != "_nz_db":
                def w(self, *a, **k):
                    r = f(self, *a, **k)
                    try:
                        ent = getattr(self, "entity", None)
                        hid = getattr(ent, "heroId", None) or getattr(ent, "protoid", None)
                        be = getattr(self, "battleEngine", None)
                        flag = None
                        try: flag = getattr(be, self.get_first_act_flag_key())
                        except Exception: pass
                        _clog("NZB hid=%s mon=%s dmg=%s flag=%s" % (hid, getattr(self, "monitoring_first_act", None),
                                                                   getattr(self, "dealt_damage_this_bout", None), flag))
                    except Exception: pass
                    return r
                w.__name__ = "_nz_db"
                cls.onBoutBegin = w
        except Exception: pass
        try:
            f2 = cls.onBoutEnd
            if getattr(f2, "__name__", "") != "_nz_de":
                def w2(self, *a, **k):
                    try:
                        _clog("NZE before mon=%s dmg=%s" % (getattr(self, "monitoring_first_act", None),
                                                            getattr(self, "dealt_damage_this_bout", None)))
                    except Exception: pass
                    r = f2(self, *a, **k)
                    try: _clog("NZE after mon=%s" % getattr(self, "monitoring_first_act", None))
                    except Exception: pass
                    return r
                w2.__name__ = "_nz_de"
                cls.onBoutEnd = w2
        except Exception: pass
    except Exception:
        pass


def _nz_find_orig(f, name):
    for _ in range(300):
        try:
            q = getattr(f, "__qualname__", "") or ""
            if q.endswith("." + name) and "<locals>" not in q:
                return f
            nxt = None
            for c in (getattr(f, "__closure__", None) or ()):
                try: v = c.cell_contents
                except Exception: continue
                if callable(v):
                    n = getattr(v, "__name__", "") or ""
                    q2 = getattr(v, "__qualname__", "") or ""
                    if n.startswith("_nz") or n.startswith("_wrapped") or q2.endswith("." + name):
                        nxt = v; break
            if nxt is None or nxt is f:
                return f
            f = nxt
        except Exception:
            return f
    return f


def _ensure_nz_all(report=None):
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_127172")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_127172")
            except Exception: return
        cls = getattr(m, "SkillComp_127172", None)
        if cls is None: return
        if getattr(cls, "_nz_ver", 0) >= 6:
            return
        ob = _nz_find_orig(getattr(cls, "onBoutBegin", None), "onBoutBegin")
        oe = _nz_find_orig(getattr(cls, "onBoutEnd", None), "onBoutEnd")
        od = _nz_find_orig(getattr(cls, "onAfterDoSkillCalc", None), "onAfterDoSkillCalc")
        if ob is None or oe is None:
            return

        def wb(self, *a, **k):
            try:
                ent = getattr(self, "entity", None)
                hid = getattr(ent, "heroId", None)
                if hid is None: hid = getattr(ent, "protoid", None)
                if hid is not None:
                    try:
                        if int(hid) != 616:
                            return None
                    except Exception:
                        pass
                    else:
                        try:
                            be = getattr(self, "battleEngine", None)
                            if be is None:
                                be = getattr(ent, "battleEngine", None)
                            if be is not None:
                                setattr(be, self.get_first_act_flag_key(), False)
                        except Exception:
                            pass
            except Exception:
                pass
            r = ob(self, *a, **k)
            try:
                ent2 = getattr(self, "entity", None)
                hid2 = getattr(ent2, "heroId", None)
                if hid2 is None: hid2 = getattr(ent2, "protoid", None)
                if hid2 is not None and int(hid2) == 616:
                    extra = False
                    try: extra = bool(self.is_in_reversal_extra_turn())
                    except Exception: pass
                    if not extra:
                        self.monitoring_first_act = True
                        self.dealt_damage_this_bout = False
            except Exception:
                pass
            return r
        wb.__name__ = "_nz_all_begin"

        def we(self, *a, **k):
            try: self.dealt_damage_this_bout = False
            except Exception: pass
            r = oe(self, *a, **k)
            try: self.dealt_damage_this_bout = False
            except Exception: pass
            return r
        we.__name__ = "_nz_all_end"

        def wd(self, *a, **k):
            try: self.dealt_damage_this_bout = False
            except Exception: pass
            r = od(self, *a, **k)
            try: self.dealt_damage_this_bout = False
            except Exception: pass
            return r
        wd.__name__ = "_nz_all_dmg"

        cls.onBoutBegin = wb
        cls.onBoutEnd = we
        if od is not None:
            cls.onAfterDoSkillCalc = wd
        cls._nz_ver = 6
        try: _clog("NZ all hooks installed v4 (clean chain)")
        except Exception: pass
    except Exception:
        pass


def _sk15_look(report):
    try:
        sd = sys.modules.get("com.data.cdata.skin")
        d = sd.data
        row = d.get(15) or d.get("15")
        out = {}
        if row is not None:
            for f in ("id", "skin", "name", "item", "way", "buy"):
                try: out[f] = str(row.get(f))[:600]
                except Exception: pass
        report["sk15"] = out
    except Exception as e:
        report["sk15"] = type(e).__name__ + ":" + str(e)[:80]


def _sk15_own_look(report):
    try:
        p = _g().player1
        out = {}
        cur = getattr(p, "currency", None) or {}
        for cid in (410501, 410503, 410502, 410504):
            try: out[str(cid)] = str(cur.get(cid))
            except Exception: pass
            try: out["s" + str(cid)] = str(cur.get(str(cid)))
            except Exception: pass
        try: out["cur_keys_sample"] = [str(k) for k in list(cur.keys())[:20]]
        except Exception: pass
        # hero 15 skin
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) == 15:
                    out["h15"] = {"uid": u, "skinid": str(getattr(h, "skinid", None)),
                                  "skinList": str(getattr(h, "skinList", None))[:200],
                                  "attrs": [k for k in dir(h) if "skin" in k.lower()][:20]}
                    break
            except Exception: pass
        report["sk15own"] = out
    except Exception as e:
        report["sk15own"] = type(e).__name__ + ":" + str(e)[:80]


def _sk15_grant(report):
    try:
        p = _g().player1
        cur = getattr(p, "currency", None) or {}
        out = {}
        for cid in (410501, 410502, 410503, 410504):
            try:
                cur[cid] = 1
                out[str(cid)] = str(cur.get(cid))
            except Exception as e:
                out[str(cid)] = type(e).__name__
        try:
            h = sys.modules.get("com.utils.helpers")
            f = getattr(h, "hero_change_skin", None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out["hcs"] = list(co.co_varnames[:co.co_argcount])
        except Exception: pass
        report["sk15grant"] = out
    except Exception as e:
        report["sk15grant"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu_look(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if "cdata" not in mn: continue
            d = getattr(m, "data", None)
            try: it = d.items()
            except Exception: continue
            try:
                for k, v in it:
                    sv = str(v)
                    if "烁金之华" in sv or "金狮斩" in sv:
                        hits.append([mn, str(k), sv[:200]])
                        break
            except Exception: pass
        report["zidu"] = hits[:10]
    except Exception as e:
        report["zidu"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu2(report):
    try:
        m = sys.modules.get("com.data.cdata.currency")
        d = m.data
        names = ["烁金之华斩", "烁金之华策", "烁金之华盾",
                 "烁金之华武", "烁金之华垒", "烁金之雷契",
                 "金狮斩", "渊狮哮", "赤刃金魄", "耀刃金锋"]
        out = []
        for k, v in d.items():
            try:
                sv = str(v)
            except Exception:
                continue
            hit = [n for n in names if n in sv]
            if hit:
                out.append([str(k), hit[:2], sv[:160]])
        report["zidu2"] = out[:30]
    except Exception as e:
        report["zidu2"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu3(report):
    try:
        m = sys.modules.get("com.data.cdata.currency")
        d = m.data
        out = []
        for k, v in d.items():
            try: sv = str(v)
            except Exception: continue
            if ("烁金" in sv) or ("渊狮" in sv) or ("雷契" in sv):
                try: nm = v.get("name")
                except Exception: nm = None
                out.append([str(k), str(nm), sv[:120]])
        report["zidu3"] = out[:60]
    except Exception as e:
        report["zidu3"] = type(e).__name__ + ":" + str(e)[:80]


_ZIDU_IDS = [923051, 923050, 923049, 923047, 923046, 923045, 923044, 923041, 923040, 419103]


def _zidu_grant(report):
    try:
        p = _g().player1
        cur = getattr(p, "currency", None) or {}
        out = {}
        for cid in _ZIDU_IDS:
            try:
                cur[cid] = 1
                out[str(cid)] = str(cur.get(cid))
            except Exception as e:
                out[str(cid)] = type(e).__name__
        report["zidugrant"] = out
    except Exception as e:
        report["zidugrant"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu_equip_look(report):
    try:
        p = _g().player1
        out = {}
        out["attrs"] = [k for k in dir(p) if ("zidu" in k.lower() or "skill_effect" in k.lower() or ("effect" in k.lower() and "skill" in k.lower()))][:40]
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            if "skill_effect" in mn.lower() or "zidu" in mn.lower():
                hits.append(mn)
        out["mods"] = hits[:20]
        report["zidueq"] = out
    except Exception as e:
        report["zidueq"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu_eq2(report):
    try:
        out = {}
        for mn in ("ui.shop.skill_effect_new.SkillEffectEquipConfirmPanel",):
            m = sys.modules.get(mn)
            if m is None: continue
            for k, v in vars(m).items():
                if isinstance(v, type):
                    out[k] = [x for x in vars(v) if not x.startswith("__")][:40]
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            if "skill_effect" not in mn.lower(): continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:300]:
                co = getattr(v, "__code__", None)
                try:
                    if co is not None and any(("equip" in str(x).lower() or "set_skill_effect" in str(x).lower()) for x in co.co_names):
                        hits.append([mn, str(k)])
                except Exception: pass
        out["hits"] = hits[:20]
        report["zidueq2"] = out
    except Exception as e:
        report["zidueq2"] = type(e).__name__ + ":" + str(e)[:80]


def _pskill_names(report):
    try:
        p = _g().player1
        names = [k for k in dir(p) if "skill" in k.lower()]
        report["pskillnames"] = names[:200]
    except Exception as e:
        report["pskillnames"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu_eq3(report):
    try:
        out = {}
        m = sys.modules.get("ui.shop.skill_effect_new.SkillEffectEquipConfirmPanel")
        if m is not None:
            for k, v in vars(m).items():
                if isinstance(v, type) and "Confirm" in k:
                    out[k] = [x for x in vars(v) if not x.startswith("__")][:60]
                    for x in vars(v):
                        vv = getattr(v, x, None)
                        co = getattr(vv, "__code__", None)
                        if co is not None and any(("call" in str(n) or "rpc" in str(n).lower() or "equip" in str(n).lower() or "use" in str(n).lower()) for n in co.co_names):
                            out[k + "." + str(x)] = [str(n) for n in co.co_names][:30]
        report["zidueq3"] = out
    except Exception as e:
        report["zidueq3"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu_rpc_find(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            if "skill_effect" not in mn.lower(): continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:300]:
                co = getattr(v, "__code__", None)
                if co is None: continue
                cs = [str(x) for x in co.co_consts]
                if any("skill_effect" in x.lower() for x in cs) or any("skill_effect" in str(n).lower() for n in co.co_names):
                    hits.append([mn, str(k), [x[:60] for x in cs if "effect" in x.lower()][:5]])
        report["zidurpcfind"] = hits[:30]
    except Exception as e:
        report["zidurpcfind"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu_eq4(report):
    try:
        out = {}
        m = sys.modules.get("ui.shop.skill_effect_new.SkillEffectEquipConfirmPanel")
        c = getattr(m, "SkillEffectEquipConfirmPanel", None) if m else None
        if c is not None:
            for x in ("on_click_apply_left", "on_click_apply_right", "_fire_and_close"):
                f = getattr(c, x, None)
                co = getattr(f, "__code__", None)
                if co is not None:
                    out[x] = {"names": [str(n) for n in co.co_names][:40], "consts": [str(v)[:60] for v in co.co_consts][:20]}
        report["zidueq4"] = out
    except Exception as e:
        report["zidueq4"] = type(e).__name__ + ":" + str(e)[:80]


def _zidu_callers(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            if "skill_effect" not in mn.lower(): continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:400]:
                co = getattr(v, "__code__", None)
                try:
                    if co is not None and ("SkillEffectEquipConfirmPanel" in str(co.co_names) or "_on_apply_left_cb" in str(co.co_names)):
                        hits.append([mn, str(k), [str(n) for n in co.co_names if "cb" in str(n).lower() or "apply" in str(n).lower()][:10]])
                except Exception: pass
        report["ziducallers"] = hits[:20]
    except Exception as e:
        report["ziducallers"] = type(e).__name__ + ":" + str(e)[:80]


def _yysusing_look(report):
    try:
        p = _g().player1
        out = {}
        for k in ("requestSetYYSUsingSkill", "onSetYYSUsingSkill", "requestSetMultiYYSUsingSkill"):
            f = getattr(p, k, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[k] = {"vars": list(co.co_varnames[:co.co_argcount]), "names": [str(n) for n in co.co_names][:30],
                           "consts": [str(c)[:50] for c in co.co_consts][:20]}
        report["yysusing"] = out
    except Exception as e:
        report["yysusing"] = type(e).__name__ + ":" + str(e)[:80]


def _yys_using_state(report):
    try:
        p = _g().player1
        out = {}
        out["names"] = [k for k in dir(p) if ("using" in k.lower() or (("yys" in k.lower()) and ("skill" in k.lower())))]
        for k in out["names"]:
            try:
                v = getattr(p, k)
                if not callable(v):
                    out[k] = str(v)[:300]
            except Exception:
                pass
        try:
            out["yys_skills"] = str(getattr(p, "yys_skill_list", None))[:300]
        except Exception:
            pass
        report["yysusingstate"] = out
    except Exception as e:
        report["yysusingstate"] = type(e).__name__ + ":" + str(e)[:80]


def _yzg15_look(report):
    try:
        m = sys.modules.get("ui.shop.SkillEffectShopPanel")
        t = getattr(m, "DATA_YAO_SHOP", None)
        d = getattr(t, "data", None)
        out = {"n": None, "rows": []}
        if d is not None:
            out["n"] = len(d)
            for k, spec in list(d.items()):
                try:
                    if spec.get("hero_id") != 15:
                        continue
                    out["rows"].append([str(k), str(spec.get("name"))[:40], str(spec.get("deco_series_type")),
                                        str(spec.get("skill_id")), str(spec.get("item_id")),
                                        str(sorted(list(spec.keys())))[:300]])
                except Exception:
                    pass
        report["yzg15"] = out
    except Exception as e:
        report["yzg15"] = type(e).__name__ + ":" + str(e)[:80]


def _yzg15_detail(report):
    try:
        m = sys.modules.get("ui.shop.SkillEffectShopPanel")
        d = getattr(getattr(m, "DATA_YAO_SHOP", None), "data", None) or {}
        out = {}
        for sid in (923040, 923041, 923044, 923045, 923046, 923047, 923048, 923049, 923050, 923051, 923054, 1030004):
            spec = d.get(sid)
            if spec is None: continue
            o = {}
            for k in ("action_replace", "toushe_sfx", "toushebaozha_sfx", "skillid_map_sfxsdata", "buffid_map_sfxsdata",
                      "include_skill", "skill_id", "deco_series_type", "type", "name", "desc"):
                try: o[k] = str(spec.get(k))[:400]
                except Exception: pass
            out[str(sid)] = o
        report["yzg15d"] = out
    except Exception as e:
        report["yzg15d"] = type(e).__name__ + ":" + str(e)[:80]


def _skill_yzg_base(report):
    try:
        d = sys.modules.get("com.data.cdata.skill").data
        out = {}
        for sid in (1501, 1502, 1503, 1504, 1506, 1507, 9101):
            row = None
            for lv in (1, 2, 3, -1):
                row = d.get((sid, lv, -1))
                if row: break
            if row is None: continue
            o = {}
            for k in row.keys():
                kl = str(k).lower()
                if "sfx" in kl or "yao" in kl or "action" in kl or "anim" in kl:
                    try: o[str(k)] = str(row.get(k))[:200]
                    except Exception: pass
            out[str(sid)] = o
        report["skyzg"] = out
    except Exception as e:
        report["skyzg"] = type(e).__name__ + ":" + str(e)[:80]


def _sk152_dump(report):
    try:
        d = sys.modules.get("com.data.cdata.skill").data
        out = {}
        for sid in (1501, 1502, 1503, 1504, 1507, 9101):
            got = []
            for lv in (1, 2, 3, 4, 5, -1, 0):
                r = d.get((sid, lv, -1))
                if r is not None:
                    try: ks = list(r.keys())
                    except Exception: ks = []
                    got.append([lv, len(ks), [str(x) for x in ks][:25]])
            out[str(sid)] = got[:3]
        report["sk152"] = out
    except Exception as e:
        report["sk152"] = type(e).__name__ + ":" + str(e)[:80]


def _sk152_sfx(report):
    try:
        d = sys.modules.get("com.data.cdata.skill").data
        out = {}
        for sid in (1501, 1502, 1503, 1504, 1507, 9101, 1506):
            r = d.get((sid, 2, -1))
            if r is None: continue
            o = {}
            for k in r.keys():
                kl = str(k).lower()
                if "sfx" in kl or "s_action" in kl or "skillAction" == str(k) or "action" in kl:
                    try: o[str(k)] = str(r.get(k))[:300]
                    except Exception: pass
            out[str(sid)] = o
        report["sk152sfx"] = out
    except Exception as e:
        report["sk152sfx"] = type(e).__name__ + ":" + str(e)[:80]


def _yzg15_enter(report):
    try:
        m = sys.modules.get("ui.shop.SkillEffectShopPanel")
        d = getattr(getattr(m, "DATA_YAO_SHOP", None), "data", None) or {}
        out = {}
        for sid in (1030004, 923040, 923041):
            spec = d.get(sid)
            if spec is None: continue
            o = {}
            for k, v in spec.items():
                try: o[str(k)] = str(v)[:300]
                except Exception: pass
            out[str(sid)] = o
        report["yzg15enter"] = out
    except Exception as e:
        report["yzg15enter"] = type(e).__name__ + ":" + str(e)[:80]


def _summon_skill_look(report):
    try:
        d = sys.modules.get("com.data.cdata.skill").data
        out = []
        for k, r in list(d.items()):
            try:
                if r.get("skillAction") == "summon":
                    o = {"key": str(k), "skill_name": str(r.get("skill_name"))[:30]}
                    for f in ("toushe_sfx", "toushebaozha_sfx", "sfxs_data", "hit_point_sfx", "common_sfx"):
                        o[f] = str(r.get(f))[:300]
                    out.append(o)
            except Exception:
                pass
        report["summonskill"] = out[:15]
    except Exception as e:
        report["summonskill"] = type(e).__name__ + ":" + str(e)[:80]


def _sfx_sig(report):
    try:
        H = sys.modules.get("com.utils.helpers")
        f = getattr(H, "createSfxAsync", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            report["sfxsig"] = {"vars": list(co.co_varnames[:co.co_argcount + min(3, co.co_kwonlyargcount)]),
                                "names": [str(x) for x in co.co_names][:30]}
    except Exception as e:
        report["sfxsig"] = type(e).__name__ + ":" + str(e)[:80]


def _yzg_state_look(report):
    try:
        out = {}
        m = sys.modules.get("entities.components.AnimComp")
        c = getattr(m, "AnimComp", None) if m else None
        out["anim_name"] = getattr(getattr(c, "_rawPlayAnim", None), "__name__", None)
        g = _g()
        out["map_n"] = len(getattr(g, "_YZG_SFX_MAP", None) or {})
        out["map_ver"] = getattr(g, "_yzg_sfx_map_ver", None)
        H = sys.modules.get("com.utils.helpers")
        out["sfx_name"] = getattr(getattr(H, "createSfxAsync", None), "__name__", None)
        report["yzgstate"] = out
    except Exception as e:
        report["yzgstate"] = type(e).__name__ + ":" + str(e)[:80]


def _sfx_callers(report):
    try:
        hits = []
        for mn, m in list(sys.modules.items()):
            if m is None or not isinstance(mn, str): continue
            try: ns = vars(m)
            except Exception: continue
            for k, v in list(ns.items())[:400]:
                co = getattr(v, "__code__", None)
                try:
                    if co is not None and "createSfxAsync" in co.co_names:
                        hits.append([mn, str(k), [str(x) for x in co.co_names][:40],
                                     [str(x)[:80] for x in co.co_consts][:15]])
                except Exception:
                    pass
        report["sfxcallers"] = hits[:12]
    except Exception as e:
        report["sfxcallers"] = type(e).__name__ + ":" + str(e)[:80]


def _sfx_callers2(report):
    hits = []
    for mn in list(sys.modules.keys()):
        try:
            m = sys.modules.get(mn)
            if m is None or not isinstance(mn, str): continue
            ns = vars(m)
            items = list(ns.items())[:400]
        except Exception:
            continue
        for k, v in items:
            try:
                co = getattr(v, "__code__", None)
                if co is not None and "createSfxAsync" in co.co_names:
                    hits.append([mn, str(k), [str(x) for x in co.co_names][:40]])
            except Exception:
                continue
    report["sfxcallers2"] = hits[:12]


def _bind_sfx_sig(report):
    try:
        H = sys.modules.get("com.utils.helpers")
        out = {}
        for fn in ("bind_some_sfx_on_anim", "bind_some_sfx_on_anim_with_data", "special_effect_model_change"):
            f = getattr(H, fn, None)
            co = getattr(f, "__code__", None)
            if co is not None:
                out[fn] = {"vars": list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])[:15],
                           "names": [str(x) for x in co.co_names][:30]}
        report["bindsfxsig"] = out
    except Exception as e:
        report["bindsfxsig"] = type(e).__name__ + ":" + str(e)[:80]


def _semc_callers(report):
    hits = []
    for mn in list(sys.modules.keys()):
        try:
            m = sys.modules.get(mn)
            ns = vars(m)
            items = list(ns.items())[:400]
        except Exception:
            continue
        for k, v in items:
            try:
                co = getattr(v, "__code__", None)
                if co is not None and "special_effect_model_change" in co.co_names:
                    hits.append([mn, str(k), [str(x) for x in co.co_names][:30],
                                 [str(x)[:60] for x in co.co_consts][:12]])
            except Exception:
                continue
    report["semccallers"] = hits[:10]


def _ase_sig(report):
    try:
        H = sys.modules.get("com.utils.helpers")
        out = {}
        f = getattr(H, "apply_special_effect", None)
        co = getattr(f, "__code__", None)
        if co is not None:
            out["vars"] = list(co.co_varnames[:co.co_argcount + co.co_kwonlyargcount])[:20]
            out["names"] = [str(x) for x in co.co_names][:30]
            out["consts"] = [str(x)[:60] for x in co.co_consts][:20]
        report["asesig"] = out
    except Exception as e:
        report["asesig"] = type(e).__name__ + ":" + str(e)[:80]


def _h15_special_look(report):
    try:
        p = _g().player1
        out = {}
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) == 15:
                    out["keys"] = [k for k in dir(h) if ("special" in k.lower() or "effect" in k.lower() or "skin" in k.lower())][:30]
                    for k in out["keys"]:
                        try: out[k] = str(getattr(h, k))[:200]
                        except Exception: pass
                    break
            except Exception: pass
        report["h15special"] = out
    except Exception as e:
        report["h15special"] = type(e).__name__ + ":" + str(e)[:80]


_YZG15_SPECIAL = [923040, 923041, 923044, 923045, 923046, 923047, 923049, 923050, 923051, 1030004]


def _h15_special_tick():
    try:
        p = _g().player1
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) != 15:
                    continue
                cur = list(getattr(h, "special_effect", None) or [])
                curset = set(int(x) if str(x).isdigit() else x for x in cur)
                if curset != set(_YZG15_SPECIAL):
                    h.special_effect = list(_YZG15_SPECIAL)
                    try: _clog("H15 special_effect set 12")
                    except Exception: pass
            except Exception:
                pass
    except Exception:
        pass


def _ensure_nz_finaldiag(report=None):
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_127172")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_127172")
            except Exception: return
        cls = getattr(m, "SkillComp_127172", None)
        if cls is None: return
        f = getattr(cls, "onFinalSkillCalc", None)
        if f is None or getattr(f, "__name__", "") == "_nz_final_diag":
            return
        def w(self, *a, **k):
            try:
                ex = None
                try: ex = self.is_in_reversal_extra_turn()
                except Exception as e: ex = "E:" + type(e).__name__
                _clog("NZF extra=%s dmg=%s" % (ex, getattr(self, "in_this_skill_dmg", None)))
            except Exception:
                pass
            r = f(self, *a, **k)
            return r
        w.__name__ = "_nz_final_diag"
        cls.onFinalSkillCalc = w
    except Exception:
        pass


def _nz_hooks_look(report):
    try:
        m = sys.modules.get("battleengine.skill.SkillComp_127172")
        out = {"mod": m is not None}
        if m is not None:
            cls = getattr(m, "SkillComp_127172", None)
            for n in ("onBoutBegin", "onBoutEnd", "onAfterDoSkillCalc", "onFinalSkillCalc", "onWhenDoSkillCalc"):
                out[n] = getattr(getattr(cls, n, None), "__name__", None)
        report["nzhooks"] = out
    except Exception as e:
        report["nzhooks"] = type(e).__name__ + ":" + str(e)[:80]


def _ensure_nz_diag2(report=None):
    try:
        import importlib
        m = sys.modules.get("battleengine.skill.SkillComp_127172")
        if m is None:
            try: m = importlib.import_module("battleengine.skill.SkillComp_127172")
            except Exception: return
        cls = getattr(m, "SkillComp_127172", None)
        if cls is None:
            _clog("DIAG2 no cls"); return
        _clog("DIAG2 start fv=%s fw=%s" % (getattr(getattr(cls, "is_valid_single_skill_dmg", None), "__name__", None),
                                            getattr(getattr(cls, "onWhenDoSkillCalc", None), "__name__", None)))
        fv = getattr(cls, "is_valid_single_skill_dmg", None)
        if fv is not None and getattr(fv, "__name__", "") != "_nz_vdiag":
            def vw(self, *a, **k):
                r = None
                try:
                    r = fv(self, *a, **k)
                    _clog("NZV valid=%s args=%s" % (r, str(a)[:100]))
                except Exception as e:
                    _clog("NZV err %s:%s" % (type(e).__name__, str(e)[:80]))
                    raise
                return r
            vw.__name__ = "_nz_vdiag"
            cls.is_valid_single_skill_dmg = vw
        fw = getattr(cls, "onWhenDoSkillCalc", None)
        if fw is not None and getattr(fw, "__name__", "") != "_nz_wdiag":
            def ww(self, *a, **k):
                try:
                    _clog("NZW call args=%s" % (str(a)[:100],))
                except Exception:
                    pass
                return fw(self, *a, **k)
            ww.__name__ = "_nz_wdiag"
            cls.onWhenDoSkillCalc = ww
        _clog("DIAG2 done fv=%s fw=%s" % (getattr(getattr(cls, "is_valid_single_skill_dmg", None), "__name__", None),
                                          getattr(getattr(cls, "onWhenDoSkillCalc", None), "__name__", None)))
    except Exception as e:
        try: _clog("DIAG2 err %s:%s" % (type(e).__name__, str(e)[:100]))
        except Exception: pass


def _h616_skills_look(report):
    try:
        p = _g().player1
        out = {}
        for u, h in (getattr(p, "heroes", None) or {}).items():
            try:
                if int(getattr(h, "heroId", 0) or 0) == 616:
                    for k in ("skillList", "selectSkills", "usingCards"):
                        try: out[k] = str(getattr(h, k))[:400]
                        except Exception: pass
                    out["keys"] = [k for k in dir(h) if "skill" in k.lower()][:20]
                    break
            except Exception: pass
        report["h616skills"] = out
    except Exception as e:
        report["h616skills"] = type(e).__name__ + ":" + str(e)[:80]


def _heroskills_sig(report):
    try:
        m = sys.modules.get("battleengine.comps.SkillMgrComp")
        out = {"mod": m is not None}
        if m is None:
            mods = [x for x in sys.modules if "SkillMgrComp" in x]
            out["mods"] = mods[:5]
        else:
            cls = getattr(m, "SkillMgrComp", None)
            if cls is not None:
                for fn in ("_getHeroSkills", "createSkillComp"):
                    f = getattr(cls, fn, None)
                    co = getattr(f, "__code__", None)
                    if co is not None:
                        out[fn] = {"vars": list(co.co_varnames[:co.co_argcount])[:12], "names": [str(x) for x in co.co_names][:25],
                                   "consts": [str(x)[:50] for x in co.co_consts][:15]}
        report["heroskillsig"] = out
    except Exception as e:
        report["heroskillsig"] = type(e).__name__ + ":" + str(e)[:80]


def _nz_splash_100_tick():
    try:
        d = sys.modules.get("com.data.cdata.skill").data
        n = 0
        for k in list(d.keys()):
            try:
                if int(k[0]) == 127172:
                    row = d.get(k)
                    if row is not None and "param2" in row:
                        try:
                            row["param2"] = 1.0
                            n += 1
                        except Exception:
                            pass
            except Exception:
                pass
        g = _g()
        if n and not getattr(g, "_NZ_SPLASH100", False):
            setattr(g, "_NZ_SPLASH100", True)
            try: _clog("NZ splash param2 -> 1.0 rows=%d" % n)
            except Exception: pass
    except Exception:
        pass
