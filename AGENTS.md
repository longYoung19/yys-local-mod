# 阴阳师本地 mod —— 协作约定（lead + codex）

## 分工（已定）

- **lead（本会话）**：真机现场定位——stage 探针、内存/模块扫描、堆栈追踪、日志取证（callrec.log）、推送文件到 iPad、重启/实测验证。
- **codex（gpt-6.3-astra）**：工程化实现——把 lead 给的事实与证据写成健壮代码，带 smoke test / 回滚脚本 / 校验。
- 流程：lead 定位根因 → 证据打包给 codex → codex 出实现 → lead 审查、**删掉它加的过度限制** → 推送 → 实测。

## 铁律：codex 写的“限制”要删掉

- 调 codex 时必须在提示词里写明：**不要加战斗场景限制/守卫**（如 engineLocation==LOCAL、非回放、单人/观战判定、controller 类型/身份校验、ctrlCamp 必须 int、campData.camp 一致、数值范围检查、“prepare 必须引用 obCombatStart 才 patch”、只扫描 battleengine.* 模块等）。
- 交付前 lead 必须审查 codex 的代码，把这些限制删掉；只保留：异常保护、observe 调试开关、每场一次的去重标记。
- 历史教训：codex 的满火修复一度因为本地/回放/单人/controller/值域等守卫把真实对局全跳过（GH skip …），删掉限制后才生效。

## 其它事实

- 设备：iPad `62B356DC-D473-5003-89B1-1C2033E3E17F`，bundle `dev.yuhuncheck.crit95.k75g29kcwr`，
  support 目录 `Library/Application Support/LocalTrialRestore/`（hot/ 下的 persist_cbg.py、skillmax_probe.py 等热加载）。
- tick 进入面板会停，只能完全重启游戏恢复；诊断只能写 callrec.log（`_clog`）。
- 评分公式：`score = 攻击 × 暴击伤害(总)`；御魂搭配表、优化脚本在 `skills/yuhun-optimizer/`。
- 不 git commit，除非用户明确要求。
