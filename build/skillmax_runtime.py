"""Skill-max runtime: wrap SkillMgrComp.createSkillComp to use each skill's real hero cap.

Read-only until enable(); never touches skillList, cache, config, level, star, or
account data. The creation wrapper re-evaluates the target on every call.
The initSkill wrapper only compares the populated table after initialization.

Identity / cap / effect must use the SAME inputs as the original creation path:
  * final skill ID  -> createSkillComp's skillID argument
  * awake           -> self.entity.AttrComp.awake
  * is_monster      -> helpers.isMonsterEntity(self.entity)
Hero cap is applied only when identity is confirmed AND is_monster is False.
"""

import sys as _sys
import types as _types

VERSION = '1.0.0-skillmax'

if not globals().get('_SKILLMAX_LOADED', False):
    _ARMED = False
    _WRAP = None
    _TARGETS = set()
    _REASONS = {}
    _EVENTS = []
    _INIT_EVENTS = []
    _LAST = None
    _MAX_EVENTS = 256

    def _mod(name):
        m = _sys.modules.get(name)
        return m if isinstance(m, _types.ModuleType) else None

    def _helpers():
        return _mod('com.utils.helpers')

    def _skill_mod():
        return _mod('com.data.cdata.skill')

    def _mgr_class():
        m = _mod('battleengine.SkillMgrComp')
        if m is None:
            return None
        for obj in vars(m).values():
            if isinstance(obj, type) and obj.__name__ == 'SkillMgrComp':
                return obj
        return None

    def _skill_class():
        m = _mod('battleengine.SkillComp')
        if m is None:
            return None
        for obj in vars(m).values():
            if isinstance(obj, type) and obj.__name__ == 'SkillComp':
                return obj
        return None

    def _my_camp():
        try:
            gg = _mod('Globals')
            scene = getattr(gg, 'currGameScene', None)
            render = getattr(scene, 'battleRender', None)
            controller = getattr(render, 'localController', None)
            camp = getattr(controller, 'ctrlCamp', None)
            return camp if type(camp) is int and not isinstance(camp, bool) else None
        except Exception:
            return None

    def _protoid(entity):
        hc = getattr(entity, 'HeroComp', None)
        hd = getattr(hc, 'heroData', None)
        for holder in (hd, hc, entity):
            for attr in ('heroId', 'protoid', 'protoId'):
                v = getattr(holder, attr, None)
                if type(v) is int:
                    return v
        return None

    def _count(reason):
        _REASONS[reason] = _REASONS.get(reason, 0) + 1

    def _record(event):
        if len(_EVENTS) < _MAX_EVENTS:
            _EVENTS.append(event)

    def _identity(entity):
        """Return (ok, reason, is_monster, awake). Same inputs as the real path."""
        helpers = _helpers()
        if helpers is None:
            return False, 'helpers_missing', None, None
        try:
            is_ss = getattr(helpers, 'isSSEntity', None)
            if callable(is_ss) and not is_ss(entity):
                return False, 'not_shikigami', None, None
        except Exception:
            return False, 'isSSEntity_error', None, None
        try:
            is_monster_fn = getattr(helpers, 'isMonsterEntity', None)
            is_monster = bool(is_monster_fn(entity)) if callable(is_monster_fn) else None
        except Exception:
            is_monster = None
        if is_monster is None:
            return False, 'isMonster_unconfirmed', None, None
        if is_monster is True:
            return False, 'is_monster', True, None
        camp = _my_camp()
        if camp is None:
            return False, 'my_camp_unknown', False, None
        if getattr(entity, 'camp', None) != camp:
            return False, 'not_friendly_camp', False, None
        attrc = getattr(entity, 'AttrComp', None)
        awake = getattr(attrc, 'awake', None)
        if type(awake) is not int:
            return False, 'awake_unknown', False, None
        return True, None, False, awake

    def _wrapper(original):
        def createSkillComp_skillmax(self, *args, **kwargs):
            if not _ARMED:
                return original(self, *args, **kwargs)

            # Leave defaults and duplicate-argument errors to the original.
            for index, name in enumerate(('skillID', 'level', 'skillFromEntityUid')):
                if (index < len(args)) == (name in kwargs):
                    return original(self, *args, **kwargs)
            skillID = args[0] if args else kwargs['skillID']
            level = args[1] if len(args) > 1 else kwargs['level']

            entity = getattr(self, 'entity', None)
            if entity is None:
                _count('skip:entity_missing')
                return original(self, *args, **kwargs)

            ok, reason, is_monster, awake = _identity(entity)
            if not ok:
                _count('skip:' + (reason or 'unknown'))
                return original(self, *args, **kwargs)

            pid = _protoid(entity)
            if _TARGETS and pid not in _TARGETS:
                _count('skip:not_target')
                return original(self, *args, **kwargs)

            skill_mod = _skill_mod()
            gsl = getattr(skill_mod, 'getSkillTotalLevel', None)
            gsd = getattr(skill_mod, 'getSkillData', None)
            cap = None
            config_ok = False
            if gsl is not None:
                try:
                    cap = gsl(skillID, awake, is_monster)
                except Exception:
                    cap = None
            if type(cap) is int and gsd is not None:
                try:
                    cfg = gsd(skillID, cap, awake, is_monster)
                    config_ok = cfg is not None
                except Exception:
                    config_ok = False

            if not (type(cap) is int and config_ok):
                _count('skip:cap_or_config_unknown')
                _record({'skillID': skillID, 'protoid': pid, 'applied': False,
                         'reason': 'cap_or_config_unknown', 'level': level,
                         'cap': cap, 'awake': awake, 'is_monster': is_monster})
                return original(self, *args, **kwargs)

            level_before = level
            applied = cap > level
            if applied:
                if len(args) > 1:
                    args = (args[0], cap) + args[2:]
                else:
                    kwargs['level'] = cap

            result = original(self, *args, **kwargs)

            if applied:
                post = {}
                try:
                    sl = getattr(result, 'skillLevel', None)
                    if callable(sl):
                        sl = sl()
                    post['skillLevel'] = sl
                except Exception as e:
                    post['skillLevel'] = 'err:' + type(e).__name__
                try:
                    stb = getattr(result, 'skill_table_data', None)
                    if isinstance(stb, dict):
                        post['skill_table_data_keys'] = sorted(stb.keys())
                    else:
                        post['skill_table_data_type'] = type(stb).__name__
                except Exception as e:
                    post['skill_table_data'] = 'err:' + type(e).__name__
                post['skillLevel_matches_cap'] = (post.get('skillLevel') == cap)
                _record({'skillID': skillID, 'protoid': pid, 'applied': True,
                         'level': level_before, 'cap': cap, 'awake': awake,
                         'is_monster': is_monster, 'config_ok': config_ok,
                         'post': post})
            else:
                _count('skip:already_at_cap')
                _record({'skillID': skillID, 'protoid': pid, 'applied': False,
                         'reason': 'already_at_cap', 'level': level, 'cap': cap,
                         'awake': awake, 'is_monster': is_monster})

            return result
        return createSkillComp_skillmax

    def _init_wrapper(original):
        def initSkill_skillmax(self, *args, **kwargs):
            result = original(self, *args, **kwargs)
            if not _ARMED or len(_INIT_EVENTS) >= _MAX_EVENTS:
                return result

            event = {'skillId': None, 'skillLevel': None, 'is_monster': None,
                     'awake': None, 'skill_table_data_nonempty': False,
                     'config_match': False, 'config_unknown': True}
            try:
                event['skillId'] = self.skillId
                event['skillLevel'] = self.skillLevel
                table = self.skill_table_data
                event['skill_table_data_nonempty'] = isinstance(table, dict) and bool(table)
                entity = self.entity
                event['awake'] = entity.AttrComp.awake
                event['is_monster'] = _helpers().isMonsterEntity(entity)
                expected = _skill_mod().getSkillData(
                    event['skillId'], event['skillLevel'], event['awake'], event['is_monster'])
                if expected is not None:
                    event['config_match'] = bool(table == expected)
                    event['config_unknown'] = False
            except Exception:
                # A failed readback must not change the outcome of initSkill.
                pass
            _INIT_EVENTS.append(event)
            return result
        return initSkill_skillmax

    def enable(targets=None):
        """Install both wrappers once per process. targets: optional heroId set."""
        global _ARMED, _WRAP, _TARGETS
        try:
            targets = set(targets or ())
            target_list = sorted(targets)
            mgr_cls = _mgr_class()
            if mgr_cls is None:
                return {'ok': False, 'reason': 'SkillMgrComp_class_missing',
                        'armed': bool(_ARMED)}
            original = getattr(mgr_cls, 'createSkillComp', None)
            if not callable(original):
                return {'ok': False, 'reason': 'createSkillComp_missing'}
            skill_cls = _skill_class()
            if skill_cls is None:
                return {'ok': False, 'reason': 'SkillComp_class_missing',
                        'armed': bool(_ARMED)}
            init = getattr(skill_cls, 'initSkill', None)
            if not callable(init):
                return {'ok': False, 'reason': 'initSkill_missing'}
            if _WRAP is None:
                _WRAP = ((mgr_cls, 'createSkillComp', original, _wrapper(original)),
                         (skill_cls, 'initSkill', init, _init_wrapper(init)))
                try:
                    for cls, name, _, new in _WRAP:
                        setattr(cls, name, new)
                except Exception:
                    disable()
                    raise
            _ARMED = True
            _TARGETS = targets
            _LAST = {'ok': True, 'operation': 'enabled', 'targets': target_list}
            return _LAST
        except Exception as error:
            _LAST = {'ok': False, 'reason': 'enable_failed:' + type(error).__name__}
            return _LAST

    def disable():
        """Stop subsequent overrides. Already-created components are NOT reverted;
        the current battle must exit and rebuild to restore."""
        global _ARMED, _WRAP
        _ARMED = False
        restored = 0
        if _WRAP is not None:
            for cls, name, original, new in reversed(_WRAP):
                if getattr(cls, name, None) is new:
                    setattr(cls, name, original)
                    restored += 1
            _WRAP = None
        _LAST = {'ok': True, 'operation': 'disabled', 'restored': restored,
                 'note': '已创建组件不会立即还原，本局退出重建后恢复',
                 'events': list(_EVENTS), 'init_events': list(_INIT_EVENTS),
                 'reasons': dict(_REASONS)}
        return _LAST

    def status():
        return {'ok': True, 'version': VERSION, 'armed': bool(_ARMED),
                'wrapper_installed': _WRAP is not None,
                'targets': sorted(_TARGETS),
                'events': list(_EVENTS), 'init_events': list(_INIT_EVENTS),
                'reasons': dict(_REASONS), 'last': _LAST}

    _SKILLMAX_LOADED = True
