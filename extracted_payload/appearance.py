"""Volatile local rendering trial for a single signed iPhone test build.
No account, HeroData, inventory, combat state, or network changes.
"""
import sys as _sys
import time as _time
from collections import Counter as _Counter
_G = _sys.modules['Globals']
_Player = _sys.modules['entities.PlayerEntity'].PlayerEntity
_Anim = _sys.modules['entities.components.AnimComp'].AnimComp
_H = _sys.modules['com.utils.helpers']
_UI = _sys.modules['ui.shop.SkillEffectShopPanel']
_B = _sys.modules['scenemembers.BattleSceneBase'].BattleSceneBase
_ROUTES = {27:('RuneFbScene','RuneFbEngine'),29:('AwakeFbScene','AwakeFbEngine'),1000:('TeamFbScene','TeamFbEngine'),
    1031: ('HunlingNormalBattleScene', 'HunlingNormalBattleEngine'),
    1032: ('HunlingBossBattleScene', 'HunlingBossBattleEngine'),
}
_SOURCE = 'model/shenlongbeidou/shenlongbeidou.gim'
_TARGET = 'model/s4_shenlongbeidou/s4_shenlongbeidou.gim'
_OLD_FX = 'fx/n_shouhu_00_01/onatk_lightning.sfx'
_NEW_FX = 'fx/zhujue01_bat/new/skill1_hit.sfx'
_EDITS = []
_COUNTS = _Counter()
_ROWS = []
_TRANSIENT = None
_ON = False
def _evidence(tag, value=None):
    _COUNTS[tag]+=1
    if _COUNTS[tag]<=8 and len(_ROWS)<80:
        _ROWS.append([tag,round(_time.time(),3),value])
_FOX_ROUTES={27: ('RuneFbScene', 'RuneFbEngine'), 1000: ('TeamFbScene', 'TeamFbEngine'), 29: ('AwakeFbScene', 'AwakeFbEngine'), 528: ('GoldBattleScene', 'NewExpEngine'), 266: ('ChallengeFbScene', 'ChallengeFbEngine'), 4000: ('JiejieTuPoSingleScene', 'JiejieTuPoSingleEngine'), 1031: ('HunlingNormalBattleScene', 'HunlingNormalBattleEngine'), 1032: ('HunlingBossBattleScene', 'HunlingBossBattleEngine')}
# Local model selection only. Never update the underlying hero or equipped skin.
_FOX='model/s18_zhujue01/s18_zhujue01.gim'
_HERO_PATHS=frozenset()
_NPC=_sys.modules['entities.NPCEntity'].NPCEntity

def _check_fox():
    global _HERO_PATHS
    skins=_sys.modules['com.data.cdata.skin'].data[10]
    chars=_sys.modules['com.data.cdata.character'].data
    if not (skins['name'][17]=='天狐承愿·秘藏' and skins['item'][17]==410124 and
            skins['skin'][17]=='zhujue01_18' and chars['zhujue01_18']['modelId']=='s18_zhujue01'):
        raise ValueError('unexpected_seimei_asset')
    ids={'zhujue01_bat','zhujue01_new','zhujue01_tingyuan','zhujue01'}
    for key in skins['skin']:
        try:
            model=chars[key]['modelId']
            if isinstance(model,str) and 'zhujue01' in model:ids.add(model)
        except (KeyError,IndexError,TypeError):pass
    _HERO_PATHS=frozenset('model/'+k+'/'+k+'.gim' for k in ids)

def _path(p):
    return p.replace(chr(92),'/') if isinstance(p,str) else ''

def _own_yard(a,allow_creating=False):
    s=getattr(_G,'currGameScene',None)
    if (type(s).__name__!='YardScene' or getattr(s,'battleRender',None) is not None or
        getattr(a,'protoid',None)!=10 or not getattr(a,'is_main_npc',False) or
        getattr(a,'isForGuest',False) or getattr(s,'isForGuest',False)):
        return False
    return getattr(s,'mainEntity',None) is a or (allow_creating and getattr(s,'mainEntity',None) is None)

