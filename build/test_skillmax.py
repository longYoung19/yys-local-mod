"""Offline harness for skillmax_runtime against a mock skill chain."""

import sys
import types
from unittest.mock import Mock, patch

# --- mock com.data.cdata.skill ---
skill_mod = types.ModuleType('com.data.cdata.skill')


def getSkillTotalLevel(skillId, isAwake, isMonster):
    caps = {5561: 5, 5562: 5, 5563: 3, 4101: 1}
    return caps.get(skillId, 5)


def getSkillData(skillId, skillLevel, isAwake, isMonster):
    if skillLevel <= 0:
        return None
    return {'skillId': skillId, 'level': skillLevel, 'multiplier': 1.0 + 0.1 * (skillLevel - 1)}


skill_mod.getSkillTotalLevel = getSkillTotalLevel
skill_mod.getSkillData = getSkillData
sys.modules['com.data.cdata.skill'] = skill_mod

# --- mock com.utils.helpers ---
helpers = types.ModuleType('com.utils.helpers')


def isSSEntity(entity):
    return not getattr(entity, 'seimei', False)


def isMonsterEntity(entity):
    return getattr(entity, 'monster', False)


helpers.isSSEntity = isSSEntity
helpers.isMonsterEntity = isMonsterEntity
sys.modules['com.utils.helpers'] = helpers

# --- mock Globals (for my_camp) ---
gg = types.ModuleType('Globals')


class Scene(object):
    battleRender = type('R', (), {'localController': type('C', (), {'ctrlCamp': 1})()})()


gg.currGameScene = Scene()
sys.modules['Globals'] = gg

# --- mock SkillMgrComp class + module ---
class AttrComp(object):
    def __init__(self, awake=0):
        self.awake = awake


class HeroComp(object):
    def __init__(self, heroId):
        self.heroData = type('D', (), {'heroId': heroId})()


class Entity(object):
    def __init__(self, heroId, camp=1, seimei=False, monster=False, awake=0):
        self.heroId = heroId
        self.camp = camp
        self.seimei = seimei
        self.monster = monster
        self.HeroComp = HeroComp(heroId)
        self.AttrComp = AttrComp(awake)


class SkillComp(object):
    def __init__(self, skillId, level, entity):
        self.entity = entity
        self._skillId = skillId
        self._skillLevel = level
        self.skill_table_data = {}

    def initSkill(self, awake=None):
        # Keep the component's source independent of the mock readback below.
        self.skill_table_data = dict(getSkillData(
            self.skillId, self.skillLevel, self.entity.AttrComp.awake,
            helpers.isMonsterEntity(self.entity)) or {})
        return awake

    @property
    def skillLevel(self):
        return self._skillLevel

    @property
    def skillId(self):
        return self._skillId


class SkillMgrComp(object):
    def __init__(self, entity):
        self.entity = entity

    def createSkillComp(self, skillID, level, skillFromEntityUid):
        return SkillComp(skillID, level, self.entity)


mgr_mod = types.ModuleType('battleengine.SkillMgrComp')
mgr_mod.SkillMgrComp = SkillMgrComp
sys.modules['battleengine.SkillMgrComp'] = mgr_mod
comp_mod = types.ModuleType('battleengine.SkillComp')
comp_mod.SkillComp = SkillComp
sys.modules['battleengine.SkillComp'] = comp_mod

import skillmax_runtime as sm

checks = []


def check(label, cond, detail=''):
    checks.append((label, bool(cond), detail))
    if not cond:
        raise AssertionError(label + ' :: ' + str(detail))


# Both methods must be available before installing either wrapper.
original_create = SkillMgrComp.createSkillComp
original_init = SkillComp.initSkill
with patch.object(SkillComp, 'initSkill', None):
    check('missing init leaves create untouched',
          not sm.enable()['ok'] and SkillMgrComp.createSkillComp is original_create)

r = sm.enable(targets=[556])
check('enable ok', r['ok'], r)
check('wrapper installed', sm.status()['wrapper_installed'])
wrapped_create = SkillMgrComp.createSkillComp
wrapped_init = SkillComp.initSkill
check('both methods wrapped', wrapped_create is not original_create and wrapped_init is not original_init)

# friendly owned shikigami heroId 556, skill 5561 level 1 -> cap 5
shiki = SkillMgrComp(Entity(556, awake=1))
out = shiki.createSkillComp(5561, 1, 'uid0')
check('empty until init', out.skill_table_data == {} and not sm.status()['init_events'])
with patch.object(skill_mod, 'getSkillData', wraps=getSkillData) as readback:
    check('init return preserved', out.initSkill(awake=0) == 0)
    readback.assert_called_once_with(5561, 5, 1, False)
check('5561 maxed', out.skillLevel == 5 and out.skill_table_data['multiplier'] == 1.4, (out.skillLevel, out.skill_table_data.get('multiplier')))
events = sm.status()['init_events']
check('post-init table matches config', events == [
    {'skillId': 5561, 'skillLevel': 5, 'awake': 1, 'is_monster': False,
     'skill_table_data_nonempty': True, 'config_match': True, 'config_unknown': False}
], events)

# The client also initializes fresh components without passing awake.
fresh = SkillComp(5561, 5, shiki.entity)
with patch.object(skill_mod, 'getSkillData', wraps=getSkillData) as readback:
    check('initSkill() preserves original default', fresh.initSkill() is None)
    readback.assert_called_once_with(5561, 5, 1, False)
