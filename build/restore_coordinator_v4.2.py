"""Cold-start coordinator for the two pinned, unchanged local trial runtimes.

Call step() on the game's Python/main thread after the interpreter is ready.
This file does not arrange native loading, acquire the GIL, import game modules,
or establish that a registered hook affects a current battle.  All runtime scope
guards remain in the original payloads.  Host tests use test-only mock payloads.

Once ``settled`` is true the native caller may stop polling.  Settings or the
DISABLE_AUTO_RESTORE sentinel changed afterwards are observed only by another
explicit call, or on the next process launch.  No persistent watcher is added.
"""

import hashlib
import json
import os
import re
import sys
import tempfile
import types


VERSION = "4.2.0-roster-inject"
SCHEMA_VERSION = 1
TARGET = 0.0
MAX_JSON_BYTES = 65536
MAX_SOURCE_BYTES = 262144

_SPECS = {
    "crit": {
        "filename": "crit_all_modes_runtime.py",
        "module_name": "__solo_stability_23__",
        "sha256": "cf8e338460a11f235b688afc67274ef4bfd66555de3efc0789f8372cd4e51e56",
        "status": "status",
        "stop": "disable",
    },
    "appearance": {
        "filename": "appearance.py",
        "module_name": "__solo_visual_local_v1__",
        "sha256": "a9168c6741aedcb01c5ef7a8442a24752d09e37cbbe70cf8b785eac4a630a614",
        "status": "state",
        "stop": "restore",
    },
    "roster": {
        "filename": "roster_inject.py",
        "module_name": "__solo_roster_inject_v1__",
        "sha256": "f2168f05831defece26b77d30c0b332b526806b56bb9e692566889732baedd81",
        "status": "status",
        "stop": "disable",
    },
}

_API_NAMES = {
    "crit": ("enable", "disable", "status", "_current_context", "_plans"),
    "appearance": ("begin", "restore", "state"),
    "roster": ("enable", "disable", "status", "discover", "apply_now", "_current_context"),
}
_ACTIVE_FLAG = {"crit": "_ARMED", "appearance": "_ON", "roster": "_ARMED"}
_RECORDS_FLAG = {"crit": "_REGISTRY", "appearance": "_EDITS", "roster": "_INJECTED"}
_APPEARANCE_MODULES = (
    "Globals", "entities.PlayerEntity", "entities.NPCEntity", "entities.components.AnimComp", "entities.BattleRender", "entities.SlaveEntity",
    "com.utils.helpers", "ui.shop.SkillEffectShopPanel",
    "scenemembers.BattleSceneBase", "com.data.cdata.skin",
    "com.data.cdata.character", "ui.common_ui_logic.battle_ui_logic",
)
_APPEARANCE_HOOKS = {"_setModelName", "_rawPlayAnim", "createSfxAsync", "attr_entityAttr", "select_theme_cls", "get_res_id_cls", "sceneSfxOnceLoadedCb"}
_ENABLE_WAIT_REASONS = {
    "no_confirmed_friendly_shikigami", "battle_not_started",
    "current_scene_unavailable", "current_battle_renderer_unavailable",
}
_SETTINGS_KEYS = {
    "schema_version", "app_identity", "auto_restore", "crit_enabled",
    "target", "appearance_enabled", "roster_enabled", "roster_targets",
}
_LEGACY_SETTINGS_KEYS = _SETTINGS_KEYS - {"roster_enabled", "roster_targets"}
_BINDING = None
_BUSY = False
_FAILURES = {}
_LAST_STATUS_BYTES = None
_WRITE_INHIBIT = False


class _Stop(Exception):
    pass


def _require(value, reason):
    if not value:
        raise _Stop(reason)


def _reason(error, prefix):
    return str(error) if isinstance(error, _Stop) else prefix + ":" + type(error).__name__


