"""Assertion harness for roster_inject. Any failed check raises."""

import sys
import types

src = '''
def create_local_engine(engine_cls, roster):
    return engine_cls(roster)
'''
helpers = types.ModuleType('com.utils.helpers')
exec(compile(src, 'helpers.py', 'exec'), helpers.__dict__)
helpers.isSSEntity = lambda entity: True


class HeroData(object):
    def __init__(self, hero_id):
        self.heroId = hero_id
        self.level = 40


class HeroComp(object):
    def __init__(self, hero_id):
        self.heroData = HeroData(hero_id)


class AttrComp(object):
    def __init__(self):
        self.hp = 100


class Unit(object):
    def __init__(self, protoid):
        self.protoid = protoid
        self.uid = protoid * 10
        self.HeroComp = HeroComp(protoid)
        self.AttrComp = AttrComp()


class Engine(object):
    def __init__(self, roster):
        self.battlePlayers = list(roster)
        self.entities = {u.uid: u for u in roster}
        self.battleMode = 1000


class Const(object):
    class BattleLocation(object):
        LOCAL = 1


ORIGINAL = Unit(101)
engine = Engine([ORIGINAL])


def _current_context(module=None, diagnostics=True):
    return ({'engine': engine, 'helpers': helpers, 'const': Const()},
            {'binding_ok': True, 'reason': 'ok'})


crit = types.ModuleType('__solo_stability_23__')
crit._current_context = _current_context
crit._real_entity = lambda component, context: component
sys.modules['__solo_stability_23__'] = crit

import roster_inject as ri

checks = []


def check(label, condition, detail=''):
    checks.append((label, bool(condition), detail))
    if not condition:
        raise AssertionError(label + ' :: ' + str(detail))


# 1 discovery
d = ri.discover()
check('discover ok', d['ok'], d.get('reason'))
check('container attr', d['roster_containers'][0]['attr'] == 'battlePlayers')
check('clone mode', d['mode'] == 'clone')

# 2 input guards
for bad, reason in (([0], 'protoid_must_be_positive_int'), (['202'], 'protoid_must_be_positive_int'),
                    ([], 'targets_must_be_non_empty_sequence'),
                    ([1, 2, 3, 4, 5, 6, 7], 'too_many_targets')):
    r = ri.enable(bad)
    check('guard ' + str(bad), r['ok'] is False and r['reason'] == reason, r)

check('apply before enable', ri.apply_now()['ok'] is False)

# 3 inject on next battle
check('enable', ri.enable([101, 202, 303])['ok'])
engine2 = helpers.create_local_engine(Engine, [Unit(101)])
protoids = [u.protoid for u in engine2.battlePlayers]
check('roster grown', protoids == [101, 202, 303], protoids)
heroes = [u.HeroComp.heroData.heroId for u in engine2.battlePlayers]
check('heroData follows protoid', heroes == [101, 202, 303], heroes)
uids = [u.uid for u in engine2.battlePlayers]
check('uid unique', len(set(uids)) == len(uids), uids)
levels = [u.HeroComp.heroData.level for u in engine2.battlePlayers]
check('clone keeps level', levels == [40, 40, 40], levels)

# 4 template untouched
check('template protoid intact', ORIGINAL.protoid == 101, ORIGINAL.protoid)
check('template heroId intact', ORIGINAL.HeroComp.heroData.heroId == 101,
      ORIGINAL.HeroComp.heroData.heroId)
check('template uid intact', ORIGINAL.uid == 1010, ORIGINAL.uid)
check('entities dict untouched', set(engine.entities) == {1010}, set(engine.entities))

# 5 apply to the running battle
applied = ri.apply_now()
check('apply_now ok', applied['ok'], applied.get('reason'))
check('current engine grown', [u.protoid for u in engine.battlePlayers] == [101, 202, 303],
      [u.protoid for u in engine.battlePlayers])

# 6 double enable refused
r = ri.enable([404])
check('double enable refused', r['ok'] is False and r['reason'] == 'already_armed_call_disable_first', r)

# 7 status reflects installation
st = ri.status()
check('status armed', st['armed'] is True)
check('wrapper installed', st['wrapper_installed'] is True)

# 8 disable restores wrapper and trims
off = ri.disable()
check('disable ok', off['ok'], off)
check('wrapper restored', helpers.create_local_engine.__name__ == 'create_local_engine')
check('current trimmed', [u.protoid for u in engine.battlePlayers] == [101],
      [u.protoid for u in engine.battlePlayers])
engine3 = helpers.create_local_engine(Engine, [Unit(101)])
check('no injection after disable', [u.protoid for u in engine3.battlePlayers] == [101])

# 9 missing crit runtime
del sys.modules['__solo_stability_23__']
for name in [n for n in sys.modules if n == 'roster_inject']:
    del sys.modules[name]
import importlib
ri2 = importlib.import_module('roster_inject')
check('no crit runtime', ri2.discover()['ok'] is False, ri2.discover())

passed = sum(1 for _l, ok, _d in checks if ok)
print('passed {}/{}'.format(passed, len(checks)))
for label, ok, detail in checks:
    print('{:>4}  {}'.format('OK' if ok else 'FAIL', label))