def _yard_model(original):
    def show(self,value,*args,**kw):
        use=value
        try:
            if _ON and _path(value) in _HERO_PATHS and _path(value)!=_FOX and _own_yard(self,True):
                use=_FOX
                _evidence('fox_yard_selected')
        except Exception as ex:_evidence('fox_yard_error',type(ex).__name__)
        return original(self,use,*args,**kw)
    return show

def _yard_refresh():
    if not _ON:return
    try:
        a=getattr(_G.currGameScene,'mainEntity',None)
        if not _own_yard(a):return
        old=_path(getattr(a,'modelName',None))
        if old in _HERO_PATHS and old!=_FOX:
            a.modelName=_FOX
            _evidence('fox_yard_selected')
        m=getattr(a,'model',None)
        if (_path(getattr(m,'filename',None))==_FOX and getattr(m,'visible',False)
                and not _COUNTS['fox_yard_visible']):
            _evidence('fox_yard_visible')
    except Exception as ex:_evidence('fox_yard_error',type(ex).__name__)

def _is_my_seimei(actor):
    if getattr(actor,'protoid',None)!=10:return False
    z=_scope(_FOX_ROUTES)
    if z is None:return False
    s,c,b=z
    return getattr(actor,'camp',None)==c.ctrlCamp and getattr(actor,'ownerCtrlUid',None)==c.ctrlUid

def _scope(routes=_ROUTES):
    s=_G.currGameScene
    r=getattr(s,'battleRender',None)
    if type(r).__name__!='LocalBattleRender':return
    c=r.localController
    if type(c).__name__!='LocalBattleController' or c.localRender is not r:return
    b=c.battleEngine
    if routes.get(b.battleMode)!=(type(s).__name__,type(b).__name__):return
    const=b.getLocalController.__func__.__globals__['const']
    if b.engineLocation!=const.BattleLocation.LOCAL or b.is_replay_battle():return
    if len(b.controllers)!=1 or len(b.battlePlayers)!=1 or b.specControllers:return
    if b.getLocalController() is not c or c not in b.controllers:return
    if c.ctrlUid is None or c.ctrlCamp is None or s.myControllerUid!=c.ctrlUid or s.myCampId!=c.ctrlCamp:return
    return s,c,b
def _mine(a):
    z=_scope()
    if not z:return 'scope'
    s,c,b=z
    if a.camp!=c.ctrlCamp or a.ownerCtrlUid!=c.ctrlUid:return 'other'
    if a.protoid!=900:return 'other'
    if not any(getattr(x,'protoid',None)==10 and x.camp==c.ctrlCamp and x.ownerCtrlUid==c.ctrlUid for x in s.entities.values()):return 'no_seimei'
    return None
def _key(z):
    s,c,b=z
    return (id(s),id(c),id(b),b.battleMode)
# IDs are checked against the bundled visual table. Rendering only.
_FAN_IDS=(923004,923008,923016,923030)
_FANS={}
_FAN_LAST=None
_FALL_SEEN={}
_RENDER=_sys.modules['entities.BattleRender'].GameSceneBattleRender
_SLAVE=_sys.modules['entities.SlaveEntity'].SlaveEntity

def _check_fans():
    global _FANS
    animations={}
    for key in _FAN_IDS:
        spec=_UI.DATA_YAO_SHOP.data[key]
        skill=spec['skill_id']
        if spec['hero_id']!=10 or skill not in (1011,1008,1005,1009):
            raise ValueError('seimei_effect_identity')
        original=_UI.DATA_SKILL.data[(skill,2,-1)]
        base=original['skillAction']
        new=spec['action_replace'][base]
        if not isinstance(new,str) or not new.startswith('skill'):raise ValueError('invalid_anim')
        paths={}
        for field in ('toushe_sfx','toushebaozha_sfx'):
            old=original.get(field)
            target=spec.get(field)
            if old and target:paths[old]=target
        for old,target in spec.get('sfx_replace',{}).items():
            if old and target:paths[old]=target
        animations[base]=(skill,new,paths,spec.get('toushebaozha_sfx'))
    if len(animations)!=4 or _UI.DATA_YAO_SHOP.data[923004]['slave_modelId']!='half_ball_2':
        raise ValueError('incomplete_fan_table')
    fallen=_UI.DATA_YAO_SHOP.data[923036]
    if fallen['hero_id']!=10 or fallen['toushebaozha_sfx']!='fx/zhujue01_bat/new/jisha.sfx':
        raise ValueError('invalid_fall_visual')
    _FANS=animations