check('initSkill() adds one matching event', sm.status()['init_events'] == events + [events[0]])

# Leave omitted arguments to the original, including any client defaults.
for label, args, kwargs in [
        ('no args', (), {}),
        ('no uid', (5561, 1), {}),
        ('no level', (5561,), {'skillFromEntityUid': 'uid0'}),
        ('no skillID', (), {'level': 1, 'skillFromEntityUid': 'uid0'})]:
    original = Mock()
    result = sm._wrapper(original)(shiki, *args, **kwargs)
    original.assert_called_once_with(shiki, *args, **kwargs)
    check('create forwards ' + label, result is original.return_value)

original = Mock(return_value=SkillComp(5561, 5, shiki.entity))
sm._wrapper(original)(shiki, 5561, 1, 'uid0', 'extra', flag=True)
original.assert_called_once_with(shiki, 5561, 5, 'uid0', 'extra', flag=True)

check('keyword create maxed',
      shiki.createSkillComp(skillID=5561, level=1, skillFromEntityUid='uid0').skillLevel == 5)
check('mixed create maxed',
      shiki.createSkillComp(5563, level=1, skillFromEntityUid='uid0').skillLevel == 3)

for label, expected, unknown in [('mismatch', {'level': 1}, False),
                                 ('missing', None, True),
                                 ('exception', RuntimeError('lookup failed'), True)]:
    with patch.object(skill_mod, 'getSkillData', side_effect=[expected]):
        result = out.initSkill(0)
    event = sm.status()['init_events'][-1]
    check('config ' + label, result == 0 and event['config_match'] is False
          and event['config_unknown'] is unknown and event['skill_table_data_nonempty'] is True
          and out.skill_table_data == getSkillData(5561, 5, 1, False), event)

empty = SkillComp(5561, 0, shiki.entity)
empty.initSkill(0)
event = sm.status()['init_events'][-1]
check('empty table and unknown config', event['skill_table_data_nonempty'] is False
      and event['config_match'] is False and event['config_unknown'] is True, event)

out = shiki.createSkillComp(5563, 1, 'uid0')
check('5563 cap 3', out.skillLevel == 3, out.skillLevel)

# skill already at cap -> unchanged
out = shiki.createSkillComp(5562, 5, 'uid0')
check('5562 already maxed unchanged', out.skillLevel == 5, out.skillLevel)

# 4101 hero cap 1 -> unchanged (already at cap)
shiki410 = SkillMgrComp(Entity(410))
out = shiki410.createSkillComp(4101, 1, 'uid0')
check('4101 stays 1', out.skillLevel == 1, out.skillLevel)

# enemy camp -> skip
enemy = SkillMgrComp(Entity(556, camp=2))
out = enemy.createSkillComp(5561, 1, 'uid0')
check('enemy not changed', out.skillLevel == 1, out.skillLevel)

# seimei -> skip
seimei = SkillMgrComp(Entity(556, seimei=True))
out = seimei.createSkillComp(5561, 1, 'uid0')
check('seimei not changed', out.skillLevel == 1, out.skillLevel)

# monster -> skip
monster = SkillMgrComp(Entity(556, monster=True))
out = monster.createSkillComp(5561, 1, 'uid0')
check('monster not changed', out.skillLevel == 1, out.skillLevel)
with patch.object(skill_mod, 'getSkillData', wraps=getSkillData) as readback:
    out.initSkill(1)
    readback.assert_called_once_with(5561, 1, 0, True)
check('monster readback', sm.status()['init_events'][-1]['is_monster'] is True)

# target filter: 556 only, so 556 is allowed, 410 not
# (already tested via target 556; check a non-target id)
r2 = sm.enable(targets=[999])
check('repeat enable does not stack wrappers', r2['ok'] and SkillComp.initSkill is wrapped_init
      and SkillMgrComp.createSkillComp is wrapped_create)
out = shiki.createSkillComp(5561, 1, 'uid0')
check('non-target not changed', out.skillLevel == 1, out.skillLevel)

# disable stops override
before = sm.status()['init_events']
disabled = sm.disable()
check('both originals restored', disabled['restored'] == 2 and SkillComp.initSkill is original_init
      and SkillMgrComp.createSkillComp is original_create)
out = shiki.createSkillComp(5561, 1, 'uid0')
out.initSkill(0)
check('disabled no readback', sm.status()['init_events'] == before)
check('disabled no override', out.skillLevel == 1, out.skillLevel)
check('wrapper removed', sm.status()['wrapper_installed'] is False)

# events recorded
st = sm.status()
applied = [e for e in st['events'] if e.get('applied')]
check('applied recorded', len(applied) >= 2, applied)
post_ok = all(e.get('post', {}).get('skillLevel_matches_cap') is True for e in applied)
check('post skillLevel matches cap', post_ok, [e.get('post') for e in applied])
post_data = all(e.get('post', {}).get('skill_table_data_keys') == [] for e in applied)
check('create saw only empty tables', post_data, [e.get('post') for e in applied])
reasons = st['reasons']
check('skip reasons recorded', 'skip:not_friendly_camp' in reasons, reasons)

print('passed {}/{}'.format(sum(1 for _l, ok, _d in checks if ok), len(checks)))
for label, ok, detail in checks:
    print('{:>4}  {}'.format('OK' if ok else 'FAIL', label))