def _identity(value):
    _require(type(value) is dict and set(value) == {"bundle_id", "executable_uuid"},
             "app_identity_schema_mismatch")
    bundle = value["bundle_id"]
    exe_uuid = value["executable_uuid"]
    _require(type(bundle) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,254}", bundle),
             "bundle_id_invalid")
    _require(type(exe_uuid) is str and re.fullmatch(
        r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", exe_uuid),
        "executable_uuid_invalid")
    return {"bundle_id": bundle, "executable_uuid": exe_uuid.upper()}


def _bind(resource_dir, support_dir, app_identity):
    global _BINDING
    _require(type(resource_dir) is str and os.path.isabs(resource_dir),
             "resource_dir_must_be_absolute")
    _require(type(support_dir) is str and os.path.isabs(support_dir),
             "support_dir_must_be_absolute")
    resource_dir = os.path.realpath(resource_dir)
    support_dir = os.path.realpath(support_dir)
    _require(resource_dir != support_dir, "resource_and_support_must_differ")
    identity = _identity(app_identity)
    binding = (resource_dir, support_dir, identity["bundle_id"], identity["executable_uuid"])
    _require(_BINDING is None or _BINDING == binding, "coordinator_binding_changed_restart_required")
    _require(os.path.isdir(resource_dir), "resource_directory_missing")
    os.makedirs(support_dir, mode=0o700, exist_ok=True)
    _require(os.path.isdir(support_dir), "support_directory_unavailable")
    _BINDING = binding
    return resource_dir, support_dir, identity


def _read_bytes(path, limit):
    with open(path, "rb") as stream:
        data = stream.read(limit + 1)
    _require(len(data) <= limit, "file_size_limit_exceeded")
    return data


def _read_json(path):
    return json.loads(_read_bytes(path, MAX_JSON_BYTES).decode("utf-8"))


def _json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def _atomic_json(path, value):
    data = _json_bytes(value)
    _require(len(data) <= MAX_JSON_BYTES, "json_output_size_limit_exceeded")
    fd, temporary = tempfile.mkstemp(prefix=".restore-", suffix=".tmp", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _migrate_settings(settings):
    """Fill roster keys on documents written before the roster feature existed."""
    if type(settings) is not dict or set(settings) == _SETTINGS_KEYS:
        return settings
    if set(settings) == _LEGACY_SETTINGS_KEYS:
        merged = dict(settings)
        merged["roster_enabled"] = False
        merged["roster_targets"] = []
        return merged
    return settings


def _validate_settings(settings, identity):
    _require(type(settings) is dict and set(settings) == _SETTINGS_KEYS,
             "settings_schema_mismatch")
    _require(type(settings["schema_version"]) is int and settings["schema_version"] == SCHEMA_VERSION,
             "settings_version_unsupported")
    _require(_identity(settings["app_identity"]) == identity, "settings_app_identity_mismatch")
    for key in ("auto_restore", "crit_enabled", "appearance_enabled", "roster_enabled"):
        _require(type(settings[key]) is bool, key + "_must_be_boolean")
    targets = settings["roster_targets"]
    _require(type(targets) is list and len(targets) <= 6, "roster_targets_invalid")
    _require(all(type(item) is int and 0 < item < 10 ** 9 for item in targets),
             "roster_targets_must_be_positive_ints")
    # Read the old startup flag without applying any legacy bonuses.
    if settings.get("target")==0.95:settings=dict(settings,target=0.0)
    _require(type(settings["target"]) is float and settings["target"] == TARGET,
             "nonzero_default_disabled")
    return dict(settings, app_identity=dict(settings["app_identity"]))


def _settings(resource_dir, support_dir, identity):
    path = os.path.join(support_dir, "settings.json")
    if os.path.lexists(path):
        raw = _read_json(path)
        saved = _validate_settings(_migrate_settings(raw), identity)
        if saved != raw:
            _atomic_json(path, saved)
        # Only migrate a previous, matching solo-only configuration once.
        marker = os.path.join(support_dir, "appearance-schema-1.json")
        if not os.path.lexists(marker) and saved["auto_restore"]:
            if not saved["appearance_enabled"]:
                saved = dict(saved, appearance_enabled=True)
                _atomic_json(path, saved)
            _atomic_json(marker, {"migrated": True})
        return saved
    seed = _validate_settings(_migrate_settings(
        _read_json(os.path.join(resource_dir, "settings.seed.json"))), identity)
    _atomic_json(path, seed)
    _atomic_json(os.path.join(support_dir,"appearance-schema-1.json"), {"migrated": True})
    return seed


def _report(desired, state, reason, registered=False, **extra):
    result = {"desired": bool(desired), "state": state, "reason": reason,
              "registered": bool(registered)}
    result.update(extra)
    return result


def _module(feature):
    spec = _SPECS[feature]
    module = sys.modules.get(spec["module_name"])
    if module is None:
        return None
    _require(isinstance(module, types.ModuleType), "existing_module_not_ModuleType")
    namespace = vars(module)
    markers = [namespace[name] for name in ("_LOADED_PAYLOAD_SHA256", "_hash") if name in namespace]
    _require(bool(markers) and all(value == spec["sha256"] for value in markers),
             "existing_module_hash_unknown_or_mismatch_restart_required")
    for name in _API_NAMES[feature]:
        _require(callable(namespace.get(name)), "existing_module_api_missing:" + name)
    if feature == "crit":
        _require(namespace.get("_CRIT_ALL_MODES_MODULE_LOADED") is True,
                 "crit_module_definition_incomplete")
    return module


def _load(feature, resource_dir):
    old = _module(feature)
    if old is not None:
        return old
    spec = _SPECS[feature]
    path = os.path.join(resource_dir, spec["filename"])
    source = _read_bytes(path, MAX_SOURCE_BYTES)
    _require(hashlib.sha256(source).hexdigest() == spec["sha256"],
             "payload_source_sha256_mismatch")
    module = types.ModuleType(spec["module_name"])
    module.__file__ = path
    module.__package__ = ""
    # Definitions are executed only in the real game interpreter.  The host
    # regression suite replaces the pins with tiny, test-only mock payloads.
    try:
        exec(compile(source, spec["filename"], "exec"), vars(module), vars(module))
        module._LOADED_PAYLOAD_SHA256 = spec["sha256"]
        if feature == "appearance":
            module._hash = spec["sha256"]
        _require(spec["module_name"] not in sys.modules, "module_appeared_during_load")
        sys.modules[spec["module_name"]] = module
        _module(feature)
        return module
    except Exception:
        if sys.modules.get(spec["module_name"]) is module:
            sys.modules.pop(spec["module_name"], None)
        raise


def _observe(feature, module):
    """Stable registration fields only; discard counters, IDs and observations."""
    value = getattr(module, _SPECS[feature]["status"])()
    _require(type(value) is dict, "runtime_status_not_dict")
    if feature == "crit":
        _require(value.get("ok") is True and type(value.get("armed")) is bool,
                 "crit_status_invalid")
        descriptors = value.get("descriptors")
        _require(type(descriptors) is list, "crit_descriptor_status_missing")
        _require(all(type(item) is dict for item in descriptors), "crit_descriptor_status_invalid")
        active = value["armed"]
        installed = sum(item.get("installed") is True for item in descriptors)
        conflict = any(item.get("changed_by_other_code") is True for item in descriptors)
        registered = (active and bool(descriptors) and installed == len(descriptors)
                      and not conflict and type(value.get("target")) is float and value["target"] == TARGET)
        if active:
            _require(vars(module).get("_GLOBALS") is sys.modules.get("Globals") and
                     isinstance(vars(module).get("_GLOBALS"), types.ModuleType),
                     "crit_bound_Globals_changed")
        return {"active": active, "registered": registered, "pending_cleanup": bool(descriptors),
                "hook_count": installed, "conflict": conflict,
                "reason": "runtime_registration_verified" if registered else "runtime_not_registered"}
    if feature == "roster":
        _require(value.get("ok") is True and type(value.get("armed")) is bool,
                 "roster_status_invalid")
        records = value.get("injected_records")
        _require(type(records) is list, "roster_records_missing")
        active = value["armed"]
        installed = value.get("wrapper_installed") is True
        pending = bool(vars(module).get("_INJECTED")) or bool(records)
        registered = bool(active and installed)
        return {"active": active, "registered": registered,
                "pending_cleanup": pending, "hook_count": 1 if installed else 0,
                "conflict": bool(active) and not installed,
                "reason": "runtime_registration_verified" if registered else "runtime_not_registered"}
    _require(type(value.get("active")) is bool and type(value.get("hooks")) is list,
             "appearance_status_invalid")
    edits = vars(module).get("_EDITS")
    _require(type(edits) is list, "appearance_edits_missing")
    hooks = value["hooks"]
    _require(all(type(name) is str for name in hooks), "appearance_hooks_invalid")
    active = value["active"]
    if active:
        _require(vars(module).get("_G") is sys.modules.get("Globals") and
                 isinstance(vars(module).get("_G"), types.ModuleType),
                 "appearance_bound_Globals_changed")
    registered = active and len(edits) == 9 and len(hooks) == 9 and hooks.count("_setModelName")==3 and set(hooks) == _APPEARANCE_HOOKS
    return {"active": active, "registered": registered, "pending_cleanup": bool(edits),
            "hook_count": len(hooks), "conflict": bool(edits) and len(hooks) != len(edits),
            "reason": "runtime_registration_verified" if registered else "runtime_not_registered"}


def _stop_feature(feature, desired=False):
    try:
        module = _module(feature)
        if module is None:
            return _report(desired, "disabled", "module_not_loaded")
        raw_active = vars(module).get(_ACTIVE_FLAG[feature])
        records = vars(module).get(_RECORDS_FLAG[feature])
        if raw_active or records or (feature=="crit" and (vars(module).get("_SPEED") is not None or bool(vars(module).get("_EXTRA")))):
            result = getattr(module, _SPECS[feature]["stop"])()
            _require(type(result) is dict, "runtime_cleanup_not_dict")
            clean = (result.get("ok") is True if feature in ("crit", "roster")
                     else result.get("restored") is True)
            _require(clean, "runtime_cleanup_conflict_or_failure")
        observation = _observe(feature, module)
        _require(not observation["active"] and not observation["pending_cleanup"],
                 "runtime_cleanup_incomplete")
        return _report(desired, "disabled", "runtime_disabled")
    except Exception as error:
        return _report(desired, "blocked", _reason(error, "disable_failed"), cleanup_complete=False)


def _failure(feature, reason, desired=True):
    cleanup = _stop_feature(feature, desired)
    result = _report(desired, "blocked", reason,
                     cleanup_complete=cleanup["state"] == "disabled",
                     cleanup_reason=cleanup["reason"])
    _FAILURES[feature] = result
    return dict(result)


def _globals_and_scene():
    module = sys.modules.get("Globals")
    if not isinstance(module, types.ModuleType):
        return None, None, "Globals_not_loaded"
    if _initializing(module):
        return module, None, "Globals_initializing"
    scene = vars(module).get("currGameScene")
    return module, scene, "current_scene_unavailable" if scene is None else None


def _initializing(module):
    return bool(getattr(vars(module).get("__spec__"), "_initializing", False))


def _initializing_names(names):
    return [name for name in names if isinstance(sys.modules.get(name), types.ModuleType)
            and _initializing(sys.modules[name])]


def _clean_unarmed_crit(module):
    # A readiness failure may be retried only if it made no installation.  A
    # descriptor/installation failure remains terminal and is cleaned up.
    if vars(module).get("_ARMED") is not False or vars(module).get("_REGISTRY") != {}:
        return False
    observation = _observe("crit", module)
    return not observation["active"] and not observation["pending_cleanup"]


_warm_attempts = 0
_warm_failures = {}
def _prepare_local_view():
    global _warm_attempts
    # Resolve the existing render and data modules only while in a quiet lobby.
    # No preview object, UI method, commerce or account action is called here.
    _, scene, pending = _globals_and_scene()
    if pending or type(scene).__name__ not in ("YardScene", "MapWorldScene"):
        return
    if getattr(scene, "battleRender", None) is not None or _warm_attempts >= 4:
        return
    _warm_attempts += 1
    for name in _APPEARANCE_MODULES[1:]:
        if sys.modules.get(name) is None:
            try:
                __import__(name)
                _warm_failures.pop(name, None)
            except Exception as err:
                _warm_failures[name]=type(err).__name__

def _appearance_preflight():
    _prepare_local_view()
    missing = [name for name in _APPEARANCE_MODULES
               if sys.modules.get(name) is None or (not name.startswith("com.data.cdata.") and not isinstance(sys.modules.get(name),types.ModuleType))]
    if missing:
        return {"reason":"appearance_modules_not_loaded","missing_modules":missing,"load_notes":dict(_warm_failures)}
    initializing = _initializing_names(_APPEARANCE_MODULES)
    if initializing:
        return {"reason": "appearance_modules_initializing", "initializing_modules": initializing}
    missing_attrs = []
    for name, cls, method in (("entities.PlayerEntity", "PlayerEntity", "_setModelName"),
                              ("entities.components.AnimComp", "AnimComp", "_rawPlayAnim"),
                              ("scenemembers.BattleSceneBase", "BattleSceneBase", None)):
        owner = vars(sys.modules[name]).get(cls)
        if not isinstance(owner, type):
            missing_attrs.append(name + "." + cls)
        elif method and not callable(getattr(owner, method, None)):
            missing_attrs.append(name + "." + cls + "." + method)
    if not callable(vars(sys.modules["com.utils.helpers"]).get("createSfxAsync")):
        missing_attrs.append("com.utils.helpers.createSfxAsync")
    ui = sys.modules["ui.shop.SkillEffectShopPanel"]
    tables = [("com.data.cdata.skin", sys.modules["com.data.cdata.skin"]),
              ("com.data.cdata.character", sys.modules["com.data.cdata.character"]),
              ("ui.shop.SkillEffectShopPanel.DATA_YAO_SHOP", vars(ui).get("DATA_YAO_SHOP")),
              ("ui.shop.SkillEffectShopPanel.DATA_SKILL", vars(ui).get("DATA_SKILL"))]
    for label, table in tables:
        if isinstance(table, types.ModuleType) and _initializing(table):
            missing_attrs.append(label + ".initializing")
            continue
        data = getattr(table, "data", None) if table is not None else None
        if data is None or not callable(getattr(type(data), "__getitem__", None)):
            missing_attrs.append(label + ".data")
    if missing_attrs:
        return {"reason": "appearance_attributes_not_ready", "missing_attributes": missing_attrs}
    return None


def _drive_crit(resource_dir):
    if "crit" in _FAILURES:
        return dict(_FAILURES["crit"])
    try:
        initializing = _initializing_names(("Globals", "com.utils.helpers", "AttrCalc"))
        if initializing:
            return _report(True, "pending", "crit_modules_initializing", initializing_modules=initializing)
        module = _module("crit")
        if module is not None:
            observation = _observe("crit", module)
            if observation["registered"]:
                return _report(True, "registered", "runtime_registration_verified", True,
                               hook_count=observation["hook_count"], target=TARGET)
            _require(not observation["active"] and not observation["pending_cleanup"],
                     "crit_existing_registration_inconsistent")
        game_globals, scene, pending = _globals_and_scene()
        if pending:
            return _report(True, "pending", pending,
                           missing_modules=["Globals"] if game_globals is None else [])
        # Resolve the verified attribute class in the current process. A live
        # access still needs the same per-entity and single-player checks.
        calc_module=sys.modules.get("AttrCalc")
        if calc_module is not None and not _initializing(calc_module):
            owner=getattr(calc_module,"AttrCalc",None)
            if isinstance(owner,type):
                module=module or _load("crit",resource_dir)
                module._PACE_FILE=os.path.join(_BINDING[1],'attributes-v4.json')
                module.prepare_speed(game_globals,owner)
        if getattr(scene, "battleRender", None) is None:
            return _report(True, "pending", "waiting_for_qualified_active_battle")
        module = module or _load("crit", resource_dir)
        context, check = module._current_context(game_globals, diagnostics=False)
        _require(type(check) is dict, "crit_readiness_result_invalid")
        if context is None:
            reason = check.get("reason")
            return _report(True, "pending", reason if type(reason) is str else "battle_not_ready")
        # BS_STARTED may precede component creation. _plans is the unchanged
        # bounded entity/descriptor check; unlike enable it never scans modules.
        # Wait here so late friendly AttrComp creation does not repeatedly call
        # the original module-discovery path on startup timer ticks.
        try:
            module._plans(context)
        except Exception as error:
            rejected = vars(module).get("_Rejected")
            reason = str(error) if isinstance(rejected, type) and isinstance(error, rejected) else None
            if reason in _ENABLE_WAIT_REASONS and _clean_unarmed_crit(module):
                return _report(True, "pending", reason)
            raise
        if not vars(module).get("_SPEED"):
            for entity in context['engine'].entities.values():
                comp=getattr(entity,'AttrComp',None)
                if comp is not None:
                    for cls in type(comp).__mro__:
                        if 'speed' in vars(cls):
                            module._PACE_FILE=os.path.join(_BINDING[1],'attributes-v4.json')
                            module.prepare_speed(game_globals,cls)
                            break
                if vars(module).get("_SPEED"):break
        # This is the only cold-start enable path.  Never call prepare(), whose
        # old-process object IDs cannot survive a restart.  enable retains its
        # original namespace, binding, route, ownership and descriptor checks.
        result = module.enable(target=TARGET)
        if (type(result) is dict and result.get("ok") is False and
                result.get("reason") in _ENABLE_WAIT_REASONS and _clean_unarmed_crit(module)):
            return _report(True, "pending", result["reason"])
        _require(type(result) is dict and result.get("ok") is True,
                 "crit_enable_rejected:" + str(result.get("reason", "unknown") if type(result) is dict else "invalid_result"))
        observation = _observe("crit", module)
        _require(observation["registered"], "crit_enable_did_not_register")
        return _report(True, "registered", "runtime_registration_verified", True,
                       hook_count=observation["hook_count"], target=TARGET)
    except Exception as error:
        return _failure("crit", _reason(error, "crit_start_failed"))


def _drive_roster(resource_dir, settings):
    if "roster" in _FAILURES:
        return dict(_FAILURES["roster"])
    try:
        targets = settings.get("roster_targets") or []
        if not targets:
            return _stop_feature("roster")
        module = _module("roster")
        if module is not None:
            observation = _observe("roster", module)
            if observation["registered"]:
                return _report(True, "registered", "runtime_registration_verified", True,
                               hook_count=observation["hook_count"], targets=list(targets))
            _require(not observation["active"], "roster_existing_registration_inconsistent")
        game_globals, scene, pending = _globals_and_scene()
        if pending:
            return _report(True, "pending", pending,
                           missing_modules=["Globals"] if game_globals is None else [])
        if getattr(scene, "battleRender", None) is None:
            return _report(True, "pending", "waiting_for_qualified_active_battle")
        module = module or _load("roster", resource_dir)
        result = module.enable(list(targets))
        if type(result) is dict and result.get("ok") is False:
            reason = result.get("reason")
            if reason in _ENABLE_WAIT_REASONS or reason in ("binding_unavailable",):
                return _report(True, "pending", reason)
            _require(False, "roster_enable_rejected:" + str(reason))
        # Injection only becomes visible on the next battle; ask for it now so a
        # running battle also gets the units, and record the outcome either way.
        applied = module.apply_now()
        _require(type(applied) is dict, "roster_apply_result_invalid")
        observation = _observe("roster", module)
        _require(observation["registered"], "roster_enable_did_not_register")
        return _report(True, "registered", "runtime_registration_verified", True,
                       hook_count=observation["hook_count"], targets=list(targets),
                       applied_now=applied.get("ok") is True)
    except Exception as error:
        return _failure("roster", _reason(error, "roster_start_failed"))


def _drive_appearance(resource_dir):
    if "appearance" in _FAILURES:
        return dict(_FAILURES["appearance"])
    try:
        initializing = _initializing_names(_APPEARANCE_MODULES)
        if initializing:
            return _report(True, "pending", "appearance_modules_initializing", initializing_modules=initializing)
        module = _module("appearance")
        if module is not None:
            observation = _observe("appearance", module)
            if observation["registered"]:
                return _report(True, "registered", "runtime_registration_verified", True,
                               hook_count=observation["hook_count"])
            _require(not observation["active"] and not observation["pending_cleanup"],
                     "appearance_existing_registration_inconsistent")
        pending_attributes = _appearance_preflight()
        if pending_attributes:
            reason = pending_attributes.pop("reason")
            return _report(True, "pending", reason, **pending_attributes)
        _, scene, pending = _globals_and_scene()
        if pending:
            return _report(True, "pending", pending)
        if type(scene).__name__ not in ("YardScene", "MapWorldScene"):
            return _report(True, "pending", "waiting_for_known_yard_scene")
        if getattr(scene, "battleRender", None) is not None:
            return _report(True, "pending", "waiting_for_yard_without_battle_renderer")
        module = module or _load("appearance", resource_dir)
        result = module.begin()
        _require(type(result) is dict and "error" not in result,
                 "appearance_begin_rejected:" + str(result.get("error", "unknown") if type(result) is dict else "invalid_result"))
        observation = _observe("appearance", module)
        _require(observation["registered"], "appearance_begin_did_not_register")
        return _report(True, "registered", "runtime_registration_verified", True,
                       hook_count=observation["hook_count"])
    except Exception as error:
        return _failure("appearance", _reason(error, "appearance_start_failed"))


def _result(settings, identity, features, reason, sentinel=False):
    errors = any(item["state"] == "blocked" for item in features.values())
    pending = any(item["state"] == "pending" for item in features.values())
    return {
        "schema_version": SCHEMA_VERSION, "coordinator_version": VERSION,
        "ok": not errors, "settled": not pending, "reason": reason,
        "app_identity": identity, "desired": settings,
        "sentinel_present": sentinel, "features": features,
        "current_battle_effect": "not_verified_by_coordinator",
        "registration_scope": "unchanged_pinned_runtime_guards_only",
        "monitoring": "only_when_step_is_called",
    }


def _publish(support_dir, result):
    global _LAST_STATUS_BYTES
    result["process_id"] = os.getpid()
    data = _json_bytes(result)
    if data == _LAST_STATUS_BYTES:
        return result
    try:
        path = os.path.join(support_dir, "status.json")
        if not os.path.exists(path) or _read_bytes(path, MAX_JSON_BYTES) != data:
            _atomic_json(path, result)
        _LAST_STATUS_BYTES = data
        return result
    except Exception as error:
        failure = dict(result, ok=False, settled=True, reason=_reason(error, "status_write_failed"))
        failure["status_persisted"] = False
        return failure


def _failed_step(identity, reason):
    features = {name: _stop_feature(name) for name in _SPECS}
    return dict(_result(None, identity, features, reason), ok=False, settled=True)


def _run(resource_dir, support_dir, identity, settings=None):
    if _WRITE_INHIBIT:
        return _failed_step(identity, "settings_write_failed_process_inhibited")
    try:
        settings = _settings(resource_dir, support_dir, identity) if settings is None else settings
    except Exception as error:
        return _failed_step(identity, _reason(error, "settings_read_failed"))
    sentinel = os.path.lexists(os.path.join(support_dir, "DISABLE_AUTO_RESTORE"))
    if sentinel or not settings["auto_restore"]:
        reason = "disabled_by_sentinel" if sentinel else "auto_restore_disabled"
        features = {name: _stop_feature(name) for name in _SPECS}
        return _result(settings, identity, features, reason, sentinel)
    features = {
        "crit": (_drive_crit(resource_dir) if settings["crit_enabled"] else _stop_feature("crit")),
        "appearance": (_drive_appearance(resource_dir) if settings["appearance_enabled"]
                       else _stop_feature("appearance")),
        "roster": (_drive_roster(resource_dir, settings) if settings["roster_enabled"]
                   else _stop_feature("roster")),
    }
    if any(item["state"] == "pending" for item in features.values()):
        reason = "waiting_for_runtime_readiness"
    elif any(item["state"] == "blocked" for item in features.values()):
        reason = "feature_requires_attention"
    else:
        reason = "requested_registration_or_disable_completed"
    return _result(settings, identity, features, reason)


_evidence_attempts = 0
_registration_snapshot = None
def _first_reads(result):
    global _evidence_attempts, _registration_snapshot
    crit = result.get("features",{}).get("crit",{})
    if not crit.get("registered"):
        result["waiting_for_play"] = (crit.get("state") == "pending" and
            crit.get("reason") in {"waiting_for_qualified_active_battle",
            "unconfirmed_solo_pve_engine", "local_solo_required", "single_player_and_controller_required",
            "battle_not_started","replay_excluded","current_controller_is_spectator",
            "local_render_and_no_spectators_required","renderer_has_no_localController_uncovered",
            "current_scene_unavailable"})
        return result
    _evidence_attempts += 1
    try:
        mod = _module("crit")
        st = mod.status()
        hits = st["battle_hits"]
        if _registration_snapshot is None:
            _registration_snapshot = {"initial_reads": st["totals"]["overrides"],
                                      "mode": st.get("current",{}).get("battle_mode")}
        proof=dict(_registration_snapshot)
        proof["reads"] = st["totals"]["overrides"]
        proof["guard_errors"] = st["timing"]["guard_errors"]
        if hits:
            proof["mode"] = hits[-1]["mode"]
            proof["value"] = hits[-1]["value"]
            proof["bonus"] = hits[-1]["bonus"]
            proof["component_count"] = len(hits[-1]["components"])
        result["first_battle_observation"] = proof
        qiling=[dict(mode=h["mode"], reads=h["reads"], value=h["value"], components=len(h["components"])) for h in hits if h['mode'] in (1031,1032)]
        if qiling:
            result["qiling_crit_reads"]=qiling
            if _evidence_attempts < 240 and (len(set(b['mode'] for b in qiling))<2 or qiling[-1]['reads']<8):
                result["settled"]=False
        if st["totals"]["getter_calls"] < 8 and _evidence_attempts < 60:
            result["settled"] = False
    except Exception as err:
        result["observation_error"] = type(err).__name__
    return result

_visual_observations=0
def _local_view_events(result):
    global _visual_observations
    if not result.get("features",{}).get("appearance",{}).get("registered"):
        return result
    try:
        ap=_module("appearance")
        ap._yard_refresh()
        info=ap.state()
        result["extra_display_config"]=dict(ap._EXTRA_READY)
        counts=info["counts"]
        result["qiling_visual_events"]=[[x[0],x[2]] for x in info.get("observations",[]) if x[0] in ("model_selected","effect_selected") and x[2] in (1031,1032)]
        result["seimei_display"]=[x[0:3] for x in info.get("observations",[]) if x[0].startswith("fox_")][:24]
        result["local_visual_events"]={name:int(n) for name,n in counts.items() if type(n) is int}
        if result["features"]["crit"].get("registered"):
            _visual_observations+=1
            if _visual_observations < 240 and not (counts.get("fox_battle_loaded") and counts.get("fallen_effect") and all(counts.get("fan_action_"+str(i)) for i in (1005,1008,1009,1011))):
                result["settled"]=False
    except Exception as e:
        result["visual_observation_error"]=type(e).__name__
    return result

def _speed_report(result):
    try:
        module=_module("crit")
        if module is not None:
            active = result.get("features",{}).get("crit",{}).get("registered",False)
            result["speed"] = module.speed_status(sample=active)
            result["attributes"] = module.attribute_status()
            if active and not result["speed"]["natural_reads"] and _evidence_attempts < 120:
                result["settled"]=False
    except Exception as e:
        result["speed_check_error"]=type(e).__name__
    return result

def step(resource_dir, support_dir, app_identity):
    """Idempotent startup tick; JSON-serializable registration state, no game I/O."""
    global _BUSY
    if _BUSY:
        return {"ok": False, "settled": False, "reason": "coordinator_reentrant_call"}
    _BUSY = True
    try:
        try:
            resource_dir, support_dir, identity = _bind(resource_dir, support_dir, app_identity)
        except Exception as error:
            return {"ok": False, "settled": True, "reason": _reason(error, "binding_failed")}
        try:
            result = _speed_report(_local_view_events(_first_reads(_run(resource_dir, support_dir, identity))))
        except Exception as error:
            result = _failed_step(identity, _reason(error, "coordinator_failed"))
        return _publish(support_dir, result)
    finally:
        _BUSY = False


def set_settings(settings, resource_dir, support_dir, app_identity):
    """Explicit full-schema update. Disable first, then persist desired flags.

    A failed cleanup never erases the desired-off choice. An unsuccessful write
    inhibits this coordinator for the rest of this process; it cannot silently
    re-enable from the previous on-disk settings. Corrupt existing settings are
    not repaired or overwritten by this entry point.
    """
    global _BUSY, _WRITE_INHIBIT
    if _BUSY:
        return {"ok": False, "settled": False, "reason": "coordinator_reentrant_call"}
    _BUSY = True
    try:
        try:
            resource_dir, support_dir, identity = _bind(resource_dir, support_dir, app_identity)
            _settings(resource_dir, support_dir, identity)
            desired = _validate_settings(settings, identity)
        except Exception as error:
            return {"ok": False, "settled": True, "reason": _reason(error, "settings_update_invalid")}
        stops = {}
        for feature, key in (("crit", "crit_enabled"), ("appearance", "appearance_enabled")):
            if not desired["auto_restore"] or not desired[key]:
                stops[feature] = _stop_feature(feature)
        try:
            _atomic_json(os.path.join(support_dir, "settings.json"), desired)
        except Exception as error:
            _WRITE_INHIBIT = True
            result = _failed_step(identity, _reason(error, "settings_write_failed"))
            result["settings_saved"] = False
            return _publish(support_dir, result)
        _WRITE_INHIBIT = False
        _FAILURES.clear()
        # Cleanup conflicts stay visible after a successful persistence operation;
        # the original runtime never overwrites a foreign descriptor or hook.
        for feature, report in stops.items():
            if report["state"] == "blocked":
                _FAILURES[feature] = report
        result = _run(resource_dir, support_dir, identity, desired)
        result["settings_saved"] = True
        return _publish(support_dir, result)
    except Exception as error:
        return {"ok": False, "settled": True, "reason": _reason(error, "settings_update_failed")}
    finally:
        _BUSY = False

# Called on the existing foreground tick. No scanning or roster work in battle.
_pace_room=None
_pace_rows=[]
def _ghost_visible(p):
    for prop in ('isVisible','isShow','isShowing','visible','_visible','_isShow'):
        try:
            x=getattr(p,prop,None)
            if callable(x) and prop in ('isVisible','isShow','isShowing'):x=x()
            if type(x) is bool:return x
        except Exception:pass
    return True

def _pace_field(obj,key):
    try:return obj.get(key) if isinstance(obj,dict) else getattr(obj,key,None)
    except Exception:return None

def _pkey(k):
    return k.replace('_','').lower().lstrip('m') if isinstance(k,str) else ''

def _pitems(x):
    try:return (x if isinstance(x,dict) else vars(x)).items()
    except Exception:return ()

def _first(o,*names):
    for key in names:
        x=_pace_field(o,key)
        if x is not None and not callable(x):return x

def _pace_row(mod,h):
    if h is None or type(h) in (str,int,float,bool):return None
    proto=_first(h,'heroId','hero_id','heroID','heroid','protoid','protoId','proto_id','ghostId','ghost_id','_heroId','heroTypeId')
    uid=_first(h,'heroUid','hero_uid','heroUID','herouid','_heroUid','ghostUid','ghost_uid')
    if proto is None and uid is not None:proto=_first(h,'id')
    if type(proto) is str and proto.isdigit() and len(proto)<10:proto=int(proto)
    name=mod._pace_name(proto)
    if not name:return None
    if uid is None and 'hero' in type(h).__name__.lower():uid=_first(h,'uid')
    row={'key':mod._pace_key(proto,uid,name),'name':name}
    lv=_first(h,'level','lv')
    if type(lv) is int and 0<lv<=999:row['level']=lv
    speed=_first(h,'speed','finalSpeed')
    if type(speed) in (int,float) and 0<speed<100000:row['speed']=speed
    return row

def _pace_lists(panel,g):
    out=[]
    for source in (getattr(g,'player1',None),panel):
        for k in ('heroes','allHeroes','heroList','_heroList','heroDict','_heroDict','heros','_allHeroes','heroMap','_heroMap','heroDataMap','ghostList','_ghostList','allHeros','heroDataList','hero_list','hero_dict','hero_map'):
            x=_pace_field(source,k)
            if x is not None and (isinstance(x,(dict,list,tuple)) or hasattr(x,'get')) and not any(x is v for v in out):
                out.append(x)
                if len(out)>=6:return out
    return out

def _pace_by_uid(mod,lists,token):
    if type(token) not in (int,str) or token in (0,'','0'):return None
    keys=[token,str(token)]
    if isinstance(token,str) and token.isdigit() and len(token)<21:keys.append(int(token))
    for coll in lists:
        if isinstance(coll,(list,tuple)):continue
        for k in keys:
            try:obj=coll.get(k)
            except Exception:continue
            r=_pace_row(mod,obj)
            if r:
                u=_first(obj,'heroUid','hero_uid','heroUID','herouid','_heroUid')
                if u is None or str(u)==str(token):return r
    for coll in lists:
        if not isinstance(coll,(list,tuple)):continue
        for obj in coll[:300]:
            u=_first(obj,'heroUid','hero_uid','heroUID','herouid','_heroUid')
            if u is not None and str(u)==str(token):
                return _pace_row(mod,obj)
    return None

_selection_plans={}
def _selection_plan(x,root,active,skip):
    try:fields=x if type(x) is dict else vars(x)
    except TypeError:return (),(),()
    key=(root,tuple(fields))
    cached=_selection_plans.get(key)
    if cached is not None:return cached
    slots=[];views=[];other=[]
    for k in fields:
        f=_pkey(k)
        if not f or any(t in f for t in skip):continue
        if root and (any(t in f for t in ('attr','detail','info','property','hero','ghost','model','select','display','current','content','basic','curdata','center','mainview','cardview')) or f in ('data','view','model','args','param','params','context')):
            views.append(k)
        if f.endswith(('list','dict','map','cache','index','idx','count')):continue
        selected=f.startswith(active) or f.endswith(('selected','current'))
        if selected and ('hero' in f or 'ghost' in f or 'shishen' in f or f.endswith(('data','uid','item','card','info','entity','model','key'))):
            slots.append((108 if root else 104,k,f))
        elif f in ('herouid','ghostuid','herodata','ghostdata','hero','ghost','heroinfo','ghostinfo','clientherodata','heroid','ghostid','heroentity','ghostentity','shishen','ssdata','ssinfo','displaydata'):
            slots.append((94 if root else 87,k,f))
        elif f in ('data','info','model','item','attrdata','detaildata','entity','context','roledata','params','param'):
            slots.append((78 if root else 70,k,f))
        elif root:other.append((k,f))
    result=(sorted(slots,reverse=True),views,other)
    if len(_selection_plans)>=64:_selection_plans.clear()
    if len(fields)<512 and all(isinstance(v,str) for v in fields):_selection_plans[key]=result
    return result

def _pace_pick(mod,panel,lists):
    # Only consult visible selection state. No default to first/last roster entry.
    def resolve(obj,field):
        r=_pace_row(mod,obj)
        if r:return r
        if type(obj) in (str,int):
            if 'uid' in field or field.endswith(('key','hero','ghost')):return _pace_by_uid(mod,lists,obj)
            if field.endswith(('heroid','ghostid','protoid')):return _pace_row(mod,{'heroId':obj})
        if obj is None or type(obj) in (int,str,list,tuple,bool):return None
        for key in ('heroData','hero_data','clientHeroData','hero','_heroData','ghostData','_data','data','heroInfo','heroComp','HeroComp'):
            child=_pace_field(obj,key)
            row=_pace_row(mod,child)
            if row:return row
            if key in ('heroComp','HeroComp'):
                row=_pace_row(mod,_pace_field(child,'heroData'))
                if row:return row
        return None
    active=('cur','curr','current','sel','selected','select','chosen','show','display','focus','now','active','target','viewing','pick')
    skip=('prev','last','next','friend','enemy','assist','old','compare','other','temp','left','rightlist','before','preview','backup','skin','reward','sample','cache','default','history')
    candidates=[]
    best=0
    def add(score,obj,f):
        nonlocal best
        if score<best or obj is None or callable(obj) or isinstance(obj,(list,tuple)):return
        row=resolve(obj,f)
        if row:
            best=max(best,score)
            candidates.append((score,row))
    slots,views,other=_selection_plan(panel,True,active,skip)
    for score,k,f in slots:
        if score<best:break
        add(score,_pace_field(panel,k),f)
    if best<108:
        for field in ('curHeroData','currentHeroData','selectedHeroData','selectHeroData','curHero','curGhost','curHeroUid','selectedHeroUid','selectHeroUid','curHeroId','currentHero','selectedHero','heroData','ghostData','heroUid','heroId'):
            if field not in getattr(panel,'__dict__',{}):
                add(99 if field.startswith(active) else 82,_pace_field(panel,field),_pkey(field))
        count=0
        for k in views:
            v=_pace_field(panel,k)
            if v is None or type(v) in (int,float,str,bool,list,tuple) or callable(v) or not _ghost_visible(v):continue
            for score,attr,f in _selection_plan(v,False,active,skip)[0]:
                if score<best:break
                add(score,_pace_field(v,attr),f)
            count+=1
            if count>=17:break
    if best<=78:
        for k,f in other:
            obj=_pace_field(panel,k)
            if 'herodata' in type(obj).__name__.lower():add(78,obj,f)
    if not candidates:return None
    best=max(s for s,r in candidates)
    rows=[r for score,r in candidates if score==best]
    if len({r['name'] for r in rows})!=1:return None
    same=[r for score,r in candidates if r['name']==rows[0]['name'] and score==best and r['key'].startswith('u:')]
    if len({r['key'] for r in same})>1:return None
    return (same or rows)[0]

_pace_ui_last=None
def _pace_ui_status(panel,cur,reason):
    # Only record field labels of this view for local layout compatibility.
    # No hero IDs, entered values, account data or screenshots.
    global _pace_ui_last
    tag=(id(panel),reason,bool(cur))
    if not _BINDING or tag==_pace_ui_last:return
    _pace_ui_last=tag
    if cur:return
    try:
        d={'version':VERSION,'selection':reason}
        if not cur and panel is not None:
            def labels(o):
                out={}
                if isinstance(o,(dict,list,tuple)):return out
                for k,v in _pitems(o):
                    if type(k) is not str or not k.isascii() or not k.isidentifier() or len(k)>52:continue
                    f=_pkey(k)
                    if any(x in f for x in ('hero','ghost','sel','cur','attr','detail','model','data','id','index','info','display','card','name','property','entity','unit','focus','panel','show','now','chosen','view','target','param')):
                        out[k]=type(v).__name__[:44]
                    if len(out)>=100:break
                return out
            d['panel']=labels(panel)
            d['active_views']={}
            for k,t in d['panel'].items():
                if not any(w in _pkey(k) for w in ('cur','sel','hero','ghost','detail','attr','info','model','data','entity','display')):continue
                child=labels(_pace_field(panel,k))
                if child:d['active_views'][k]=dict(list(child.items())[:24])
                if len(d['active_views'])>=6:break
        _atomic_json(os.path.join(_BINDING[1],'pace-ui-status.json'),d)
    except Exception:pass

# The roster and the stats drawer share GhostPanel. Require a drawer signal.
import time as _sheet_time
_sheet_now=_sheet_time.monotonic
_sheet_session=None
_sheet_since=None
_sheet_last=None
_sheet_proof=None
_sheet_logtime=-10
_sheet_events=0
_sheet_profile=None
_sheet_next_check=-10
_sheet_fields=[]
_sheet_fields_until=0
_sheet_count=-1
_sheet_trace=[]
_sheet_delay=0.30
_sheet_tokens=('detail','info','right','left','slide','page','tab','list','attr','prop','ability','stat','expand','menu','shown','display','show','fold','shrink','open','hide','hiding','collapse','close','mode','switch','moving','anim','tween','drawer','content','layout','scroll','brief','base','speed','panel','equip','skin','awaken','state','light','view','group')
def _sheet_reset():
    global _sheet_session,_sheet_since,_sheet_last,_sheet_proof,_sheet_fields
    _sheet_session=None
    _sheet_since=None
    _sheet_last=None
    _sheet_proof=None
    _sheet_fields=[]

def _sheet_clean(k):
    if not isinstance(k,str) or len(k)>64 or not k.isascii() or not k.isidentifier():return ''
    if k.startswith('m_'):k=k[2:]
    return k.replace('_','').lower()

def _sheet_visible(v):
    if v is None:return None
    for f in ('isVisible','visible','_visible','isShow','isShown','_isShow','isShowing','isOpen','_isOpen','getVisible'):
        try:
            x=getattr(v,f,None)
            if callable(x) and f in ('isVisible','isShow','isShown','getVisible','isOpen'):x=x()
            if type(x) is bool or (type(x) is int and x in (0,1)):return int(x)
        except Exception:pass
    return None

def _sheet_monitor(panel,now):
    global _sheet_fields,_sheet_fields_until,_sheet_count
    count=len(_pitems(panel))
    if not _sheet_fields or now>=_sheet_fields_until or count!=_sheet_count:
        _sheet_count=count
        plan=[]
        for k,v in _pitems(panel):
            n=_sheet_clean(k)
            if not n or any(t in n for t in ('uid','guid','player','nickname','token','account','password')) or n.endswith('id'):continue
            if type(v) is bool or any(t in n for t in _sheet_tokens):
                if type(v) in (str,bytes,float,list,dict,tuple,set) or callable(v):continue
                plan.append((k,n))
            if len(plan)>=150:break
        _sheet_fields=plan
        _sheet_fields_until=now+.7
    facts={}
    for key,n in _sheet_fields:
        v=_pace_field(panel,key)
        if type(v) is bool or (type(v) is int and -1<=v<=15 and any(w in n for w in ('mode','show','stat','flag','page','tab','type','info','right','switch','detail','fold','index','view'))):
            facts[key]=int(v)
        elif v is not None and type(v) not in (str,int,float,bytes,list,dict,tuple,set):
            vis=_sheet_visible(v)
            if vis is not None:facts[key+'.visible']=vis
            if ('info' in n or 'detail' in n or 'right' in n or 'attr' in n or 'layout' in n or 'left' in n) and not isinstance(v,dict):
                for j,(child,z) in enumerate(_pitems(v)):
                    if j>=80 or len(facts)>96:break
                    sub=_sheet_clean(child)
                    if sub and len(child)<35 and not sub.endswith('id') and any(t in sub for t in ('visible','show','detail','fold','expand','attr','switch','isopen','isclose','tab','page','active','moving','state')):
                        if type(z) is bool or (type(z) is int and 0<=z<=5):
                            facts[key+'.'+child]=int(z)
            if len(facts)>100:break
    return facts

def _sheet_rules(now):
    global _sheet_profile,_sheet_next_check
    if _BINDING is not None and now>=_sheet_next_check:
        _sheet_next_check=now+1
        path=os.path.join(_BINDING[1],'pace-detail-layout.json')
        try:
            if not os.path.isfile(path):
                _sheet_profile=None
            else:
                with open(path,'rb') as f:raw=f.read(2049)
                d=json.loads(raw) if len(raw)<=2048 else None
                if not isinstance(d,dict) or d.get('version') not in (VERSION,'3.2.0-detail-only'):raise ValueError()
                data=d['expanded']
                if not isinstance(data,dict) or not 1<=len(data)<=6:raise ValueError()
                if not all(type(k) is str and len(k)<=80 and type(x) is int and -1<=x<=15 for k,x in data.items()):raise ValueError()
                _sheet_profile=data
        except Exception:_sheet_profile={'?':1}
    return _sheet_profile

def _sheet_decide(facts,now):
    rules=_sheet_rules(now)
    if rules is None and 'isInContent' in facts:
        rules={'isInContent':1,'moveFlag':0,'contentPanelInit':1}
    positive=[]
    inverse=[]
    controls=[]
    for field,val in facts.items():
        key=_sheet_clean(field.split('.')[0])
        if '.' in field and not field.endswith('.visible'):continue
        node=field.endswith('.visible')
        if val not in (0,1):continue
        if val and key in ('isanimating','issliding','ismoving','isclosing','isswitching','isplayingaction','isplayinganim','infomoving','isfolding','isplayinganimation','isplaying','isintween','isindetailanim'):
            return False,'transition'
        if node and val and key in ('equippanel','awakenpanel','skinpanel','yuhunpanel','fashionpanel','awakeningpanel'):
            return False,'other_tab'
        if rules is not None:continue
        if node:
            if key in ('detailpanel','herodetail','herodetailpanel','ghostinfo','ghostinfopanel','detailview','infopanel','heroinfopanel','infoview','rightinfopanel','ghostdetailpanel','panelinfo','paneldetail','rightpanel','panelright','rightview','rightnode','infobg','infocontainer','detailnode','speedlabel','speedtext','lblspeed','attrview','attrpanel','attrnode','panelattr','propertypanel','heroinfo','infonode','info','detail','pnlright','pnlinfo','pnlattr','pnldetail'):
                controls.append((field,val))
            elif key in ('herolistpanel','ghostlistpanel','ghostlistview','herolistview','herolist','panelleft','leftpanel','leftnode','listpanel','listview','ghostlist','panellist'):
                inverse.append((field,1-val))
            continue
        name=key
        if name.startswith('is'):name=name[2:]
        if name in ('showlist','listshow','listvisible','listopen','showherolist','showghostlist','inlist','listmode','showleft','leftshow','showleftpanel','leftpanelshow','fold','folded','collapsed','detailclosed','hideinfo','hidedetail','infohidden','inlistmode'):
            inverse.append((field,1-val))
        elif name in ('detail','info','indetail','ininfo','detailmode','infomode','expanded','expand','unfold','unfolded','indetailmode','inheroinfo','inherodetail','showright','showrightpanel','rightpanelshow','rightshow','rightopen','rightvisible','showattr','showproperty','attrshow','attrvisible','showbasicinfo') or (
                any(s in name for s in ('detail','heroinfo','ghostinfo','infopanel','infoview','heroattr','attrpanel','infopage','attrpage')) and
                any(s in name for s in ('show','open','expand','visible','active','display')) and
                not any(s in name for s in ('last','old','first','need','can','pre','hide','close','button','tip','anim','buff','skill','equip','skin','friend','lock','star','extra')) ) or name in ('showinfo','infoshow','infoopen','infovisible','showinginfo','showinfopanel'):
            positive.append((field,val))
    if rules is not None:
        return all(facts.get(k)==v for k,v in rules.items()),'layout'
    if any(not x[1] for x in inverse):return False,'list'
    if positive:return all(x[1] for x in positive),'detail_flag'
    if controls:return all(x[1] for x in controls),'visible_controls'
    if inverse:return all(x[1] for x in inverse),'list_hidden'
    return False,'unknown'

def _sheet_log(facts,show,why,now):
    global _sheet_logtime,_sheet_proof,_sheet_events
    if not _BINDING or _sheet_events>=48:return
    stamp=(facts,show,why)
    if _sheet_proof==stamp or now-_sheet_logtime<.35:return
    _sheet_proof=stamp
    _sheet_logtime=now
    _sheet_events+=1
    try:
        row={'flags':facts,'shown':show,'source':why}
        if not _sheet_trace or _sheet_trace[-1]!=row:_sheet_trace.append(row)
        del _sheet_trace[:-5]
        data={'version':VERSION,'states':_sheet_trace,'fields':[k for k,n in _sheet_fields if any(t in n for t in _sheet_tokens)]}
        # UI flags only. Never write user actions, character names, IDs or images.
        target=os.path.join(_BINDING[1],'pace-sheet-status.json')
        with open(target+'.tmp','w',encoding='utf-8') as fp:json.dump(data,fp,ensure_ascii=True,allow_nan=False)
        os.replace(target+'.tmp',target)
    except Exception:pass

def _sheet_ready(panel):
    global _sheet_session,_sheet_since,_sheet_last
    now=_sheet_now()
    if _sheet_session!=id(panel) or (_sheet_last is not None and (now-_sheet_last>.65 or now<_sheet_last)):
        _sheet_reset()
        _sheet_session=id(panel)
    _sheet_last=now
    # The confirmed iPad/iPhone drawer reports these three flags directly.
    keys=('isInContent','moveFlag','contentPanelInit')
    values=tuple(_pace_field(panel,k) for k in keys)
    profile=_sheet_rules(now)
    if all(type(v) in (bool,int) and v in (0,1) for v in values) and (profile is None or profile=={'isInContent':1,'moveFlag':0,'contentPanelInit':1}):
        facts=dict(zip(keys,values))
        on=values==(1,0,1)
        why='layout'
        if on:
            for field in ('isClosing','_isClosing','isAnimating','_isAnimating','isSliding','isSwitching','isFolding'):
                if _pace_field(panel,field) is True:on=False;break
            for field in ('equipPanel','skinPanel','awakenPanel','_equipPanel','_skinPanel','_awakenPanel'):
                if _sheet_visible(_pace_field(panel,field))==1:on=False;break
    else:
        facts=_sheet_monitor(panel,now)
        on,why=_sheet_decide(facts,now)
    if not on:_sheet_since=None
    elif _sheet_since is None:_sheet_since=now
    show=on and now-_sheet_since>=_sheet_delay
    _sheet_log(facts,show,why,now)
    return show

def _pace_frame(roster=False):
    global _pace_room,_pace_rows
    g=sys.modules.get('Globals')
    scene=getattr(g,'currGameScene',None)
    panel=None
    if scene is not None and getattr(scene,'battleRender',None) is None:
        ui=getattr(getattr(g,'uiMgr',None),'_uiInstMap',None)
        if ui is not None:
            for p in ui.values():
                if type(p).__name__=='GhostPanel' and _ghost_visible(p):
                    panel=p
                if type(p).__name__ in ('EquipPanel','GhostSkillPanel','GhostTrainPanel','GhostTipPanel','HeroDecomposePanel','EquipInfoPanel','YuhunMatchCustomSetPanel') and _ghost_visible(p):
                    panel=None
                    break
    if panel is None:
        _sheet_reset()
        _pace_room=None
        _pace_rows=[]
        return None
    if not _sheet_ready(panel):
        _pace_room=None
        _pace_rows=[]
        return {'open':False,'watch':True}
    mod=_module('crit')
    if mod is None and _BINDING is not None:
        mod=_load('crit',_BINDING[0])
    if mod is None:return None
    for attr in ('attrPanel','_attrPanel','attrView','_attrView','attrNode','_attrNode'):
        control=_pace_field(panel,attr)
        if control is not None and not _ghost_visible(control):
            _pace_room=None
            _sheet_reset()
            return {'open':False,'watch':True}
    lists=_pace_lists(panel,g)
    heroes=next((v for v in lists if isinstance(v,(list,tuple,dict)) and v),None)
    cur=_pace_pick(mod,panel,lists)
    _pace_ui_status(panel,cur,'matched' if cur else 'no_unique_match')
    stamp=(id(panel),id(heroes),len(heroes) if heroes else 0,cur and cur['key'])
    if not roster:
        return {'open':True,'current':cur}
    if roster:
        rows={}
        if cur:
            cur['selected']=True
            rows[cur['key']]=cur
        for k,r in mod._PACE_RECENT.items():
            if k in rows:rows[k]={**r,**rows[k]}
            else:rows[k]=dict(r)
        if heroes:
            vals=heroes.values() if isinstance(heroes,dict) else heroes
            for i,h in enumerate(vals):
                if i>=1000 or len(rows)>=190:break
                row=_pace_row(mod,h)
                if row:rows.setdefault(row['key'],row)
        _pace_rows=list(rows.values())
        _pace_room=stamp
        return {'open':True,'rows':_pace_rows,'current':cur}
    return {'open':True,'current':cur}

def pace_frame(roster=False):
    try:return _pace_frame(roster)
    except Exception as e:
        _sheet_reset()
        _pace_ui_status(None,None,'selection_'+type(e).__name__)
        return None
