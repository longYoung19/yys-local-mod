"""Opt-in critRate override for verified local-renderer battle bindings.

Definitions only on load. The switch survives scene changes in this process.
Only explicit probe/enable/refresh discover modules; getters never scan GC or
sys.modules. Static references and a bounded set of scalar statistics are retained.
Restoring descriptors does not undo damage or values already cached by gameplay.
"""

if not globals().get('_CRIT_ALL_MODES_MODULE_LOADED', False):
    import sys as _sys
    import types as _types
    import _weakref as _weakref

    VERSION = '4.0.0-eight-stats'
    # One source for initial validation and subsequent per-property guards.
    _SOLO_ROUTES = {
        27: ('RuneFbEngine', 'RuneFbScene'),
        1000: ('TeamFbEngine', 'TeamFbScene'),
        29: ('AwakeFbEngine', 'AwakeFbScene'),
        528: ('NewExpEngine', 'GoldBattleScene'),
        266: ('ChallengeFbEngine', 'ChallengeFbScene'),
        4000: ('JiejieTuPoSingleEngine', 'JiejieTuPoSingleScene'),
        1031: ('HunlingNormalBattleEngine', 'HunlingNormalBattleScene'),
        1032: ('HunlingBossBattleEngine', 'HunlingBossBattleScene'),
    }
    def _matches_solo_route(engine, scene):
        pair = _SOLO_ROUTES.get(engine.battleMode)
        return pair is not None and type(engine).__name__ == pair[0] and type(scene).__name__ == pair[1]

    DEFAULT_TARGET = 0.0
    _TARGET = DEFAULT_TARGET
    _ARMED = False
    _GLOBALS = None
    _REGISTRY = {}
    _MISSING = object()
    _MAX_OWNERS = 32
    _SCAN_LIMIT = 4096
    _SAMPLE_LIMIT = 24
    _MODE_LIMIT = 16
    _REASON_LIMIT = 16
    _MODE_STATS = {}
    _REASONS = {}
    _TOTAL = {'getter_calls': 0, 'overrides': 0, 'formula_hits': None,
              'other_mode_overrides': 0, 'other_reasons': 0}
    _LAST_HIT = None
    _BATTLE_HITS = []
    _LAST_DISABLE = None

    class _Rejected(Exception):
        pass

    def _basename(value):
        return value.replace('\\', '/').rsplit('/', 1)[-1] if isinstance(value, str) else ''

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

    def _label(value):
        cls = type(value)
        return (str(cls.__module__)[:96] + '.' + str(cls.__name__)[:96])

    def _failure(stage, error):
        return str(error) if isinstance(error, _Rejected) else stage + ':' + type(error).__name__

    def _require(condition, reason):
        if not condition:
            raise _Rejected(reason)

    def _deref(value):
        # Do not call arbitrary callable game objects.
        return value() if isinstance(value, _weakref.ReferenceType) else value

    def _identity_in(value, sequence):
        _require(isinstance(sequence, (list, tuple)), 'controller_container_unconfirmed')
        return any(item is value for item in sequence)

    def _engine_namespace(engine):
        candidates = []
        for owner in type(engine).__mro__:
            fn = vars(owner).get('getLocalController')
            if (isinstance(fn, _types.FunctionType) and
                    _basename(fn.__code__.co_filename) == 'BattleEngine.py' and
                    not any(fn is old for old in candidates)):
                candidates.append(fn)
        _require(len(candidates) == 1, 'BattleEngine_base_namespace_not_unique')
        fn = candidates[0]
        namespace = fn.__globals__
        const, helpers = namespace.get('const'), namespace.get('helpers')
        _require(isinstance(helpers, _types.ModuleType), 'actual_helpers_module_unavailable')
        _require(const is not None, 'actual_const_unavailable')
        _require(callable(getattr(helpers, 'isSSEntity', None)), 'actual_isSSEntity_unavailable')
        return fn, const, helpers

    def _observed_presence(value, name):
        try:
            return hasattr(value, name)
        except Exception:
            return 'unreadable'

    def _current_context(module=None, diagnostics=True):
        """Return transient references and a separate scalar-only observation."""
        module = _GLOBALS if module is None else module
        report = {'binding_ok': False, 'reason': 'globals_not_bound',
                  'component_coverage': 'not_sampled'}
        try:
            _require(isinstance(module, _types.ModuleType), 'globals_not_bound')
            if diagnostics:
                report['globals_module'] = _scalar(vars(module).get('__name__'))
            scene = vars(module).get('currGameScene')
            _require(scene is not None, 'current_scene_unavailable')
            if diagnostics:
                report['scene_class'] = _label(scene)
            render = getattr(scene, 'battleRender', None)
            _require(render is not None, 'current_battle_renderer_unavailable')
            if diagnostics:
                report['renderer_class'] = _label(render)
                report['renderer_observed_fields'] = {
                    name + '_present': _observed_presence(render, name)
                    for name in ('localController', 'myCampId', 'myControllerUid')
                }
                report['renderer_fields_are_ownership_evidence'] = False
            controller = getattr(render, 'localController', None)
            _require(controller is not None, 'renderer_has_no_localController_uncovered')
            _require(getattr(controller, 'localRender', None) is render,
                     'controller_localRender_mismatch')
            engine = getattr(controller, 'battleEngine', None)
            _require(engine is not None, 'controller_battleEngine_unavailable')
            if diagnostics:
                report.update(engine_id=_oid(engine), engine_class=_label(engine),
                              battle_mode=_scalar(getattr(engine, 'battleMode', None)),
                              engine_location=_scalar(getattr(engine, 'engineLocation', None)))
            fn, const, helpers = _engine_namespace(engine)
            factory = getattr(helpers, 'create_local_engine', None)
            _require(isinstance(factory, _types.FunctionType) and
                     _basename(factory.__code__.co_filename) == 'helpers.py',
                     'actual_create_local_engine_function_unconfirmed')
            factory_globals = factory.__globals__.get('Globals')
            _require(isinstance(factory_globals, _types.ModuleType), 'actual_factory_Globals_unavailable')
            _require(factory_globals is module, 'actual_factory_Globals_binding_mismatch')
            specs = getattr(engine, 'specControllers', _MISSING)
            _require(not _identity_in(controller, specs), 'current_controller_is_spectator')
            _require(_identity_in(controller, getattr(engine, 'controllers', _MISSING)),
                     'current_controller_not_in_engine')
            locations = const.BattleLocation
            _require(type(render).__name__=='LocalBattleRender' and type(controller).__name__=='LocalBattleController' and len(specs)==0,'local_render_and_no_spectators_required')
            if diagnostics:
                report.update(controller_count=len(engine.controllers),
                              players_count=len(engine.battlePlayers),
                              renderer_type=type(render).__name__)
            _require(engine.engineLocation == locations.LOCAL, 'local_solo_required')
            _require(len(engine.controllers)==1 and len(engine.battlePlayers)==1,
                     'single_player_and_controller_required')
            _require(engine.getLocalController() is controller, 'local_controller_identity_mismatch')
            _require(_matches_solo_route(engine, scene), 'unconfirmed_solo_pve_engine')
            replay_fn = getattr(engine, 'is_replay_battle', None)
            _require(callable(replay_fn) and getattr(replay_fn, '__self__', None) is engine,
                     'bound_replay_predicate_unavailable')
            replay = replay_fn()
            _require(type(replay) in (bool, int), 'replay_state_unconfirmed')
            _require(not replay, 'replay_excluded')
            _require(engine.battleState == const.BattleState.BS_STARTED, 'battle_not_started')
            _require(isinstance(engine.entities, dict), 'engine_entities_not_dictionary')
            camp = getattr(controller, 'ctrlCamp', _MISSING)
            _require(isinstance(camp, int) and not isinstance(camp, bool), 'controller_camp_unconfirmed')
            report.update(binding_ok=True, reason='verified_current_local_renderer_binding')
            if diagnostics:
                report.update(controller_id=_oid(controller), player_camp=int(camp),
                              controller_count=len(engine.controllers),
                              generation_observed=_scalar(getattr(engine, 'battleStateStartTime', None)))
            context = {'engine': engine, 'controller': controller, 'render': render,
                       'module': module, 'base_function': fn, 'const': const,
                       'helpers': helpers, 'predicate': helpers.isSSEntity, 'camp': camp}
            return context, report
        except Exception as error:
            report['reason'] = _failure('current_binding_failed', error)
            return None, report

    def _globals_candidates():
        candidates = []
        seen = set()

        def add(value):
            if isinstance(value, _types.ModuleType) and id(value) not in seen:
                seen.add(id(value))
                candidates.append(value)

        modules = list(_sys.modules.items())
        for name, module in modules:
            if not isinstance(module, _types.ModuleType):
                continue
            if isinstance(name, str) and name.rsplit('.', 1)[-1] == 'Globals':
                add(module)
            namespace = vars(module)
            helpers = namespace.get('helpers')
            for candidate in (module, helpers):
                if not isinstance(candidate, _types.ModuleType):
                    continue
                factory = vars(candidate).get('create_local_engine')
                if (isinstance(factory, _types.FunctionType) and
                        _basename(factory.__code__.co_filename) == 'helpers.py'):
                    add(factory.__globals__.get('Globals'))
        return candidates

    def _discover_globals():
        global _GLOBALS
        candidates = _globals_candidates()
        successful, observations = [], []
        for module in candidates:
            context, report = _current_context(module)
            observations.append((module, report))
            if context is not None:
                successful.append((module, context, report))
        if len(successful) == 1:
            _GLOBALS, context, report = successful[0]
            report['globals_candidates_seen'] = len(candidates)
            return context, report
        if len(successful) > 1:
            _GLOBALS = None
            return None, {'binding_ok': False, 'reason': 'multiple_verified_Globals_bindings',
                          'globals_candidates_seen': len(candidates), 'component_coverage': 'not_sampled'}
        if len(observations) == 1:
            _GLOBALS, report = observations[0]
            report['globals_candidates_seen'] = 1
            return None, report
        for module, report in observations:
            if module is _GLOBALS:
                report['globals_candidates_seen'] = len(candidates)
                return None, report
        _GLOBALS = None
        return None, {'binding_ok': False, 'reason': 'no_verified_Globals_binding',
                      'globals_candidates_seen': len(candidates), 'component_coverage': 'not_sampled',
                      'candidate_reasons': [r['reason'] for _, r in observations[:_SAMPLE_LIMIT]]}

    def _legacy_blocker():
        baseline=_sys.modules.get('__solo_stability_22__')
        if getattr(baseline,'_ARMED',False) or getattr(baseline,'_REGISTRY',None):
            return 'disable_2_2_first'
        previous=_sys.modules.get('__solo_stability_21__')
        if getattr(previous,'_ARMED',False) or getattr(previous,'_REGISTRY',None):
            return 'disable_2_1_first'
        prior=_sys.modules.get('__yuhun_crit_all_modes_v2__')
        if getattr(prior,'_ARMED',False) or getattr(prior,'_REGISTRY',None):
            return 'previous_build_not_disabled'
        for name in ('__yuhun_crit95_trial__', '__yuhun_crit100_single_v1__'):
            module = _sys.modules.get(name)
            if not isinstance(module, _types.ModuleType):
                continue
            state = vars(module).get('_STATE')
            if type(state) is not dict:
                if state is not None:
                    return name + ':unrecognized_STATE_requires_cleanup'
                continue
            if state.get('active') or state.get('armed') or state.get('registration_attempted'):
                return name + ':legacy_state_requires_disable'
            owner, replacement = state.get('owner'), state.get('replacement', _MISSING)
            if (isinstance(owner, type) and replacement is not _MISSING and
                    vars(owner).get('critRate', _MISSING) is replacement):
                return name + ':legacy_descriptor_requires_disable'
        return None

    def _descriptor(component):
        global _ARMED
        for owner in type(component).__mro__:
            descriptor = vars(owner).get('critRate', _MISSING)
            if descriptor is _MISSING:
                continue
            record = _REGISTRY.get(owner)
            if record is not None:
                if descriptor is not record['replacement']:
                    _ARMED = False
                    raise _Rejected('tracked_descriptor_changed_by_other_code')
                return owner, record['original'], record
            _require(type(descriptor) is property and descriptor.fget is not None,
                     'critRate_not_plain_property')
            code = getattr(descriptor.fget, '__code__', None)
            _require(_basename(getattr(code, 'co_filename', None)) == 'AttrCalc.py',
                     'critRate_source_unverified')
            _require({'baseCritRate', '_critRateAdditionVal', '_critRateAdditionRate'}.issubset(
                set(getattr(code, 'co_names', ()))), 'critRate_formula_names_unverified')
            return owner, descriptor, None
        raise _Rejected('critRate_descriptor_missing')

    def _real_entity(component, context):
        candidate = _deref(getattr(component, 'entity', None))
        _require(candidate is not None, 'component_entity_unavailable')
        engine = getattr(candidate, 'battleEngine', None)
        _require(engine is context['engine'], 'component_not_in_current_engine')
        uid = getattr(candidate, 'uid', _MISSING)
        _require(uid is not _MISSING, 'entity_uid_unavailable')
        entity = engine.entities.get(uid)
        _require(entity is not None, 'entity_not_in_engine_container')
        _require(getattr(entity, 'battleEngine', None) is engine, 'real_entity_engine_mismatch')
        _require(getattr(entity, 'AttrComp', None) is component, 'real_entity_component_mismatch')
        _require(getattr(entity, 'camp', _MISSING) == context['camp'], 'entity_not_friendly_camp')
        _require(bool(context['predicate'](entity)), 'entity_not_shikigami')
        return entity

    def _count_reason(reason):
        if reason in _REASONS or len(_REASONS) < _REASON_LIMIT:
            _REASONS[reason] = _REASONS.get(reason, 0) + 1
        else:
            _TOTAL['other_reasons'] += 1

    # Store verified static code identities and scalar counters only.
    # Each call still checks live player identity, mode and component ownership.
    _CACHE = None
    _METRICS = [0, 0.0, 0.0, 0, 0]
    _CLOCK = __import__('time').perf_counter
    _INF = float('inf')
    _MEASURE = True

    def _eligible_read(component, original, speed_only=False, stat=None):
        global _CACHE, _SPEED_COUNT
        if _GLOBALS is None:
            return False
        scene = vars(_GLOBALS).get('currGameScene')
        render = getattr(scene, 'battleRender', None)
        if render is None:
            return False
        ctrl = getattr(render,'localController',None)
        if ctrl is None or getattr(ctrl,'localRender',None) is not render:
            return False
        engine = getattr(ctrl,'battleEngine',None)
        if engine is None or getattr(engine,'battleStateStartTime',None) is None:
            return False
        mode = engine.battleMode
        if not _matches_solo_route(engine, scene):
            return False
        if type(render).__name__ != 'LocalBattleRender' or type(ctrl).__name__ != 'LocalBattleController':
            return False
        controllers, specs = engine.controllers, engine.specControllers
        if (not isinstance(controllers,(tuple,list)) or len(controllers)!=1 or controllers[0] is not ctrl or
            not isinstance(specs,(tuple,list)) or len(specs)!=0 or len(engine.battlePlayers)!=1 or
            engine.getLocalController() is not ctrl):
            return False
        stamp = engine.battleStateStartTime
        if type(stamp) not in (float,int) or not -_INF < stamp < _INF:
            return False
        camp = ctrl.ctrlCamp
        if not isinstance(camp,int) or isinstance(camp,bool):
            return False
        key = (id(engine),stamp,id(ctrl),id(scene),id(render),camp,mode,type(engine))
        cached = _CACHE
        if cached is None or key != cached[0]:
            ctx,why = _current_context(diagnostics=False)
            if ctx is None or ctx['engine'] is not engine or ctx['controller'] is not ctrl:
                return False
            fn=ctx['base_function']
            helpers=ctx['helpers']
            cached = (key,fn,ctx['const'],helpers,ctx['predicate'],helpers.create_local_engine)
            _CACHE = cached
            _METRICS[3]+=1
        _,fn,const,helpers,pred,factory = cached
        if (fn.__globals__.get('helpers') is not helpers or fn.__globals__.get('const') is not const or
            helpers.isSSEntity is not pred or helpers.create_local_engine is not factory or
            factory.__globals__.get('Globals') is not _GLOBALS or
            getattr(engine.getLocalController,'__func__',None) is not fn or
            engine.engineLocation != const.BattleLocation.LOCAL or
            engine.battleState != const.BattleState.BS_STARTED):
            return False
        replay = engine.is_replay_battle
        if getattr(replay,'__self__',None) is not engine:
            return False
        flag = replay()
        if type(flag) not in (bool,int) or flag or not isinstance(engine.entities,dict):
            return False
        candidate = _deref(getattr(component,'entity',None))
        if candidate is None or getattr(candidate,'battleEngine',None) is not engine:
            return False
        entity = engine.entities.get(getattr(candidate,'uid',_MISSING))
        if (entity is None or entity.battleEngine is not engine or entity.AttrComp is not component or
            entity.camp != camp or not pred(entity)):
            return False
        delta=_bonus_for(key,entity,helpers,original,'speed' if speed_only else (stat or 'critRate'))
        if stat:return delta
        if speed_only:
            if not _SPEED_SAMPLING:
                _SPEED_COUNT+=1
                if mode in (1031,1032):
                    bucket=_SPEED_BY_ROUTE.get(mode)
                    if bucket is None:
                        bucket={}
                        _SPEED_BY_ROUTE[mode]=bucket
                    if len(bucket)<16 and id(component) not in bucket:
                        bucket[id(component)]=(original,original+delta)
                if len(_SPEED_ROWS)<12:
                    _SPEED_ROWS.append([mode,original,original+delta])
            return delta
        if not _BATTLE_HITS or _BATTLE_HITS[-1]['identity']!=key[:2]:
            _BATTLE_HITS.append({'identity':key[:2], 'mode':mode, 'reads':0, 'value':None, 'bonus':delta/100.0})
            del _BATTLE_HITS[:-16]
        row=_BATTLE_HITS[-1]
        if 'components' not in row:
            row.update(components={}, player_camp=int(camp), engine=type(engine).__name__, scene=type(scene).__name__)
        parts=row['components']
        ref=id(component)
        if ref in parts:
            parts[ref][1]+=1
        elif len(parts)<16:
            parts[ref]=[original,1]
        row['reads']+=1
        row['bonus']=delta/100.0
        return (delta,)

    import json as _pace_json
    import hashlib as _pace_hash
    _PACE_FILE = None
    _PACE_BATTLE = None
    _PACE_RULES = {}
    _PACE_MEMO = {}
    _PACE_RECENT = {}
    _PACE_NOTE = 'default'

    def _pace_key(proto, uid, name):
        if type(uid) in (str,int) and not isinstance(uid,bool) and uid not in ('0','',0,-1,'-1') and len(str(uid))<=96:
            token = _pace_hash.sha256((str(proto)+'/'+str(uid)).encode()).hexdigest()[:20]
            return 'u:'+token
        return 'n:'+name

    def _pace_name(proto, helpers=None):
        if type(proto) is not int or proto<=0:return ''
        data=getattr(_sys.modules.get('com.data.cdata.hero'),'data',None)
        if data is None:data=getattr(getattr(helpers,'DATA_HERO',None),'data',None)
        if data is None:return ''
        try:
            try:row=data[proto]
            except (IndexError,KeyError,TypeError,AttributeError):
                row=data.get(proto) if hasattr(data,'get') else None
            if row is None:return ''
            n=row.get('name') if hasattr(row,'get') else getattr(row,'name',None)
            return n.strip() if type(n) is str and 0<len(n.strip())<=32 else ''
        except Exception:return ''

    _FIELDS = ('attack','maxHp','defense','speed','critRate','critPower','debuffEnhance','debuffResist')
    _LIMITS = dict.fromkeys(_FIELDS,9999)
    _LIMITS.update(attack=999999,maxHp=999999,defense=999999)
    _EXTRA = {}
    _SKIP = {}
    _COUNTS = dict.fromkeys(_FIELDS,0)
    _APPLIED = dict.fromkeys(_FIELDS,0)
    _FORMULAS = {
        'attack':('_baseAttack','_attackAdditionVal','_attackAdditionRate'),
        'defense':('_baseDefense','_defenseAdditionVal','_defenseAdditionRate'),
        'maxHp':('_baseMaxHp','_maxHpAdditionVal','_maxHpAdditionRate'),
        'battleMaxHp':('_baseMaxHp','_maxHpAdditionVal','_maxHpAdditionRate'),
        'critPower':('baseCritPower','_critPowerAdditionVal','_critPowerAdditionRate'),
        'debuffEnhance':('_debuffEnhance',),
        'debuffResist':('_debuffResist',)
    }

    def _pace_load():
        global _PACE_NOTE
        _PACE_NOTE='default'
        if not _PACE_FILE:return {}
        try:
            with open(_PACE_FILE,'rb') as f:raw=f.read(262145)
            if len(raw)>262144:raise ValueError()
            doc=_pace_json.loads(raw.decode('utf-8'))
            rules=doc['rules']
            if doc['schema']!=4 or not isinstance(rules,dict) or len(rules)>2048:raise ValueError()
            out={}
            for k,v in rules.items():
                if type(v) is not dict or type(k) is not str:continue
                n=v.get('name')
                if type(n) is not str or not 0<len(n)<=32:continue
                if k!='n:'+n and not (k.startswith('u:') and len(k)==22):continue
                if any(attr not in _LIMITS or type(x) is not int or not 0<=x<=_LIMITS[attr]
                       for attr,x in v.items() if attr!='name'):continue
                out[k]=v
            _PACE_NOTE='loaded'
            return out
        except FileNotFoundError:return {}
        except Exception:
            _PACE_NOTE='invalid'
            return {}

    def _bonus_for(battle,entity,helpers,raw,stat):
        global _PACE_BATTLE,_PACE_RULES
        if _PACE_BATTLE!=battle:
            _PACE_BATTLE=battle
            _PACE_RULES=_pace_load()
            _PACE_MEMO.clear()
            _PACE_RECENT.clear()
        _COUNTS[stat]+=1
        proto=getattr(entity,'protoid',None)
        h=getattr(getattr(entity,'HeroComp',None),'heroData',None)
        uid=getattr(h,'heroUid',None)
        if type(uid) not in (int,str):uid=None
        if getattr(h,'heroId',proto) not in (None,proto,str(proto)):return 0
        identity=(id(entity),proto,uid)
        row=_PACE_MEMO.get(identity)
        if row is None:
            name=_pace_name(proto,helpers)
            if not name:return 0
            k=_pace_key(proto,uid,name)
            values={}
            for key in ('n:'+name,k):
                item=_PACE_RULES.get(key)
                if item and item.get('name')==name:values.update(item)
            row=(k,name,values)
            if len(_PACE_MEMO)<64:_PACE_MEMO[identity]=row
        k,name,values=row
        if stat=='speed' and k not in _PACE_RECENT and len(_PACE_RECENT)<16:
            _PACE_RECENT[k]={'key':k,'name':name,'speed':raw,'last':True}
        bonus=values.get(stat,0)
        if bonus:_APPLIED[stat]+=1
        return bonus

    def _extra_reader(rec):
        attr=rec['attr']
        stat='maxHp' if attr=='battleMaxHp' else attr
        get=rec['original'].fget
        def read(component):
            # Evaluate the actual accessor just once. Resistance can trigger an event.
            original=get(component)
            if (_EXTRA.get(attr) is not rec or type(original) not in (int,float) or
                not -_INF<original<_INF):return original
            try:
                if vars(rec['owner']).get(attr) is not rec['new']:return original
                delta=_eligible_read(component,original,stat=stat)
                if not delta or type(delta) is not int:return original
                if stat in ('maxHp','attack','defense'):
                    if stat=='maxHp' and (original<=0 or getattr(component,'changeModelShield',False)):return original
                    result=original+delta
                else:
                    result=original+delta/100.0
                return result if -_INF<result<_INF else original
            except Exception as err:
                _count_reason(attr+':'+type(err).__name__)
                return original
        return read

    def _prepare_stats(owner):
        if getattr(owner,'__name__','')!='AttrCalc' or owner.__module__!='AttrCalc':return
        for attr,names in _FORMULAS.items():
            if attr in _EXTRA:continue
            try:
                prop=vars(owner).get(attr)
                code=getattr(getattr(prop,'fget',None),'__code__',None)
                if type(prop) is not property or not code or _basename(code.co_filename)!='AttrCalc.py' or not set(names).issubset(code.co_names):
                    _SKIP[attr]='property_not_verified'
                    continue
                rec={'attr':attr,'owner':owner,'original':prop}
                rec['new']=property(_extra_reader(rec),prop.fset,prop.fdel,prop.__doc__)
                setattr(owner,attr,rec['new'])
                _EXTRA[attr]=rec
                _SKIP.pop(attr,None)
            except Exception as err:_SKIP[attr]=type(err).__name__

    def _restore_stats():
        conflicts=[]
        for attr,rec in list(_EXTRA.items()):
            try:
                current=vars(rec['owner']).get(attr)
                if current is rec['new']:setattr(rec['owner'],attr,rec['original'])
                elif current is not rec['original']:conflicts.append(attr)
                del _EXTRA[attr]
            except Exception:conflicts.append(attr)
        return conflicts

    def attribute_status():
        return {'defaults':dict.fromkeys(_FIELDS,0),'reads':dict(_COUNTS),'applied':dict(_APPLIED),
                'skipped':dict(_SKIP),'installed':{a:vars(r['owner']).get(a) is r['new'] for a,r in _EXTRA.items()}}

    SPEED_DELTA = 0
    _SPEED = None
    _SPEED_COUNT = 0
    _SPEED_BY_ROUTE = {}
    _SPEED_ERR = 0
    _SPEED_ROWS = []
    _SPEED_CHECKS = []
    _SPEED_SAMPLING = False
    _SPEED_NOTES = None

    def _speed_property(owner):
        prop = vars(owner).get('speed')
        _require(type(prop) is property and prop.fget is not None, 'speed_property_unavailable')
        code = getattr(prop.fget,'__code__',None)
        _require(code is not None and _basename(code.co_filename)=='AttrCalc.py' and
                 {'baseSpeed','_speedAdditionVal','_speedAdditionRate'}.issubset(code.co_names),
                 'speed_formula_unverified')
        return prop

    def _speed_getter(rec):
        original=rec['original'].fget
        def read_speed(component):
            global _SPEED_COUNT, _SPEED_ERR
            val=original(component)
            if _SPEED is not rec or type(val) not in (int,float) or not -_INF < val < _INF:
                return val
            try:
                if vars(rec['owner']).get('speed') is not rec['new']:
                    return val
                delta=_eligible_read(component,val,True)
                return val+delta if type(delta) is int and delta else val
            except Exception as exc:
                _SPEED_ERR+=1
                _count_reason('speed:'+type(exc).__name__)
                return val
        return read_speed

    def prepare_speed(game_globals,owner):
        global _SPEED,_GLOBALS,_SPEED_NOTES
        if _SPEED is not None:
            if owner is _SPEED["owner"] and _SKIP:_prepare_stats(owner)
            return vars(_SPEED['owner']).get('speed') is _SPEED['new']
        if not isinstance(game_globals,_types.ModuleType) or not isinstance(owner,type):
            return False
        if _legacy_blocker() is not None or (_GLOBALS is not None and _GLOBALS is not game_globals):
            return False
        try:
            _require(owner.__name__=='AttrCalc' and owner.__module__=='AttrCalc','speed_owner_mismatch')
            original=_speed_property(owner)
            rec={'owner':owner,'original':original}
            rec['new']=property(_speed_getter(rec),original.fset,original.fdel,original.__doc__)
            _GLOBALS=game_globals
            _SPEED=rec
            setattr(owner,'speed',rec['new'])
            _require(vars(owner).get('speed') is rec['new'],'speed_install_failed')
            _SPEED_NOTES=None
            _prepare_stats(owner)
            return True
        except Exception as exc:
            _SPEED_NOTES=_failure('speed_prepare',exc)
            _restore_speed()
            return False

    def _restore_speed():
        global _SPEED,_PACE_BATTLE
        _PACE_BATTLE=None
        _PACE_MEMO.clear()
        _PACE_RECENT.clear()
        _PACE_RULES.clear()
        rec=_SPEED
        if rec is None:return None
        curr=vars(rec['owner']).get('speed')
        if curr is rec['new']:
            setattr(rec['owner'],'speed',rec['original'])
            if vars(rec['owner']).get('speed') is not rec['original']:
                return 'speed_not_restored'
        _SPEED=None
        if curr is not rec['new'] and curr is not rec['original']:
            return 'external_speed_change_untouched'
        return None

    def speed_status(sample=False):
        global _SPEED_SAMPLING
        active=_SPEED is not None and vars(_SPEED['owner']).get('speed') is _SPEED['new']
        if sample and active and not _SPEED_CHECKS:
            context,report=_current_context()
            if context is not None:
                check=[]
                _SPEED_SAMPLING=True
                try:
                    for n,entity in enumerate(context['engine'].entities.values()):
                        if n>=32:break
                        c=getattr(entity,'AttrComp',None)
                        if c is None:continue
                        try:
                            old=_SPEED['original'].fget(c)
                            now=c.speed
                            ally=entity.camp==context['camp']
                            selected=bool(ally and context['predicate'](entity))
                            check.append({'class':'shikigami' if selected else ('other_ally' if ally else 'other_camp'),
                                          'original':_scalar(old),'current':_scalar(now)})
                        except Exception as exc:
                            check.append({'error':type(exc).__name__})
                    if any(r.get('class')=='shikigami' for r in check):
                        _SPEED_CHECKS.extend(check)
                finally:
                    _SPEED_SAMPLING=False
        return {'installed':active,'default_delta':SPEED_DELTA,'custom_rules':len(_PACE_RULES),'pace_source':_PACE_NOTE,'natural_reads':_SPEED_COUNT,
                'qiling_speed_reads':{str(k):list(v.values()) for k,v in _SPEED_BY_ROUTE.items()},
                'errors':_SPEED_ERR,'reason':_SPEED_NOTES,'first_reads':list(_SPEED_ROWS),'sample':list(_SPEED_CHECKS)}

    def _new_getter(record):
        original_getter=record['original'].fget
        def read(component):
            global _ARMED
            if not _ARMED:
                return original_getter(component)
            start=_CLOCK() if _MEASURE else 0
            val=original_getter(component)
            try:
                _TOTAL['getter_calls']+=1
                if vars(record['owner']).get('critRate') is not record['replacement']:
                    _ARMED=False
                    return val
                if type(val) in (int,float) and -_INF<val<_INF:
                    hit=_eligible_read(component,val)
                    if hit:
                        result=val+hit[0]/100.0 if hit[0] else val
                        _TOTAL['overrides']+=int(bool(hit[0]))
                        _BATTLE_HITS[-1]['value']=result
                        return result
                return val
            except Exception as error:
                _METRICS[4]+=1
                _count_reason(type(error).__name__)
                return val
            finally:
                if _MEASURE:
                    duration=_CLOCK()-start
                    _METRICS[0]+=1
                    _METRICS[1]+=duration
                    if duration>_METRICS[2]: _METRICS[2]=duration
        return read

    def timing():
        n,elapsed,peak,checks,errors=_METRICS
        return {'reads':n,'total_ms':round(elapsed*1000,4),'max_ms':round(peak*1000,4),
                'context_validations':checks,'guard_errors':errors,'formula_tracing':False}

    def prepare():
        global _ARMED,_GLOBALS
        try:
            _require(not _ARMED and not _REGISTRY and not _legacy_blocker(), 'already_active_or_conflict')
            old=_sys.modules.get('__yuhun_crit_all_modes_v2__')
            _require(old is not None and getattr(old,'_LOADED_PAYLOAD_SHA256',None)=='29de9d255694d8225c026eece11674984eea76d45d85457deae57a80af292256','previous_version_not_verified')
            module=vars(old).get('_GLOBALS')
            _require(module is _sys.modules.get('Globals') and isinstance(module,_types.ModuleType), 'globals_changed')
            _require(getattr(module.currGameScene,'battleRender',None) is None,'wait_for_lobby')
            owner=getattr(_sys.modules.get('AttrCalc'),'AttrCalc',None)
            _require(isinstance(owner,type) and _oid(owner)=='0x161999c10','prior_verified_owner_missing')
            prop=vars(owner).get('critRate')
            _require(type(prop) is property and _oid(prop)=='0x1620a89f0','prior_verified_property_missing')
            _require(_basename(prop.fget.__code__.co_filename)=='AttrCalc.py' and
                     {'baseCritRate','_critRateAdditionVal','_critRateAdditionRate'}.issubset(prop.fget.__code__.co_names),'unexpected_original_formula')
            _GLOBALS=module
            _install({owner:prop})
            _ARMED=True
            return status()
        except Exception as exc:
            return {'ok':False,'reason':_failure('prepare',exc),'armed':_ARMED}

    def _plans(context):
        plans, eligible = {}, 0
        for index, entity in enumerate(context['engine'].entities.values()):
            _require(index < _SCAN_LIMIT, 'entity_scan_limit_reached')
            component = getattr(entity, 'AttrComp', None)
            if component is None:
                continue
            try:
                _real_entity(component, context)
            except Exception:
                continue
            owner, original, record = _descriptor(component)
            value = original.fget(component)
            _require(type(value) in (int, float) and value == value and
                     value not in (float('inf'), -float('inf')), 'original_value_not_finite')
            eligible += 1
            if record is None:
                plans[owner] = original
        _require(eligible > 0, 'no_confirmed_friendly_shikigami')
        _require(len(_REGISTRY) + len(plans) <= _MAX_OWNERS, 'descriptor_owner_limit_reached')
        return plans, eligible

    def _install(plans):
        global _ARMED
        installed = []
        try:
            for owner, original in plans.items():
                _require(vars(owner).get('critRate', _MISSING) is original, 'descriptor_changed_during_install')
                record = {'owner': owner, 'original': original}
                record['replacement'] = property(_new_getter(record), original.fset, original.fdel, original.__doc__)
                _REGISTRY[owner] = record
                installed.append(record)
                setattr(owner, 'critRate', record['replacement'])
                _prepare_stats(owner)
                _require(vars(owner).get('critRate') is record['replacement'], 'descriptor_install_did_not_stick')
            return len(installed)
        except Exception:
            _ARMED = False
            _restore_stats()
            for record in reversed(installed):
                owner = record['owner']
                try:
                    if vars(owner).get('critRate', _MISSING) is record['replacement']:
                        setattr(owner, 'critRate', record['original'])
                    if vars(owner).get('critRate', _MISSING) is not record['replacement']:
                        _REGISTRY.pop(owner, None)
                except Exception:
                    pass
            raise

    def _registry_report():
        records = []
        for owner, record in _REGISTRY.items():
            current = vars(owner).get('critRate', _MISSING)
            records.append({'owner': str(owner.__module__)[:96] + '.' + str(owner.__name__)[:96],
                            'owner_id': _oid(owner), 'installed': current is record['replacement'],
                            'changed_by_other_code': current is not record['replacement'] and current is not record['original']})
        return records

    def _registry_integrity():
        """A discovered structural conflict disarms every installed owner."""
        global _ARMED
        for owner, record in _REGISTRY.items():
            if vars(owner).get('critRate', _MISSING) is not record['replacement']:
                _ARMED = False
                return 'tracked_descriptor_changed_by_other_code'
        return None

    def status():
        """No module/GC/entity scan and no critRate sample reads."""
        integrity_error = _registry_integrity()
        _, current = _current_context()
        registry = _registry_report()
        conflicts = any(item['changed_by_other_code'] for item in registry)
        missing = any(not item['installed'] for item in registry)
        return {'ok': True, 'module_loaded': True, 'version': VERSION,
                'armed': bool(_ARMED), 'target': _TARGET, 'modifier_kind':'flat_addition',
                'reason': ('descriptor_conflict' if conflicts or integrity_error else
                           'descriptor_not_installed' if missing else
                           'armed' if _ARMED else 'disabled'),
                'current': current, 'descriptors': registry,
                'timing':timing(), 'totals': dict(_TOTAL), 'battle_hits':list(_BATTLE_HITS),
                'by_mode': {key: dict(value) for key, value in _MODE_STATS.items()},
                'guard_reasons': dict(_REASONS),
                'last_hit': dict(_LAST_HIT) if _LAST_HIT else None,
                'last_disable': _LAST_DISABLE,
                'coverage_note': 'Current binding is checked; component coverage requires inspect_current. New owners require refresh.',
                'rollback_note': 'Descriptor restoration does not undo earlier damage or gameplay snapshots.'}

    def probe():
        """Discover current Globals and descriptors without installing a patch."""
        try:
            context, report = _discover_globals()
            if context is None:
                return {'ok': False, 'armed': bool(_ARMED), 'current': report, 'reason': report['reason']}
            plans, eligible = _plans(context)
            return {'ok': True, 'armed': bool(_ARMED), 'current': report,
                    'reason': 'current_binding_and_descriptors_verified',
                    'eligible_components': eligible, 'new_descriptor_owners': len(plans),
                    'legacy_blocker': _legacy_blocker()}
        except Exception as error:
            return {'ok': False, 'armed': bool(_ARMED), 'reason': _failure('probe_failed', error)}

    def enable(target=DEFAULT_TARGET):
        global _ARMED, _TARGET
        try:
            integrity_error = _registry_integrity()
            _require(integrity_error is None, integrity_error or 'descriptor_conflict')
            _require(type(target) is float and target == DEFAULT_TARGET,
                     'target_must_be_finite_probability_0_to_1')
            blocker = _legacy_blocker()
            _require(blocker is None, blocker or 'legacy_module_conflict')
            if _ARMED:
                _TARGET = float(target)
                result = status()
                result['operation'] = 'already_armed_target_set'
                return result
            _require(not _REGISTRY, 'pending_registry_cleanup_call_disable_first')
            context, report = _discover_globals()
            _require(context is not None, report['reason'])
            plans, eligible = _plans(context)
            _install(plans)
            _TARGET = float(target)
            _ARMED = True
            result = status()
            result.update(operation='enabled', eligible_components=eligible)
            return result
        except Exception as error:
            return {'ok': False, 'armed': bool(_ARMED), 'reason': _failure('enable_failed', error),
                    'current': _current_context()[1], 'descriptors': _registry_report()}

    def refresh():
        """Explicitly discover new owners; never silently replace a hot update."""
        try:
            integrity_error = _registry_integrity()
            _require(integrity_error is None, integrity_error or 'descriptor_conflict')
            _require(_ARMED, 'enable_before_refresh')
            blocker = _legacy_blocker()
            _require(blocker is None, blocker or 'legacy_module_conflict')
            _require(not any(item['changed_by_other_code'] for item in _registry_report()),
                     'tracked_descriptor_changed_by_other_code')
            context, report = _discover_globals()
            _require(context is not None, report['reason'])
            plans, eligible = _plans(context)
            installed = _install(plans)
            result = status()
            result.update(operation='refreshed', new_descriptor_owners=installed, eligible_components=eligible)
            return result
        except Exception as error:
            return {'ok': False, 'armed': bool(_ARMED), 'reason': _failure('refresh_failed', error),
                    'current': _current_context()[1], 'descriptors': _registry_report()}

    def inspect_current():
        """Explicit bounded entity scan/samples; sampled getters affect getter counts."""
        context, report = _current_context()
        if context is None:
            return {'ok': False, 'reason': report['reason'], 'current': report, 'samples': []}
        samples, checked, covered, unregistered, errors = [], 0, 0, 0, 0
        truncated = False
        try:
            for index, entity in enumerate(context['engine'].entities.values()):
                if index >= _SCAN_LIMIT:
                    truncated = True
                    break
                component = getattr(entity, 'AttrComp', None)
                if component is None:
                    continue
                checked += 1
                sample = {'entity_id': _oid(entity), 'hp':_scalar(getattr(component,'hp',None)),
                          'camp': _scalar(getattr(entity, 'camp', None))}
                try:
                    _real_entity(component, context)
                    sample['friendly_shikigami'] = True
                except Exception as error:
                    sample.update(friendly_shikigami=False, exclusion=_failure('entity_check_failed', error))
                try:
                    owner, original, record = _descriptor(component)
                    sample['owner'] = str(owner.__name__)[:48]
                    sample['registered'] = record is not None
                    if sample['friendly_shikigami']:
                        covered += int(record is not None)
                        unregistered += int(record is None)
                    if len(samples) < _SAMPLE_LIMIT:
                        sample['original_value'] = _scalar(original.fget(component))
                        sample['current_value'] = _scalar(getattr(component, 'critRate'))
                except Exception as error:
                    errors += 1
                    sample['error'] = _failure('descriptor_or_sample_failed', error)
                if len(samples) < _SAMPLE_LIMIT:
                    samples.append(sample)
            reason = ('descriptor_inspection_errors' if errors else 'disabled_original_values' if not _ARMED and not _REGISTRY else 'new_owner_requires_refresh' if unregistered
                      else 'scan_limit_reached' if truncated else 'current_components_inspected')
            report['component_coverage'] = reason
            return {'ok': not errors and not truncated, 'armed': bool(_ARMED), 'reason': reason,
                    'current': report, 'components_checked': checked, 'registered_friendly_components': covered,
                    'unregistered_friendly_components': unregistered, 'samples': samples,
                    'sampling_calls_getters': True, 'scan_truncated': truncated}
        except Exception as error:
            return {'ok': False, 'reason': _failure('inspect_failed', error), 'current': report, 'samples': samples}

    def disable():
        """Stop overrides first, restore only our descriptors, retry failed restores."""
        global _ARMED, _LAST_DISABLE, _CACHE
        _CACHE = None
        _ARMED = False
        restored, conflicts, failures = 0, [], []
        conflicts.extend(_restore_stats())
        try:
            note=_restore_speed()
            if note:conflicts.append(note)
        except Exception as exc:
            failures.append('speed:'+type(exc).__name__)
        for owner, record in list(_REGISTRY.items()):
            try:
                current = vars(owner).get('critRate', _MISSING)
                if current is record['replacement']:
                    setattr(owner, 'critRate', record['original'])
                    _require(vars(owner).get('critRate', _MISSING) is record['original'], 'restore_did_not_stick')
                    restored += 1
                elif current is not record['original']:
                    conflicts.append(str(owner.__name__)[:96] + ':later_descriptor_left_untouched')
                _REGISTRY.pop(owner, None)
            except Exception as error:
                failures.append(str(owner.__name__)[:96] + ':' + _failure('restore_failed', error))
        _LAST_DISABLE = {'restored_count': restored, 'conflicts': conflicts, 'failures': failures,
                         'pending_registry_entries': len(_REGISTRY)}
        return {'ok': not conflicts and not failures, 'armed': False,
                'reason': 'disabled_with_cleanup_notes' if conflicts or failures else 'disabled',
                'cleanup': dict(_LAST_DISABLE),
                'rollback_note': 'Future reads use original getters; past damage and gameplay snapshots are not rolled back.'}

    _CRIT_ALL_MODES_MODULE_LOADED = True