def _owner(z):
    if z is None:return None
    s,c,b=z
    for a in s.entities.values():
        if getattr(a,'protoid',None)==10 and getattr(a,'camp',None)==c.ctrlCamp and getattr(a,'ownerCtrlUid',None)==c.ctrlUid:
            return a
    return None

def _fan_action(a,raw):
    global _FAN_LAST
    if raw not in _FANS or not _is_my_seimei(a):return raw
    z=_scope(_FOX_ROUTES)
    if not z:return raw
    skill,new,paths,hit=_FANS[raw]
    _FAN_LAST=(_key(z),_time.monotonic(),skill,paths,hit)
    _evidence('fan_action_'+str(skill),new)
    return new

def _fan_fx(path):
    if not _FAN_LAST:return path
    key,at,skill,paths,hit=_FAN_LAST
    if path not in paths:return path
    z=_scope(_FOX_ROUTES)
    if not z or _key(z)!=key or _owner(z) is None:return path
    if not (0<=_time.monotonic()-at<=5.0) and skill!=1009:return path
    _evidence('fan_effect_'+str(skill))
    return paths[path]

def _barrier(original):
    def show(self,value,*args,**kw):
        use=value
        if _ON and _path(value).endswith('/half_ball.gim'):
            try:
                z=_scope(_FOX_ROUTES)
                a=_owner(z)
                owner=getattr(self,'ownerUid',None)
                if owner is None:owner=getattr(self,'dataDict',{}).get('ownerUid')
                if a is not None and owner is not None and owner==a.uid and getattr(self,'protoid',None) in range(10110,10117):
                    use='model/half_ball_2/half_ball_2.gim'
                    _evidence('fan_shield',1011)
            except Exception as ex:_evidence('fan_shield_error',type(ex).__name__)
        return original(self,use,*args,**kw)
    return show

def _fall(actor,z):
    if actor is None or not z or getattr(actor,'camp',None) not in (1,2) or actor.camp==z[1].ctrlCamp:return
    if _owner(z) is None:return
    key=(_key(z),id(actor))
    now=_time.monotonic()
    if now-_FALL_SEEN.get(key,-10)<3:return
    if len(_FALL_SEEN)>=64:_FALL_SEEN.clear()
    _FALL_SEEN[key]=now
    m=getattr(actor,'model',None)
    path=_UI.DATA_YAO_SHOP.data[923036]['toushebaozha_sfx']
    if m is not None and getattr(m,'valid',False) and getattr(m,'world_position',None) is not None:
        # Copy position before the enemy render node is removed. Keep the
        # visual owned by the scene rather than by the disappearing actor.
        p=m.world_position
        try:
            from math3d import vector
            p=vector(p.x,p.y,p.z)
        except Exception:pass
        z[0].playSceneSfxOnce(path,p,scale=1.35)
        _evidence('fallen_scene_anchored')
    else:
        entity=getattr(z[2],'entities',{}).get(getattr(actor,'uid',None))
        pos=getattr(entity,'pos',None)
        if pos is not None and hasattr(pos,'x') and hasattr(pos,'z'):
            z[0].playSceneSfxOnce(path,pos,scale=1.35)
            _evidence('fallen_scene_fallback')
        else:
            actor.attachSfxOnce(path)
            _evidence('fallen_actor_fallback')
    _evidence('fallen_effect',z[2].battleMode)

