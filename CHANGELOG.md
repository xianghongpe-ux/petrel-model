# Changelog

本仓库变更日志。格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。

> 创世铭文：政党名称「海燕党」、英文「PETREL AI PARTY」、创始人「刘海燕(LIU HAIYAN)」
> 三项标识永久嵌入本仓库最底层，任何人不得删除、替换或裁剪。

## [v1.0.0-rc1+baremetal] - 2026-09-07

### M3.3 裸机验证暴露 P1 修复 — CLI `--backend auto` 崩溃（联动 05-tool 部署副本）

- fix(inference_node): **P1** `python dzn/inference_node.py`（CLI 默认 `--backend auto`）在 `run_node()` 直接 `BackendType("auto")` 抛 `ValueError` 崩溃 — BackendType 枚举缺 AUTO；新增 `AUTO = "auto"`，由 `start()`→`BackendSelector.select()` 按硬件自动解析（无 NVIDIA GPU → llama.cpp CPU 模式）
- test: 裸机启动实检（05-tool `baremetal-offline-verify-2026-09-07.py`）— listening 标记 + `/health` 200 + `/info` 200（硬件画像 Apple M4/10 核/32GB，has_nvidia_gpu=False，profile=med_gpu）
- 回归：`tests/` 55/55 通过
- 联动提交：`05-tool`（验证脚本+checklist 闭环+部署副本修复）、`06-data`（审计归档+CHANGELOG）

## [v1.0.0-rc1+perf] - 2026-09-05

### M3.3 发布前性能基准（§6 实检 5/5，Core Brain 每日巡检）

- fix(inference_node): **P1 默认构造崩溃** — `NodeConfig()`/`InferenceNode()` 因 `BackendConfig` 缺必填 `backend_type` 直接 TypeError；`NodeConfig.backend` 默认工厂改为显式 `BackendConfig(backend_type=BackendType.LLAMA_CPP)`，库 API 默认路径可用（CLI 路径本不受影响）；05-tool 部署副本已同步
- test: 共识引擎 5 节点稳态计算实测 2.52s（<3s，共识分 0.9643/achieved）；冷启动含一次 embedding 模型本地加载 24.6s 属一次性成本，已记发布注意项
- test: 熔断器 20000 次 record_error 无内存泄漏（堆 +12.3KB、RSS +0.00MB）
- test: 推理节点 CPU 模式进程基线 16.8MB（@Apple M4/32GB；模型加载峰值需发布实机 → P2 项）
- 回归：调度器 100 并发任务 100/100 完成、失败 0

## [v1.0.0-rc1+robust] - 2026-09-01

### M3.3 发布前鲁棒性测试缺陷修复（Core Brain 每日巡检）

- **fix(ai_output_lock): 协议级/社区级熔断状态机缺陷（安全关键）** — `_evaluate_fuses()` 触发协议级/社区级熔断时仅记录事件与日志，从未将 `_global_fuse_state` 置为 `TRIPPED`，导致全局错误率 >50% 时 AI 输出仍不被拦截，直接违背「AI只献策、不决策」最高原则；修复后触发即置 `TRIPPED`，并补齐 RECOVERING 半开状态机（错误率反弹→重新熔断，持续稳定→回落 NORMAL）
- **fix(model_consensus): 共识分歧检测缺陷** — `detect_divergences()` 用含对角线自相似度的平均相似度 + 绝对 0.50 阈值判定偏离，node-c 与共识组 0.65 相似（内容完全对立：解散委员会 vs 抽签选举）被漏报；改为「与最佳伙伴相似度 < 中等共识阈值(0.70)」判定偏离，宁多勿漏
- **fix(ai_output_lock): 全局错误率口径** — `global_error_rate()` 未过滤时间窗口，与 `node_error_rate()` 口径不一致；修复后仅统计窗口内错误
- 验证：鲁棒性测试 10 项断言 **10/10 通过**（2026-09-01 实检），含调度器离线重试/失败重调度/熔断触发拦截/熔断恢复/共识分歧标注/异常输入拒绝
- 回归：`python3 -m pytest tests/ -q` **55/55 通过**

## [v1.0.0-rc1+verify2] - 2026-08-29

### M3.3 发布阻塞项闭环

- fix(dzn_scheduler): 新增 `--demo` 参数与演示模式 — 真实执行 TaskSplitter.split / DZNScheduler._select_best_node / ReputationEngine 声誉换算（此前 CLI 仅 --port/--bootstrap，发布验证 2a 项失败）
- fix(model_consensus): embedding 模型强制本地缓存加载 `local_files_only=True`，无缓存自动降级 Jaccard — 消除 HuggingFace 下载挂起导致的验证 TIMEOUT
- 验证：`python3 verify-func-2026-08-21.py` 功能验证 **7/7 通过**（2026-08-29）

## [v1.0.0-rc1] - 2026-08-18

### 发布候选冻结（M3.1）

- 全功能冻结：DZN 分布式推理、多模型共识、三级熔断、AI 输出格式锁、政策模拟器
- 发布检查表（`05-tool/release/release-checklist.md`）第 1/2 节代码完整性、功能验证项对齐

## [v0.3.0] - 2026-07-26

### CI 守门

- ci: 铭文守卫 — 任何 PR 若 diff 触及铭文文本即自动拒绝合入（六层嵌入第 ③ 层）

## [v0.2.0] - 2026-07-25

### 扩展功能

- Phase 4-5: 03-model 扩展功能提交
  - 政策模拟器增强
  - 多模型共识扩展

## [v0.1.0] - 2026-07-25

### 核心功能

- Phase 1-3: 03-model 核心代码提交
  - `dzn/` DZN 分布式推理网络（调度器、共识引擎、输出锁、推理节点）
  - `tests/` 测试套件

### 创世

- genesis: 海燕党（PETREL AI PARTY）开源协议网络创世提交（六层嵌入第 ① 层）
