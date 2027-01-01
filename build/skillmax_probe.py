import sys, os, json, importlib.util

_c = sys.modules.get("_cbg_probe_cache")
if _c is None:
    _c = sys.modules["_cbg_probe_cache"] = {}

def _load(support_dir):
    p = os.path.join(support_dir, "hot", "persist_cbg.py")
    m = sys.modules.get("persist_cbg")
    try:
        mt = os.path.getmtime(p)
    except Exception:
        return m
    if m is not None and getattr(m, "_FILE_MTIME", None) == mt:
        return m
    try:
        spec = importlib.util.spec_from_file_location("persist_cbg", p)
        m2 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m2)
        m2._FILE_MTIME = mt
        sys.modules["persist_cbg"] = m2
        return m2
    except Exception:
        return m

def _stage(support_dir):
    sp = os.path.join(support_dir, "stage.json")
    try:
        s = os.stat(sp)
        sig = (s.st_mtime_ns, s.st_size)
    except Exception:
        return
    if _c.get("stage_sig") == sig:
        return
    _c["stage_sig"] = sig
    try:
        cfg = json.loads(open(sp, "r", encoding="utf-8").read()) if os.path.isfile(sp) else {}
    except Exception:
        cfg = {}
    funcs = cfg.get("funcs") or []
    report = {}
    m = sys.modules.get("persist_cbg")
    for nm in funcs:
        fn = globals().get(nm) or (getattr(m, nm, None) if m is not None else None)
        if callable(fn):
            try:
                fn(report)
            except Exception as e:
                report[nm] = {"err": type(e).__name__ + ":" + str(e)[:80]}
    try:
        with open(os.path.join(support_dir, "stage_out.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, default=str)
    except Exception:
        pass

def probe(resource_dir, support_dir, identity):
    try:
        m = _load(support_dir)
        if m is not None:
            m._LTR_PROBE_FN = probe
            m._LTR_PROBE_ARGS = (resource_dir, support_dir, identity)
        if m is not None:
            m._SUPDIR = support_dir
            m._RESDIR = resource_dir
            _obs = False
            try:
                _obs = m._observe_mode()
            except Exception:
                _obs = False
            if not _obs:
                try:
                    m._auto_hero_tick()
                except Exception:
                    pass
                try:
                    m._suitnew_tick()
                except Exception:
                    pass
                try:
                    m._yys_apply()
                except Exception:
                    pass
                try:
                    m._equip_local_hook()
                except Exception:
                    pass
                try:
                    m._equip_state_restore()
                except Exception:
                    pass
                try:
                    m._pr_autoheal()
                except Exception:
                    pass
                try:
                    m._guihuo_own_tick()
                except Exception:
                    pass
                try:
                    m._pvp_panel_patch()
                except Exception:
                    pass
                try:
                    m._pvp_forge_hook()
                except Exception:
                    pass
                try:
                    m._pvp_start_tick()
                except Exception:
                    pass
                try:
                    m._pvp_forge_instance_hook()
                except Exception:
                    pass
                try:
                    m._pvp_auto_tick()
                except Exception:
                    pass
                try:
                    m._pvp_auto2_tick()
                except Exception:
                    pass
                try:
                    m._pvp_auto2_rpc_hook()
                except Exception:
                    pass
                try:
                    m.mz_tick()
                except Exception:
                    pass
                try:
                    m._mz_rpc_hook()
                except Exception:
                    pass
                try:
                    m._floor_tick()
                except Exception:
                    pass
                try:
                    m._floor_rpc_hook()
                except Exception:
                    pass
                try:
                    m._hunling_follow_hook()
                except Exception:
                    pass
                try:
                    m._hunling_follow_set_tick()
                except Exception:
                    pass
                try:
                    m._hunling_use_prefabteam_hook()
                except Exception:
                    pass
            try:
                m._callrec_on()
            except Exception:
                pass
            try:
                m._rpc_in_hook()
            except Exception:
                pass
            try:
                m._rpc_out_hook()
            except Exception:
                pass
            try:
                m._rpc_out_class_hook()
            except Exception:
                pass
            try:
                m._algodata_dump_log()
            except Exception:
                pass
            try:
                m._give_hunling_tick()
            except Exception:
                pass
            try:
                m._hunling_assign_tick()
            except Exception:
                pass
            try:
                m._hunling_info_hook()
            except Exception:
                pass

    except Exception:
        pass
    try:
        _stage(support_dir)
    except Exception:
        pass