def _hp_visual(original):
    def show(self,entityUid,attrName,value,*args,**kw):
        if _ON and attrName=='hp' and type(value) in (int,float) and value<=0:
            try:
                z=_scope(_FOX_ROUTES)
                if z and z[0].battleRender is self:
                    a=z[0].getEntity(entityUid)
                    prev=getattr(getattr(a,'clientAttr',None),'hp',None)
                    if type(prev) in (int,float) and prev>0:_fall(a,z)
            except Exception as ex:_evidence('fallen_error',type(ex).__name__)
        return original(self,entityUid,attrName,value,*args,**kw)
    return show

def _on_visual_anim(a,anim):
    if not isinstance(anim,str):return anim
    if anim in ('die','dead','death','die1','die_1'):
        _fall(a,_scope(_FOX_ROUTES))
        return anim
    if getattr(a,'protoid',None)!=10:return anim
    if not _is_my_seimei(a):return anim
    if not _COUNTS['fox_battle_loaded'] and _path(getattr(getattr(a,'model',None),'filename',None))==_FOX:
        _evidence('fox_battle_loaded',anim)
    return _fan_action(a,anim)

def _after_fan(actor,anim):
    if not _FAN_LAST or anim!='skill11' or _FAN_LAST[2]!=1008 or not _is_my_seimei(actor):return
    z=_scope(_FOX_ROUTES)
    if not z or _key(z)!=_FAN_LAST[0] or not _FAN_LAST[4]:return
    for a in list(z[0].entities.values())[:48]:
        if getattr(a,'camp',None)==z[1].ctrlCamp and getattr(a,'ownerCtrlUid',None)==z[1].ctrlUid and getattr(a,'protoid',None)!=900 and getattr(a,'model',None) is not None and getattr(getattr(a,'clientAttr',None),'hp',0)>0:
            a.attachSfxOnce(_FAN_LAST[4])
            _evidence('fan_effect_1008')

# Local render resource routing only. No account, team sharing or saved dress state.
_GOLD=1510009
_VIEW=_sys.modules['ui.common_ui_logic.battle_ui_logic']
_CHOICE=None
def _gold_resource(original):
    def select(theme_id,res):
        if _ON:
            try:
                z=_scope(_FOX_ROUTES)
                if z is not None and not getattr(z[0],'isForGuest',False):
                    picked=original(_GOLD,res)
                    if getattr(picked,'THEME_ID',None)==_GOLD:
                        if _COUNTS['gold_layout']<5:_evidence('gold_layout',res)
                        return picked
            except Exception as exc:
                if not _COUNTS['gold_layout_error']:_evidence('gold_layout_error',type(exc).__name__)
        return original(theme_id,res)
    return select

def _gold_view(original):
    def resource(*args,**kw):
        global _CHOICE
        value=original(*args,**kw)
        if not _ON:return value
        try:
            scene=getattr(_G,'currGameScene',None)
            if type(scene).__name__ not in _FOX_SCENES:return value
            z=_scope(_FOX_ROUTES)
            if not z:return value
            if getattr(value,'THEME_ID',None)==_GOLD:
                if _COUNTS['gold_confirmed']<4:_evidence('gold_confirmed',z[2].battleMode)
                return value
            key=(_key(z),_VIEW.get_resolution_key())
            if not _CHOICE or _CHOICE[0]!=key:
                cls=_VIEW.select_theme_cls(_GOLD,key[1])
                if getattr(cls,'THEME_ID',None)!=_GOLD:return value
                picked=cls if isinstance(value,type) else cls()
                _CHOICE=(key,picked)
                _evidence('gold_from_cached_view',z[2].battleMode)
            if _COUNTS['gold_confirmed']<4:_evidence('gold_confirmed',z[2].battleMode)
            return _CHOICE[1]
        except Exception as exc:
            if not _COUNTS['gold_resource_error']:_evidence('gold_resource_error',type(exc).__name__)
            return value
    return resource

