"""Local-solo roster injection: field protoids the account does not own.

Discovery-first. Nothing is installed until enable() is called explicitly, and
nothing is guessed: the friendly roster container is located by walking a live
engine that the crit runtime already verified, and each candidate entry is
structurally cloned, never constructed from scratch.

Scope: local single-player PVE only. Account ownership is server data; this
module cannot and does not write it. Served-validated scenes are out of scope.

Load after crit_all_modes_runtime (module name __solo_stability_23__), which
supplies _current_context/_real_entity guards. No scene, engine, entity or
frame is retained across calls; only the wrapper and its bookkeeping survive.

Restoring the wrapper does not undo a battle already started with injected
units, and does not remove units already spawned in the current engine.
"""

import copy as _copy
import sys as _sys
import types as _types

VERSION = '1.0.0-roster-inject'
MODE = 'clone'                  # clone | rewrite  (chosen from the observed contract)
MAX_INJECT = 6                  # hard cap on injected units per battle
MAX_SCAN = 4096

if not globals().get('_ROSTER_INJECT_LOADED', False):
    _CRIT = _sys.modules.get('__solo_stability_23__')
    _CTX = getattr(_CRIT, '_current_context', None)
    _REAL = getattr(_CRIT, '_real_entity', None)

    _ARMED = False
    _TARGETS = tuple()
    _WRAP = None                # {'owner': module, 'name': str, 'original': fn, 'new': fn}
    _INJECTED = []              # [{'container': list, 'protoid': int, 'before_len': int}]
    _UID_SEQ = {}               # engine id -> next uid
    _REASONS = {}
    _TOTALS = {'planned': 0, 'injected': 0, 'skipped_owned': 0, 'skipped_cap': 0}
    _LAST = None
    _MISSING = object()

    class _Rejected(Exception):
        pass

    def _need(ok, reason):
        if not ok:
            raise _Rejected(reason)

    def _count(reason):
        if reason in _REASONS or len(_REASONS) < 16:
            _REASONS[reason] = _REASONS.get(reason, 0) + 1

    def _oid(value):
        return hex(id(value))

    def _scalar(value):
        if value is None or type(value) in (bool, int):
            return value
        if type(value) is str:
            return value[:96]
        if type(value) is float and value == value and value not in (float('inf'), -float('inf')):
            return value
        return '<' + type(value).__name__[:64] + '>'

    def _basename(value):
        return value.replace('\\', '/').rsplit('/', 1)[-1] if isinstance(value, str) else ''

    # ---------------------------------------------------------------- discovery

    def _context():
        _need(_CTX is not None and _REAL is not None, 'crit_runtime_not_loaded')
        ctx, report = _CTX()
        _need(ctx is not None, report.get('reason') or 'binding_unavailable')
        return ctx, report

    def _current_context(module=None, diagnostics=True):
        """Coordinator contract shim; delegates to the crit runtime's own guard."""
        _need(_CTX is not None, 'crit_runtime_not_loaded')
        return _CTX(module, diagnostics)

    def _character_module():
        for name in ('com.data.cdata.character', 'data.cdata.character',
                     'cdata.character', 'com.data.cdata.skin'):
            module = _sys.modules.get(name)
            if isinstance(module, _types.ModuleType):
                yield name, module

    def _proto_tables():
        """Bounded scan for protoid -> config mappings exposed by cdata modules."""
        tables = []
        for name, module in _character_module():
            for attr, value in list(vars(module).items()):
                if not isinstance(value, dict) or not value or len(value) > 20000:
                    continue
                keys = list(value.keys())[:8]
                if not keys or not all(type(k) is int for k in keys):
                    continue
                sample = value[keys[0]]
                if isinstance(sample, (dict, list)) or hasattr(sample, '__dict__'):
                    tables.append({'module': name, 'attr': attr, 'size': len(value),
                                   'sample_key': keys[0],
                                   'sample_fields': ([k for k in list(vars(sample))[:16]]
                                                     if hasattr(sample, '__dict__') else
                                                     list(sample)[:16] if isinstance(sample, dict) else [])})
        return tables

    def _roster_containers(engine):
        """Name every list on the engine that looks like a friendly unit roster."""
        found = []
        for attr in ('battlePlayers', 'players', 'heroes', 'members', 'units', 'teamList'):
            value = getattr(engine, attr, _MISSING)
            if isinstance(value, list) and value:
                found.append({'attr': attr, 'len': len(value),
                              'entry_types': sorted({type(v).__name__ for v in value})[:6],
                              'entry_fields': ([k for k in list(vars(value[0]))[:16]]
                                               if hasattr(value[0], '__dict__') else [])})
        return found

    def _contract(ctx):
        helpers = ctx['helpers']
        fn = getattr(helpers, 'create_local_engine', None)
        info = {'module': getattr(helpers, '__name__', None)}
        if isinstance(fn, _types.FunctionType):
            code = fn.__code__
            info.update(found=True, name=fn.__name__, file=_basename(code.co_filename),
                        lineno=code.co_firstlineno,
                        varnames=list(code.co_varnames[:code.co_argcount]),
                        defaults=len(fn.__defaults__ or ()),
                        has_varargs=bool(code.co_flags & 0x04))
        else:
            info.update(found=False)
        return info

    def discover():
        """Read-only: report the injection slots that actually exist right now."""
        try:
            ctx, report = _context()
            engine = ctx['engine']
            tables = _proto_tables()
            return {'ok': True, 'version': VERSION, 'armed': bool(_ARMED), 'mode': MODE,
                    'contract': _contract(ctx),
                    'roster_containers': _roster_containers(engine),
                    'proto_tables': tables[:12],
                    'engine': {'class': type(engine).__name__,
                               'mode': _scalar(getattr(engine, 'battleMode', None)),
                               'entities': len(getattr(engine, 'entities', {}) or {})},
                    'crit_binding': report.get('reason'),
                    'note': 'proto_tables 为空说明 cdata 未在当前解释器暴露，需改用 clone 模式的运行时容器。'}
        except Exception as error:
            return {'ok': False, 'armed': bool(_ARMED),
                    'reason': str(error) if isinstance(error, _Rejected) else 'discover_failed:' + type(error).__name__}

    # ------------------------------------------------------------------ cloning

    def _protoid_of(entry):
        for attr in ('protoid', 'protoId', 'heroId', 'id'):
            value = getattr(entry, attr, _MISSING)
            if type(value) is int:
                return attr, value
        hero = getattr(getattr(entry, 'HeroComp', None), 'heroData', None)
        for attr in ('heroId', 'protoid'):
            value = getattr(hero, attr, _MISSING)
            if type(value) is int:
                return attr, value
        return None, None

    def _owned_protoids(ctx):
        owned = set()
        for index, entity in enumerate(ctx['engine'].entities.values()):
            _need(index < MAX_SCAN, 'entity_scan_limit_reached')
            attr, value = _protoid_of(entity)
            if value is not None:
                owned.add(value)
        return owned

    def _set_protoid(entry, protoid):
        touched = []
        for attr in ('protoid', 'protoId', 'heroId'):
            if type(getattr(entry, attr, _MISSING)) is int:
                setattr(entry, attr, protoid)
                touched.append(attr)
        hero = getattr(getattr(entry, 'HeroComp', None), 'heroData', None)
        if hero is not None:
            for attr in ('heroId', 'protoid'):
                if type(getattr(hero, attr, _MISSING)) is int:
                    setattr(hero, attr, protoid)
                    touched.append('heroData.' + attr)
        return touched

    def _next_uid(engine):
        key = id(engine)
        if key not in _UID_SEQ:
            highest = 0
            for uid in list((getattr(engine, 'entities', {}) or {}).keys())[:MAX_SCAN]:
                if type(uid) is int and uid > highest:
                    highest = uid
            _UID_SEQ[key] = highest + 1
        value = _UID_SEQ[key]
        _UID_SEQ[key] = value + 1
        return value

    _NO_CLONE = (int, float, str, bytes, bool, type, _types.ModuleType,
                 _types.FunctionType, _types.BuiltinFunctionType, _types.MethodType)

    def _clone_component(value, depth=3):
        """Copy nested state so a clone never mutates the template it came from.

        Lists/dicts are deliberately shared: the engine treats them as owned
        runtime state and rebuilding them detaches the unit from its scene.
        """
        if value is None or isinstance(value, _NO_CLONE):
            return value
        try:
            clone = _copy.copy(value)
        except Exception:
            return value
        if clone is value or depth <= 0:
            return clone
        if hasattr(clone, '__dict__'):
            for attr, inner in list(vars(clone).items())[:64]:
                if inner is None or isinstance(inner, _NO_CLONE):
                    continue
                if isinstance(inner, (list, dict, tuple, set, frozenset)):
                    continue
                if hasattr(inner, '__dict__'):
                    try:
                        setattr(clone, attr, _clone_component(inner, depth - 1))
                    except Exception:
                        pass
        return clone

    def _clone_into(engine, container, template, protoid):
        clone = _clone_component(template)
        _need(clone is not template, 'clone_not_created')
        touched = _set_protoid(clone, protoid)
        _need(bool(touched), 'clone_identity_fields_not_found')
        if type(getattr(clone, 'uid', None)) is int:
            setattr(clone, 'uid', _next_uid(engine))
            touched.append('uid')
        container.append(clone)
        _INJECTED.append({'container': container, 'protoid': protoid,
                          'before_len': len(container) - 1, 'touched': touched,
                          'object': clone})
        _TOTALS['injected'] += 1
        return touched

    def _choose_container(engine):
        for attr in ('battlePlayers', 'players', 'heroes', 'members', 'units'):
            value = getattr(engine, attr, _MISSING)
            if isinstance(value, list) and value and hasattr(value[0], '__dict__'):
                return attr, value
        raise _Rejected('friendly_roster_container_not_found')

    # ------------------------------------------------------------------- apply

    def _apply(engine, targets):
        attr, container = _choose_container(engine)
        template = container[0]
        before = len(container)
        owned = _owned_in_engine(engine)
        # 同一容器里已有的（含上次 apply_now 注入的）也算已拥有，避免重复注入
        try:
            for _idx, _ent in enumerate(container[:MAX_SCAN]):
                _pa, _pv = _protoid_of(_ent)
                if _pv is not None:
                    owned.add(_pv)
        except Exception:
            pass
        injected = []
        _TOTALS['planned'] += len(targets)
        for protoid in targets:
            if protoid in owned:
                _TOTALS['skipped_owned'] += 1
                _count('already_owned:' + str(protoid))
                continue
            if len(injected) >= MAX_INJECT:
                _TOTALS['skipped_cap'] += 1
                _count('inject_cap_reached')
                break
            try:
                touched = _clone_into(engine, container, template, protoid)
                injected.append({'protoid': protoid, 'touched': touched,
                                 'container_attr': attr})
            except Exception as error:
                _count('clone_failed:' + type(error).__name__)
        return {'container': attr, 'before_len': before,
                'after_len': len(container), 'injected': injected}

    def _owned_in_engine(engine):
        owned = set()
        for index, entity in enumerate((getattr(engine, 'entities', {}) or {}).values()):
            if index >= MAX_SCAN:
                break
            _, value = _protoid_of(entity)
            if value is not None:
                owned.add(value)
        return owned

    def _wrapper(original):
        def create_local_engine_inject(*args, **kwargs):
            engine = original(*args, **kwargs)
            if not _ARMED:
                return engine
            try:
                # Second battle in the same process: containers are rebuilt, so
                # injection is replayed per engine and never cached.
                _apply(engine, _TARGETS)
            except Exception as error:
                _count('inject_failed:' + type(error).__name__)
            return engine
        return create_local_engine_inject

    def enable(targets):
        """Install the create_local_engine wrapper. Takes effect on the next battle."""
        global _ARMED, _TARGETS, _WRAP, _LAST
        was_armed = _ARMED
        installed = None
        try:
            _need(not _ARMED, 'already_armed_call_disable_first')
            _need(isinstance(targets, (list, tuple)) and targets, 'targets_must_be_non_empty_sequence')
            clean = []
            for item in targets:
                _need(type(item) is int and 0 < item < 10 ** 9, 'protoid_must_be_positive_int')
                if item not in clean:
                    clean.append(item)
            _need(len(clean) <= MAX_INJECT, 'too_many_targets')
            ctx, report = _context()
            helpers = ctx['helpers']
            original = getattr(helpers, 'create_local_engine', None)
            _need(isinstance(original, _types.FunctionType), 'create_local_engine_missing')
            _need(_basename(original.__code__.co_filename) == 'helpers.py',
                  'create_local_engine_not_helpers_py')
            if _WRAP is not None and _WRAP['original'] is not original:
                _WRAP = None
                raise _Rejected('helpers_module_replaced_by_other_code')
            new = _wrapper(original)
            setattr(helpers, 'create_local_engine', new)
            installed = (helpers, original, new)
            _need(getattr(helpers, 'create_local_engine') is new, 'wrapper_install_did_not_stick')
            _WRAP = {'owner': helpers, 'name': 'create_local_engine',
                     'original': original, 'new': new}
            _TARGETS = tuple(clean)
            _ARMED = True
            _LAST = {'ok': True, 'operation': 'enabled', 'targets': list(_TARGETS),
                     'applies_from': 'next_battle', 'totals': dict(_TOTALS),
                     'note': '当前战斗不会被改写；下一场本地单人战斗开始时注入。'}
            return _LAST
        except Exception as error:
            # A guard failure must never disarm a wrapper that was already live.
            if installed is not None and not was_armed:
                try:
                    owner, original, new = installed
                    if getattr(owner, 'create_local_engine', None) is new:
                        setattr(owner, 'create_local_engine', original)
                except Exception:
                    pass
                _WRAP = None
            _ARMED = was_armed
            reason = str(error) if isinstance(error, _Rejected) else 'enable_failed:' + type(error).__name__
            _LAST = {'ok': False, 'reason': reason, 'armed': bool(_ARMED)}
            return _LAST

    def apply_now():
        """Inject into the battle already running (no restart needed)."""
        global _LAST
        try:
            _need(_ARMED, 'enable_first')
            ctx, _report = _context()
            result = _apply(ctx['engine'], _TARGETS)
            _LAST = {'ok': True, 'operation': 'apply_now', 'targets': list(_TARGETS),
                     'result': result, 'totals': dict(_TOTALS),
                     'note': '当前引擎已追加实体；模型、技能表是否刷新需 inspect 确认。'}
            return _LAST
        except Exception as error:
            _LAST = {'ok': False, 'reason': str(error) if isinstance(error, _Rejected)
                     else 'apply_now_failed:' + type(error).__name__,
                     'armed': bool(_ARMED)}
            return _LAST

    # ------------------------------------------------------------------ status

    def status():
        installed = (_WRAP is not None and
                     getattr(_WRAP['owner'], _WRAP['name'], None) is _WRAP['new'])
        holders = []
        for record in _INJECTED:
            container = record['container']
            holders.append({'protoid': record['protoid'],
                            'before_len': record['before_len'],
                            'current_len': len(container),
                            'touched': record['touched']})
        return {'ok': True, 'version': VERSION, 'mode': MODE, 'armed': bool(_ARMED),
                'targets': list(_TARGETS), 'wrapper_installed': bool(installed),
                'injected_records': holders, 'totals': dict(_TOTALS),
                'guard_reasons': dict(_REASONS), 'last': _LAST,
                'scope_note': '仅本地单人 PVE；账号所有权与服务端校验场景不在范围内。',
                'rollback_note': '恢复 wrapper 不会移除当前引擎中已经生成的单位。'}

    def disable():
        """Restore the wrapper; trim only the entries this module appended."""
        global _ARMED, _WRAP, _TARGETS, _LAST
        _ARMED = False
        restored, trims, failures = 0, 0, []
        if _WRAP is not None:
            try:
                owner = _WRAP['owner']
                if getattr(owner, _WRAP['name'], None) is _WRAP['new']:
                    setattr(owner, _WRAP['name'], _WRAP['original'])
                    if getattr(owner, _WRAP['name']) is _WRAP['original']:
                        restored = 1
                    else:
                        failures.append('wrapper_restore_did_not_stick')
                elif getattr(owner, _WRAP['name'], None) is not _WRAP['original']:
                    failures.append('wrapper_left_to_later_code')
            except Exception as error:
                failures.append('wrapper_restore_failed:' + type(error).__name__)
        for record in reversed(_INJECTED):
            container = record['container']
            try:
                obj = record.get('object')
                if obj is not None:
                    removed = False
                    for idx in range(len(container) - 1, -1, -1):
                        try:
                            if container[idx] is obj:
                                del container[idx]
                                removed = True
                        except Exception:
                            pass
                    if removed:
                        trims += 1
                elif len(container) > record['before_len']:
                    del container[record['before_len']:]
                    trims += 1
            except Exception as error:
                failures.append('trim_failed:' + type(error).__name__)
        _INJECTED.clear()
        _TARGETS = tuple()
        _WRAP = None
        _LAST = {'ok': not failures, 'restored': restored, 'trimmed_containers': trims,
                 'failures': failures,
                 'note': '已生成的单位与已结算的战斗不回收。'}
        return _LAST

    _ROSTER_INJECT_LOADED = True
