# 阴阳师本地魔改（iOS 热加载研究）

本地研究用的 Python 热加载 hook / 数据修改集合（个人备份，非公开分发）。

## 目录

- `build/persist_cbg.py` —— 主热加载文件（由游戏运行时加载）
- `build/skillmax_probe.py` —— tick 探针（stage 协议驱动）
- `build/restore_coordinator.py` / `restore_coordinator_v4.2.py` —— 恢复协调器
- `build/roster_inject.py`、`build/skillmax_runtime.py`、`build/wpk_*.py` —— 辅助工具
- `build/test_*.py` —— 测试
- `extracted_payload/appearance.py` —— 外观/姿度本地渲染替换实现（晴明/神乐等）
- `docs/`、`skills/`、`tools/`、`lab/`、`local_reward_lab/` —— 文档、技能与实验

## 说明

- 运行时数据目录：`Library/Application Support/LocalTrialRestore/`（设备上，`hot/persist_cbg.py`）
- stage 协议：写 `stage.json`（`{"funcs":[...],"t":...}`）→ 运行结果写 `stage_out.json`
- 诊断日志写 `callrec.log`
- 大体积产物（IPA 解包、备份、截图等）不在仓库中
