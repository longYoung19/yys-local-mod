"""Offline harness: drives roster_inject against mock engine/helpers fixtures."""

import sys
import types

src = r'''
def create_local_engine(engine_cls, roster):
    return engine_cls(roster)
'''

helpers = types.ModuleType('com.utils.helpers')
exec(compile(src, 'helpers.py', 'exec'), helpers.__dict__)
helpers.isSSEntity = lambda entity: True
sys.modules['com.utils.helpers'] = helpers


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
        self.battlePlayers = [u for u in roster]
        self.entities = {u.uid: u for u in roster}
        self.battleMode = 1000
        self.controllers = [object()]
        self.specControllers = []


class Const(object):
    class BattleLocation(object):
        LOCAL = 1


engine = Engine([Unit(101)])


def _current_context(module=None, diagnostics=True):
    return ({'engine': engine, 'helpers': helpers, 'const': Const()},
            {'binding_ok': True, 'reason': 'ok'})


crit = types.ModuleType('__solo_stability_23__')
crit._current_context = _current_context
crit._real_entity = lambda component, context: component
sys.modules['__solo_stability_23__'] = crit

import roster_inject as ri

print('1 discover    :', {k: ri.discover()[k] for k in ('ok', 'mode', 'roster_containers')})
print('2 no cdata    :', ri.discover()['proto_tables'])

print('3 enable owned:', ri.disable() is not None and ri.enable([101]))
print('4 apply owned :', ri.apply_now()['result']['injected'], ri.status()['totals'])
print('5 disable     :', ri.disable())

print('6 enable mixed:', ri.enable([101, 202, 303])['ok'])
engine2 = helpers.create_local_engine(Engine, [Unit(101)])
print('7 next battle :', [u.protoid for u in engine2.battlePlayers])
print('8 heroData    :', [u.HeroComp.heroData.heroId for u in engine2.battlePlayers])
print('9 apply_now   :', ri.apply_now()['result']['injected'])
print('10 now roster :', [u.protoid for u in engine.battlePlayers])
print('11 status     :', {k: ri.status()[k] for k in ('armed', 'wrapper_installed', 'totals')})
print('12 disable    :', ri.disable())
print('13 battle kept:', [u.protoid for u in engine.battlePlayers])
print('14 wrapper    :', helpers.create_local_engine.__name__)

print('15 bad zero   :', ri.enable([0])['reason'])
print('16 bad str    :', ri.enable(['202'])['reason'])
print('17 empty      :', ri.enable([])['reason'])
print('18 unarmed    :', ri.apply_now()['reason'])
print('19 too many   :', ri.enable([1, 2, 3, 4, 5, 6, 7])['reason'])
print('20 dbl enable :', ri.enable([202])['ok'], ri.enable([303])['reason'])
print('21 after dbl  :', ri.status()['armed'], ri.disable()['ok'])