_FOX_SCENES=frozenset(v[0] for v in _FOX_ROUTES.values())
def _visible_fall(original):
    def loaded(self,sfx,userData,currentTask):
        marked=False
        if _ON and self is getattr(_G,'currGameScene',None):
            try:
                path=_path(getattr(sfx,'filename',None))
                if not path and isinstance(userData,(tuple,list)):
                    path=next((_path(v) for v in userData if isinstance(v,str) and 'jisha.sfx' in v),'')
                marked=path.endswith('/jisha.sfx')
            except Exception:pass
        result=original(self,sfx,userData,currentTask)
        if marked:
            try:
                if getattr(sfx,'valid',False):
                    _evidence('fallen_loaded')
                    if getattr(sfx,'visible',False):_evidence('fallen_visible')
                else:_evidence('fallen_invalid')
            except Exception:_evidence('fallen_load_unknown')
        return result
    return loaded

# Optional Seimei visuals. Read the two configuration rows without modifying
# player data, equipped cosmetics, animations of other participants or skills.
_EXTRA_ACTIONS={}
_EXTRA_DIRECT={}
_EXTRA_CURRENT=None
_EXTRA_RULES={}
_EXTRA_READY={}
_EXTRA_NAMES={923000:'金曜符纸',923012:'隐金游龙'}

def _effect_path(value):
    return (isinstance(value,str) and value.startswith('fx/') and value.endswith('.sfx')
            and '..' not in value and len(value)<180)

def _extra_read(item):
    table=_UI.DATA_YAO_SHOP.data
    spec=table[item]
    if spec.get('hero_id')!=10 or spec.get('id',item)!=item:
        raise ValueError('wrong_role_or_item')
    currency=getattr(_sys.modules.get('com.data.cdata.currency'),'data',None)
    if currency is not None:
        row=currency.get(item)
        if row and row.get('name')!=_EXTRA_NAMES[item]:
            raise ValueError('wrong_visual')
    skill=spec.get('skill_id')
    if (item==923012 and skill!=1003) or (item==923000 and skill not in (None,0)):
        raise ValueError('wrong_visual_kind')
    animations={}
    mapping=spec.get('action_replace') or {}
    for old,new in mapping.items():
        if (isinstance(old,str) and isinstance(new,str) and old and new and old!=new
                and len(old)<64 and len(new)<64 and old not in _FANS and old not in ('idle','die','dead','death','walk','run')):
            animations[old]=new
    replacements={}
    for old,new in (spec.get('sfx_replace') or {}).items():
        if _effect_path(old) and _effect_path(new) and old!=new:
            replacements[old]=new
    cues=set(animations)
    if item==923012:
        for level in (2,1,3,4,5):
            base=_UI.DATA_SKILL.data.get((1003,level,-1))
            if not base:continue
            start=base.get('skillAction')
            if isinstance(start,str) and start and start not in _FANS and start not in ('idle','die','walk','run'):
                cues.add(start)
            for field in ('toushe_sfx','toushebaozha_sfx'):
                source=base.get(field)
                target=spec.get(field)
                if _effect_path(source) and _effect_path(target) and source!=target:
                    replacements[source]=target
            if start and replacements:break
        # These paths are actor-specific. Never replace common attack assets.
        if not cues:cues.add('skill0')
    else:
        cues.add('summon')
        if 'summon1' not in animations.values():cues.add('summon1')
        # The game's local summon end cue and the Seimei preview resource.
        default='fx/zhujue01/summon_end.sfx'
        dest=spec.get('toushebaozha_sfx')
        if not _effect_path(dest):dest='fx/zhujue01/summon1_end.sfx'
        replacements.setdefault(default,dest)
    if not animations and not replacements:raise ValueError('no_verified_mapping')
    if any(a in _EXTRA_ACTIONS for a in cues):raise ValueError('ambiguous_cue')
    _EXTRA_RULES[item]=replacements
    for src,dest in replacements.items():
        if src.startswith(('fx/zhujue01/','fx/zhujue01_bat/')) and src!=_OLD_FX:
            _EXTRA_DIRECT[src]=(item,dest)
    for action in cues:
        _EXTRA_ACTIONS[action]=(item,animations.get(action,action))
    return {'loaded':True,'animations':len(animations),'effects':len(replacements)}

