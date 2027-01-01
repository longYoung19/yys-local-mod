#!/usr/bin/env python3
"""阴阳师 御魂搭配 评分最优解 —— 可复用脚本

两种模式:
  pool   : 从现有 suit_equips_plan.json 的御魂池里穷举所有 4+2 组合，找最高分
  theory : 忽略现有御魂，按合法副属性段数分配(每件 9 段、单条<=6 段)求理论最优

公式(游戏实测):  score = attack * critPower_total
  attack = base_atk * (1 + sum(atkRate) + set_bonus) + atkFlat
  critPower_total = 1.5 + sum(critDmg)
  critRate total  = base_crit + sum(crit)
  speed total     = base_speed + sum(speed)
约束: critRate >= min_crit 且 speed > min_speed   (默认 1.0 / 162)
套装: 4 狂骨(300048) + 2 歌姬(300077)，狂骨 2 件套 +15% 攻击

用法示例:
  python3 optimize.py pool --plan ../../build/suit_equips_plan.json
  python3 optimize.py theory --base-atk 3644.8 --base-crit 0.13 --base-cd 1.5 --base-speed 107
"""
import argparse, json, itertools, secrets
from collections import defaultdict

ATTR = ['atkFlat', 'atkRate', 'hpFlat', 'hpRate', 'defFlat', 'defRate',
        'speed', 'crit', 'critDmg', 'hit', 'resist']
ATTR_CN = ['攻击', '攻击加成', '生命', '生命加成', '防御', '防御加成',
           '速度', '暴击', '暴击伤害', '效果命中', '效果抵抗']
# 每“段”副属性价值（与 suit_equips_plan.json 的数值口径一致）
SEG = {'crit': 0.03, 'critDmg': 0.04, 'atkRate': 0.03, 'speed': 3.0}
SUIT_WK = 300048   # 狂骨
SUIT_GJ = 300077   # 鬼灵歌伎


def stat_of(rec):
    """rec = [uid, suit, slot, bidx, bval, vals(11)]  -> list[11]"""
    s = [0.0] * 11
    s[rec[3]] += rec[4]
    for i, v in enumerate(rec[5]):
        s[i] += v
    return s


def score_of(af, ar, sp, cr, cd, base):
    crit = base['crit'] + cr
    spd = base['speed'] + sp
    if crit < base['min_crit'] or spd <= base['min_speed']:
        return None
    atk = base['atk'] * (1 + ar + base['set_bonus']) + af
    return atk * (base['cd'] + cd), atk, base['cd'] + cd, crit, spd


def load_plan(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def save_plan(path, d):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False)


def mode_pool(args):
    d = load_plan(args.plan)
    base = dict(atk=args.base_atk, crit=args.base_crit, cd=args.base_cd,
                speed=args.base_speed, min_crit=args.min_crit,
                min_speed=args.min_speed, set_bonus=args.set_bonus)
    by = defaultdict(list)
    for r in d['items']:
        if r[1] in (SUIT_WK, SUIT_GJ):
            by[(r[1], r[2])].append(r)
    canon = {}
    for k, v in by.items():
        canon[k] = [(r[0],) + tuple(stat_of(r)[i] for i in (0, 1, 6, 7, 8)) for r in v]
    n_gj = 6 - args.counts
    best = []
    for gj in itertools.combinations(range(1, 7), n_gj):
        lists = [canon[(SUIT_GJ if sl in gj else SUIT_WK, sl)] for sl in range(1, 7)]
        for combo in itertools.product(*lists):
            af = ar = sp = cr = cd = 0.0
            for c in combo:
                af += c[1]; ar += c[2]; sp += c[3]; cr += c[4]; cd += c[5]
            r = score_of(af, ar, sp, cr, cd, base)
            if r is None:
                continue
            sc, atk, cdT, crit, spd = r
            best.append((sc, combo, atk, cdT, crit, spd))
    best.sort(key=lambda x: -x[0])
    for sc, combo, atk, cdT, crit, spd in best[:args.top]:
        print('score=%.2f atk=%.1f cd=%.3f crit=%.3f spd=%.1f' % (sc, atk, cdT, crit, spd))
        print('  uids:', [c[0] for c in combo])
    if not best:
        print('no feasible combo')
    return best


def mode_theory(args):
    """所有合法 9 段副属性分配的全局最优（每件<=6 段/条）。"""
    opts = [(c, d, a, s) for c in range(7) for d in range(7)
            for a in range(7) for s in range(7) if c + d + a + s == 9]
    reach = {(0, 0, 0, 0)}
    for _ in range(6):
        reach = {(st[0] + o[0], st[1] + o[1], st[2] + o[2], st[3] + o[3])
                 for st in reach for o in opts}
    base = dict(atk=args.base_atk, crit=args.base_crit, cd=args.base_cd,
                speed=args.base_speed, min_crit=args.min_crit,
                min_speed=args.min_speed, set_bonus=args.set_bonus)
    best = None
    for c, d2, a, s in reach:
        for m2 in ('atk', 'spd'):
            for m6 in ('crit', 'critDmg'):
                crit = base['crit'] + 0.03 * c + (0.55 if m6 == 'crit' else 0)
                spd = base['speed'] + 3 * s + (57 if m2 == 'spd' else 0)
                if crit < base['min_crit'] or spd <= base['min_speed']:
                    continue
                cd = base['cd'] + 0.04 * d2 + (0.89 if m6 == 'critDmg' else 0)
                atk = base['atk'] * (1 + base['set_bonus'] + 0.55 +
                                     (0.55 if m2 == 'atk' else 0) + 0.03 * a) + 486
                sc = atk * cd
                if best is None or sc > best[0]:
                    best = (sc, (c, d2, a, s), m2, m6,
                            dict(crit=round(crit, 3), spd=round(spd, 1),
                                 cd=round(cd, 3), atk=round(atk, 1)))
    print('THEORY BEST: score=%.2f rolls(crit,cd,atk,spd)=%s m2=%s m6=%s %s'
          % (best[0], best[1], best[2], best[3], best[4]))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='mode', required=True)
    for name in ('pool', 'theory'):
        p = sub.add_parser(name)
        p.add_argument('--plan', default='/Users/erdd/dsh-yys/build/suit_equips_plan.json')
        p.add_argument('--base-atk', type=float, default=3644.8)
        p.add_argument('--base-crit', type=float, default=0.13)
        p.add_argument('--base-cd', type=float, default=1.5)
        p.add_argument('--base-speed', type=float, default=107.0)
        p.add_argument('--min-crit', type=float, default=1.0)
        p.add_argument('--min-speed', type=float, default=162.0)
        p.add_argument('--set-bonus', type=float, default=0.15)
        p.add_argument('--top', type=int, default=5)
        p.add_argument('--counts', type=int, default=4, help='狂骨件数(4)')
    args = ap.parse_args()
    if args.mode == 'pool':
        mode_pool(args)
    else:
        mode_theory(args)


if __name__ == '__main__':
    main()
