# 阴阳师 御魂搭配 评分最优解（可复用 skill）

用于「给定式神 + 套装 + 指标 + 属性限制，构造/筛选出评分最高的 6 件御魂」这一类需求。

## 适用场景

- 用户说：御魂搭配评分上不去 / 帮我配一套最高分的 / 生成一套满足速度>X、暴击>=Y 的狂骨+歌姬 …
- 需要先算出「评分公式 + 基础属性」，再穷举或求理论最优，最后把御魂写进游戏。

## 关键事实（实测 2026-12-20，雪御前）

- **评分公式：`score = 攻击 × 暴击伤害(总)`**
  - `attack = 基础攻击 × (1 + 攻击加成合计 + 套装加成) + 攻击(flat)`
  - `暴击伤害(总) = 150% + 御魂暴伤合计(主属性+副属性)`（即 1.5 + subs）
  - 狂骨 2 件套 = +15% 攻击（已计入 `attack`）
  - 反例：`攻击 × (1+暴伤)` 是错的，会算错 20% 左右。
- 雪御前（heroId 591）实测基础值：`攻击 3644.8 / 暴击 13% / 暴伤 150% / 速度 107`
  （游戏里属性面板显示 `攻击 3913+3800` 之类，含六道印记/御灵等其他加成，**不能用面板数反推**）
- 评分限制条件是**总属性**（含式神基础）。
- 御魂副属性模型（与 `suit_equips_plan.json` 一致）：
  - 每件 6★15级：主属性 + 4 条副属性，共 **9 段**强化，单条属性最多 **6 段**。
  - 每段：暴击 +3%、暴伤 +4%、攻击加成 +3%、速度 +3、命中/抵抗 +4%。
  - 主属性（6★ 满）：2 号位 速度 57 / 攻击加成 55%；4 号位 攻击加成 55%；
    6 号位 暴击 55% / 暴伤 89%；1/3/5 号位 攻 486 / 防 104 / 生命 2052。
- **坑：暴击正好 100.0% 会被「暴击>=100%」过滤掉**（浮点边界）。要么放宽限制到
  99%，要么把暴击堆到 103%（多 1 段）。

## 数据位置

- 御魂池 / 生成计划：`/Users/erdd/dsh-yys/build/suit_equips_plan.json`
  - `items[i] = [uid, suitId, slot(1..6), mainAttrIdx, mainVal, vals[11]]`
  - 属性索引：`0攻击 1攻击加成 2生命 3生命加成 4防御 5防御加成 6速度 7暴击 8暴伤 9命中 10抵抗`
  - `vals[i]` 是**绝对值**（暴击 0.18 表示 18%，速度 18 表示 18），不是段数
  - 狂骨=300048，鬼灵歌伎=300077
- 设备：iPad `62B356DC-D473-5003-89B1-1C2033E3E17F`，
  bundle `dev.yuhuncheck.crit95.k75g29kcwr`，
  support 目录 `Library/Application Support/LocalTrialRestore/`（`--domain-type appDataContainer --domain-identifier ... --user mobile`）

## 工作流程

1. **确认基础属性**（优先读游戏里的计算属性字典，而不是面板文字）：
   - 在「御魂搭配」出过结果后，用探针调
     `module.yuhun_setting.YuhunMatchLogic.get_cur_calc_result(hero_uid)`
     看最后 attrs 字典（`atk / critical_rate / critical_pow / spd`）。
   - 或者 `h.getAwakeBattleAttr()` 等。探针 tick 进了面板会停，**必须重启游戏**才恢复。
2. **穷举现有池**（所有 4+2 组合）：
   ```
   python3 /Users/erdd/dsh-yys/skills/yuhun-optimizer/optimize.py pool \
     --base-atk 3644.8 --base-crit 0.13 --base-cd 1.5 --base-speed 107 \
     --min-crit 1.0 --min-speed 162 --top 5
   ```
   输出 `score / atk / cd / crit / spd` 和 6 个 uid。
3. **理论最优**（不限现有御魂、任意合法段数分配）：
   ```
   python3 optimize.py theory --base-atk 3644.8 --base-crit 0.13 \
     --base-cd 1.5 --base-speed 107 --min-crit 1.0 --min-speed 162
   ```
   输出 rolls(crit,cd,atk,spd) + 2 号位/6 号位主属性选择。
   注意：把 `--min-crit` 设成 `1.02` 可避开 100% 边界。
4. **生成 6 件御魂 → 追加到 plan**：
   - 用 `secrets.token_hex(12)` 生成 uid（24 hex，别与已有重复）
   - 按上面的属性索引组 `vals`，例如「暴击 6 段 + 暴伤 2 段 + 攻% 1 段」→
     `vals = [0,0.03,0,0,0,0,0,0.18,0.08,0,0]`；主属性 6 号位暴伤 → `bidx=8, bval=0.89`
   - `items.append([uid, suit, slot, bidx, bval, vals])`
   - 推设备：
     ```
     xcrun devicectl device copy to -d 62B356DC-D473-5003-89B1-1C2033E3E17F \
       --domain-type appDataContainer --domain-identifier dev.yuhuncheck.crit95.k75g29kcwr \
       --user mobile --source suit_equips_plan.json \
       --destination "Library/Application Support/LocalTrialRestore/suit_equips_plan.json"
     ```
   - **完全重启游戏** → `_suitnew_tick` 会把新 uid 加进背包（`_SN_DONE` 每次重启重置，
     按 uid 跳过已有）→ 进「御魂搭配」重算。
5. **验证**：读 `get_cur_calc_result(hero_uid)` 顶条 `score` / uids；
   若被过滤，检查是不是 crit 命中 100% 边界或速度没到。

## 已验证结果（雪御前，狂骨4+歌姬2，伤害输出，速度>162，暴击>=100%）

- 初始池最优：18361.36
- 加「速度副属性」调整后：19993.73
- 理论最优（crit29/cd13/atk12）：**23263.4**（攻击 7994、暴伤 291%、速度 164、暴击 100%）——
  但 100% 边界会被过滤，放宽到 99% 或再加 1 段暴击（103%）→ 22945。
- 最佳 uid 见 build/suit_equips_plan.json 里 `arch` 带 `H 全员最优(理论)` / `I 最优(安全)` 的 6 件。