def _init_extras():
    global _EXTRA_CURRENT
    _EXTRA_CURRENT=None
    for d in (_EXTRA_ACTIONS,_EXTRA_DIRECT,_EXTRA_RULES,_EXTRA_READY):d.clear()
    for item in _EXTRA_NAMES:
        try:
            _EXTRA_READY[item]=_extra_read(item)
        except Exception as exc:
            _EXTRA_READY[item]={'loaded':False,'reason':type(exc).__name__}
            _evidence('optional_effect_unavailable_'+str(item))

def _extra_action(actor,raw):
    global _EXTRA_CURRENT
    spec=_EXTRA_ACTIONS.get(raw)
    if spec is None:return raw
    if not _is_my_seimei(actor):
        if getattr(actor,'protoid',None)==10:_EXTRA_CURRENT=None
        return raw
    z=_scope(_FOX_ROUTES)
    if not z:return raw
    item,anim=spec
    _EXTRA_CURRENT=(_key(z),_time.monotonic(),item)
    _evidence('local_cue_'+str(item),raw)
    if anim!=raw:_evidence('local_action_'+str(item),anim)
    return anim

def _extra_fx(path):
    direct=_EXTRA_DIRECT.get(path)
    transient=_EXTRA_CURRENT
    if direct is None and (not transient or path not in _EXTRA_RULES.get(transient[2],{})):
        return path
    z=_scope(_FOX_ROUTES)
    if not z or _owner(z) is None:return path
    if transient and transient[0]==_key(z) and 0<=_time.monotonic()-transient[1]<=4.0:
        item=transient[2]
        mapped=_EXTRA_RULES[item].get(path)
        if mapped and not path.startswith('fx/common/'):
            _evidence('local_effect_'+str(item))
            return mapped
    if direct is not None and direct[0]==923000 and 'summon' in path:
        # A summon can be queued before the hero's own animation starts.
        if any(getattr(a,'protoid',None)==10 and getattr(a,'camp',None)!=z[1].ctrlCamp for a in z[0].entities.values()):return path
        _evidence('local_effect_923000')
        return direct[1]
    return path

def _visual_check():
    skins=_sys.modules['com.data.cdata.skin'].data[900]
    assert skins['name'][4]=='随云吟啸' and skins['item'][4]==419005 and skins['skin'][4]=='s5_shenlong'
    assert _sys.modules['com.data.cdata.character'].data[skins['skin'][4]]['modelId']=='s4_shenlongbeidou'
    skill=_UI.DATA_YAO_SHOP.data[923026]
    assert skill['skill_id']==9001 and skill['hero_id']==10 and skill['toushebaozha_sfx']==_NEW_FX
    assert _UI.DATA_SKILL.data[(9001,2,-1)]['toushebaozha_sfx']==_OLD_FX
    assert _UI.DATA_SKILL.data[(9001,2,-1)]['skillAction']=='skill1'
def _change(obj,name,make):
    original=getattr(obj,name)
    own=name in vars(obj)
    altered=make(original)
    setattr(obj,name,altered)
    _EDITS.append((obj,name,own,original,altered))
    assert getattr(obj,name) is altered
def _model(original):
    def show(self,value,*args,**kw):
        use=value
        if _ON and _path(value) in _HERO_PATHS and _path(value)!=_FOX:
            try:
                if _is_my_seimei(self):
                    use=_FOX
                    _evidence('fox_battle_selected',_scope(_FOX_ROUTES)[2].battleMode)
            except Exception as ex:_evidence('fox_selection_error',type(ex).__name__)
        if _ON and value==_SOURCE:
            try:
                skip=_mine(self)
                if skip:_evidence('model_skip_'+skip)
                else:
                    use=_TARGET
                    _evidence('model_selected',_scope()[2].battleMode)
            except Exception as ex:_evidence('model_error',type(ex).__name__)
        return original(self,use,*args,**kw)
    return show
