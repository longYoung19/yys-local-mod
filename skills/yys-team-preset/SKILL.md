---
name: yys-team-preset
description: 为阴阳师阵容配置御魂方案。只负责把阵容的御魂方案设好：选套装/主属性/副属性段数、算面板、生成并校验御魂、保存为御魂方案（EquipDrawer）。不建队、不改队伍预设。
---

# 阴阳师 御魂方案

**职责边界：只做「御魂方案」**——给定阵容（式神/阴阳师/套装/硬条件/配速），把每个式神的御魂（6 件套）配好、算到满足条件下的最强、并写成游戏里的御魂方案。
**不做**：队伍预设（prefab team）的创建/改名/绑定/推送，不碰 `prefab_logic_*`。

## 流程

1. 读账号名册（`_roster_dump`）与套装表（`_suit_names`），确认式神个体 uid、觉醒、基础属性。
2. 从攻略图/文本取硬条件：套装、2/4/6 主属性、满暴、速度阈值、攻击最高/最低、治疗量、配速顺序。
3. 用 `skills/yys-team-preset/scripts/gen_items.py` 生成 6×人数 件 6★+15 御魂并严格校验。
4. 写入御魂方案：`equipDrawer` / `equipDrawerName` 数组 + `EquipDrawerLogic.saveDrawer(0, box_id, row, label)`（服务端持久化）+ `EquipPrefabPanel.saveYushe()`（绑定）。
5. 部署：推池 → 重启 → `suitnew` 建件 →（可选）`_kb_preset_apply` 只做方案部分。
6. 复核：`_drawer_dump` 看方案名/绑定；`_tune_panel` 看面板。

## 御魂模型

- 每件 6★+15、共 9 段副属性，单条 ≤6 段。
- 每段：固攻27 / 攻%3% / 固生114 / 生%3% / 固防5 / 防%3% / 速3 / 暴3% / 爆4% / 命4% / 抗4%。
- 1/3/5 固定主：攻486 / 防104 / 生2052。
- 2号 {攻%,防%,生%,速57}；4号 {攻%,防%,生%,命,抗}；6号 {攻%,防%,生%,爆伤89%,暴击}。
- 攻击 = 基攻×(1+攻%+套装攻%)+固攻；总暴伤 CD = 1+_baseCritPower+御魂暴伤+加成。
- 先过硬条件（满暴≥100%、速度严格>阈值、攻击最高等），再比 `攻击×CD`（生命型 `HP×CD`，治疗量同理）。
- 注意「未觉醒」用 `getUnAwakeBattleAttr()`，觉醒用 `getAwakeBattleAttr()`。
- 增益：因幡 30% 自身暴伤上限120%（需400%）；不见岳按防御 200%/50% 转攻上限目标40%/20%。

## 生成命令

```sh
cd /Users/erdd/dsh-yys
GEN=skills/yys-team-preset/scripts/gen_items.py
python3 -I "$GEN" <spec.json> --report <account.json> --base <最新 cbg_plan.json> --write <RUN>
python3 -I docs/presets/check_presets.py build/<RUN>/cbg_plan.json --team '<队名>' --strict --pool build/suit_equips_plan.json
```

spec 字段：`name/group/yys/hunling/shss_id/heroes[]`，每个 hero：`heroId, uid, suits[], main[3], rolls`（段数字典或 6 个逐件字典）。

## 御魂方案写入（游戏内 EquipDrawer）

- 方案名（截 20 字）：`队名-式神名`
- `EquipDrawerLogic.get_drawer_field("equipDrawer")` 是 6 件 uid 列表的数组，`equipDrawerName` 名称数组，`equipDrawerYushe` 绑定数组 `[[heroUid, teamTid]]`。
- 新建/更新方案后必须调 `dl.saveDrawer(0, i, row, label)` 才会持久化到服务端。
- 数组变长时记得把 `equipDrawerYushe` 扩展到同样长度。

## 现场调属性（可选）

- `python3 tools/yh_tune.py list/show/set/main/panel`
- 网页：`python3 tools/yh_tune_server.py 8891` → http://127.0.0.1:8891
- 直接改库存御魂字段（`_rattr`/`_randAttrRates` + 清缓存）即可，重启后仍在。

## 注意

- 游戏进面板会使 tick 停止；设备操作前确认 `status.json` 新鲜（通常需完全重启游戏）。
- 服务器慢：一次 RPC 后等 10–15 秒再判断，不要重复发（曾因此造出多条重名队）。
- 生成/回滚：`python3 -I "$GEN" --rollback <RUN>`。
