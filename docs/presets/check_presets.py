#!/usr/bin/env python3
"""离线读取项目预设，核对引用、位置与队伍差异。不写配置，不启动游戏。"""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def read(path):
    return Path(path).read_text(encoding='utf-8-sig')

def load(path):
    return json.loads(read(path))

def audit(p, target=None):
    teams, inventory = p['teams'], p['equips']
    names = p.get('names', {})
    warnings, errors, refs, lengths = [], [], Counter(), Counter()
    keys = Counter(t.get('name') for t in teams)
    labels = Counter()
    selected = 0
    for number,t in enumerate(teams, 1):
        name = t.get('name', '')
        if target is not None and name != target:
            continue
        selected += 1
        label = f'#{number} {name}'
        h, eq = t['heroIds'], t['equips']
        if not name or len(h) != len(eq) or not 1 <= len(h) <= 6:
            errors.append(f'{label} 名称或成员/方案数量不合法')
        if len(h) != len(set(map(str,h))):
            errors.append(f'{label} 重复式神编号')
        if keys[name] > 1:
            warnings.append(f'{label} 队名出现 {keys[name]} 次，请对照有序成员')
        if str(t.get('yys')) not in p.get('yys', {}):
            warnings.append(f'{label} 阴阳师不在配置表')
        if t.get('shss_id') and str(t['shss_id']) not in names:
            warnings.append(f'{label} 御灵未识别')
        if t.get('hunling') and t['hunling'] not in p.get('hunlings', {}):
            warnings.append(f'{label} 契灵未在内嵌表中找到')
        used = set()
        for pos,(hid, row) in enumerate(zip(h,eq),1):
            title = names.get(str(hid), str(hid))
            desc = f'{label} / {pos}号成员 {title}'
            if str(hid) not in names or (p.get('need_ids') and hid not in p['need_ids']):
                warnings.append(desc+' 不在名称表或计划名单，请核实')
            if not isinstance(row,list):
                errors.append(desc+' 方案应为列表');continue
            lengths[len(row)]+=1
            if not row:
                if target:
                    warnings.append(desc+' 未绑御魂')
                continue
            labels[(name+'-'+title)[:20]]+=1
            slots=[];sets=Counter()
            for uid in row:
                if uid in used:
                    errors.append(desc+' 队内重复引用御魂')
                used.add(uid)
                item=inventory.get(uid)
                if not item:
                    errors.append(desc+' 御魂不在本计划装备表');continue
                if len(item)!=7 or not isinstance(item[6],list) or len(item[6])!=11:
                    errors.append(desc+' 装备记录格式不符');continue
                slots.append(item[1]);sets[item[0]]+=1
            if len(row)!=6 or set(slots)!=set(range(1,7)):
                msg=desc+f' 实际位置={slots}，缺位={sorted(set(range(1,7))-set(slots))}'
                if len(row)<6 and len(row)==len(set(slots)) and set(slots)<=set(range(1,7)):
                    warnings.append(msg)
                else:
                    errors.append(msg)
            elif slots!=list(range(1,7)):
                warnings.append(desc+' 引用未按1至6号位排序')
            if target:
                print(f'  {pos}. {title} | 位置 {slots} | 套装件数 {dict(sets)}')
        refs.update(used)
    if target is not None and selected==0:
        errors.append('未找到队名：'+target)
    for title,num in labels.items():
        if num>1:
            warnings.append('截断后方案同名：'+title)
    print(f'队伍 {selected}，成员位 {sum(lengths.values())}，非空方案 {sum(lengths.values())-lengths[0]}，六件记录 {lengths[6]}，空位方案 {lengths[0]}')
    print(f'引用的不同御魂 {len(refs)}；所选队伍中跨队共用 {sum(n>1 for n in refs.values())} 件')
    return warnings,errors

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',nargs='?',type=Path,default=ROOT/'build/cbg_plan.json')
    ap.add_argument('--team',help='按队名精确匹配，同名队会全部显示')
    ap.add_argument('--pool',type=Path,help='仅比较另一御魂池与队伍装备表的 UID 交集')
    ap.add_argument('--baseline',type=Path,help='另做追加检查：候选必须保留原队伍前缀和所有非 teams 字段')
    ap.add_argument('--strict',action='store_true',help='警告也返回非零状态')
    a=ap.parse_args()
    try:
        p=load(a.plan)
        w,e=audit(p,a.team)
        if a.pool:
            rows=load(a.pool)['items']
            ids={x[0] for x in rows}
            print(f"队伍装备表 {len(p['equips'])}，优化池 {len(rows)}，UID 交集 {len(ids.intersection(p['equips']))}")
            if len(ids)!=len(rows):e.append('优化池有重复 UID')
        if a.baseline:
            before=load(a.baseline)
            n=len(before['teams'])
            if p['teams'][:n]!=before['teams'] or dict(p,teams=before['teams'])!=before:
                e.append('原队伍或非 teams 字段改变，不是纯追加')
            else:
                print(f"保留前 {n} 队，新增 {len(p['teams'])-n} 队；非 teams 字段一致")
        for msg in w: print('提示：'+msg)
        for msg in e: print('错误：'+msg)
        print(f'结构错误 {len(e)}，提示 {len(w)}（未验证实机）')
        return int(bool(e or (a.strict and w)))
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError) as ex:
        print(f'读取或格式错误：{ex}');return 2

if __name__=='__main__':
    raise SystemExit(main())