def _action(original):
    def show(self,rawAnim,*args,**kw):
        global _TRANSIENT
        use=rawAnim
        if _ON and isinstance(rawAnim,str) and (rawAnim in _EXTRA_ACTIONS or rawAnim in ('skill1','skill1_yaozhige','idle','skill1_1','skill4','skill1_2','die','dead','death','die1','die_1','skill11')):
            try:
                a=self.entity
                use=_extra_action(a,rawAnim) if rawAnim in _EXTRA_ACTIONS else _on_visual_anim(a,rawAnim)
                if rawAnim in ('skill1','skill1_yaozhige','idle') and a.protoid==900 and _mine(a) is None:
                    if rawAnim=='idle':
                        if _COUNTS['idle_guard']<5:_evidence('idle_guard',[a.modelName,bool(getattr(a,'model',None))])
                    else:
                        z=_scope()
                        if z and a.modelName in (_TARGET,_SOURCE):
                            use='skill1_yaozhige'
                            _TRANSIENT=(_key(z),_time.monotonic())
                            _evidence('dragon_action',[rawAnim,use,a.modelName,z[2].battleMode])
            except Exception as ex:_evidence('action_error',type(ex).__name__)
        result=original(self,use,*args,**kw)
        if _ON and rawAnim=='skill1_1' and use=='skill11':
            try:_after_fan(self.entity,use)
            except Exception as ex:_evidence('fan_post_error',type(ex).__name__)
        return result
    return show
def _fx(original):
    def show(filename,*args,**kw):
        use=filename
        if _ON and isinstance(filename,str):
            try:
                use=_fan_fx(filename)
                if use==filename:use=_extra_fx(filename)
            except Exception as ex:_evidence('fan_fx_error',type(ex).__name__)
        if _ON and filename==_OLD_FX:
            try:
                z=_scope()
                if z and _TRANSIENT and _key(z)==_TRANSIENT[0] and 0<=_time.monotonic()-_TRANSIENT[1]<=3.7:
                    use=_NEW_FX
                    _evidence('effect_selected',z[2].battleMode)
                elif z:_evidence('no_matching_dragon_action')
            except Exception as ex:_evidence('effect_error',type(ex).__name__)
        return original(use,*args,**kw)
    return show
def state():
    return {'active':_ON,'scene':type(_G.currGameScene).__name__,'hooks':[name for obj,name,own,original,altered in _EDITS if getattr(obj,name) is altered],'counts':dict(_COUNTS),'observations':list(_ROWS)}
def restore():
    global _ON,_TRANSIENT,_FAN_LAST,_CHOICE
    _CHOICE=None
    _FAN_LAST=None
    _FALL_SEEN.clear()
    _EXTRA_ACTIONS.clear()
    _EXTRA_DIRECT.clear()
    _EXTRA_RULES.clear()
    _EXTRA_READY.clear()
    _ON=False
    _TRANSIENT=None
    failed=[]
    for edit in list(reversed(_EDITS)):
        obj,name,own,original,altered=edit
        try:
            if getattr(obj,name) is altered:
                if own:setattr(obj,name,original)
                else:delattr(obj,name)
            if getattr(obj,name) is not original:failed.append(name)
            else:_EDITS.remove(edit)
        except Exception:failed.append(name)
    return {'restored':not failed,'conflicts':failed,'active':_ON,'remaining':len(_EDITS)}
def begin():
    global _ON
    if _ON or _EDITS:return {'error':'existing_trial'}
    if getattr(_G.currGameScene,'battleRender',None) is not None:return {'error':'wait_for_lobby'}
    try:
        _visual_check()
        _check_fox()
        _check_fans()
        _init_extras()
        _change(_VIEW,"select_theme_cls",_gold_resource)
        _change(_VIEW,"get_res_id_cls",_gold_view)
        _change(_B,"sceneSfxOnceLoadedCb",_visible_fall)
        _change(_RENDER,'attr_entityAttr',_hp_visual)
        _change(_SLAVE,'_setModelName',_barrier)
        _change(_NPC,"_setModelName",_yard_model)
        _change(_Player,'_setModelName',_model)
        _change(_Anim,'_rawPlayAnim',_action)
        _change(_H,'createSfxAsync',_fx)
        _ON=True
        _yard_refresh()
        return state()
    except Exception as ex:
        return {'error':type(ex).__name__,'cleanup':restore()}
