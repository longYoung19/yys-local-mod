# 本地靶场：爬塔协议（KSM 迷宫风格）

**仅本地练习**：`mock_server.py` 是内存里的玩具服务，不连任何线上服务；所有请求都发到 `127.0.0.1`。

## 运行

```bash
# 弱模式（故意留了服务端校验漏洞）
python3 mock_server.py --mode vuln --port 8765
# 加固模式
python3 mock_server.py --mode hardened --port 8766

# 另开终端跑攻击脚本
python3 attack_tests.py --port 8765
```

## 协议（仿 KSM 爬塔）

| 方法 | 参数 | 说明 |
|---|---|---|
| `ksm_maze_logic.get_map_info` | `{}` | 返回 `info.map.floor / cells` |
| `ksm_maze_logic.play_work_fight` | `{x, y}` | 开一场格子战斗，返回 `battle_id` + `battleparams` |
| `on_client_battle_end` | `{battle_id, is_win, mode, detail:{total_damage,...}}` | 客户端上报战斗结果 |
| `ksm_maze_logic.active_trigger_event` | `{x, y}` | 触发格子事件 |
| `query_show_reward` | `{cmd: 998}` | 领取/查看奖励 |
| `dev.state` | `{}` | 测试用：查看体力/勾玉/魂玉/层数 |

## 攻击面 & 实测结果

| 攻击 | vuln 模式 | hardened 模式 |
|---|---|---|
| 不战斗直接上报结算（伪造 battle_id=99999） | `re:0` 拿到 勾玉+10 魂玉+2 体力+1 | `re:2001 unknown_battle` |
| 同一 battle_id 重放结算 5 次 | 勾玉 +50 魂玉 +10 体力 +5 | 只成功 1 次，+10/+2 |
| 上报 `total_damage=1e15` 让奖励跟着膨胀 | 勾玉 +10,000,000,010 | 奖励与服务端记录解耦，`re:2002 already_settled` |
| 坐标 `-1/999999`、字符串 `"abc"` | 直接接受并建格子 | `re:1001 bad_coord` |
| 体力为 0 仍能开战 | 能（vuln 模式根本没扣/没查体力） | `re:1003 no_stamina` |
| 对已完成格子再发 `active_trigger_event` | 不校验 | `re:3002 cell_not_ready` |

## 加固要点（对应 hardened 的实现）

1. **结算只认服务端状态**：`battle_id` 必须存在、属于本次玩家、未结算；奖励数值从服务端配置算，完全忽略客户端上报的伤害/胜负/模式。
2. **幂等**：每个战斗只结算一次（用 used 标记或幂等键），重放直接拒绝。
3. **输入白名单**：坐标必须是整数且在棋盘范围内；类型不对直接拒绝。
4. **资源前置扣减**：开战前检查并原子扣除体力（加锁，避免并发双花）。
5. **格子状态机**：只能对 `state==1` 的格子触发事件；已完成的格子拒绝。
6. 其它建议：按玩家限速、记录异常上报埋点、别把 `cmd` 这种调试参数留在生产接口里。
