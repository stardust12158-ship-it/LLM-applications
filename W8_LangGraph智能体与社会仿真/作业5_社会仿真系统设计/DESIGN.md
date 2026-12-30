# 我的仿真系统设计：研究生课程论文 AI 使用规范的舆论极化与跨群干预仿真

> 对应 Week 08 社会仿真实验主作业（`langgraph-sim-app-lab.md` §4，参照设计方案 `design-polarization-sim.md`）。  
> 实现路线：**路线 A（纯 mock 规则世界，必做）+ 路线 B（Streamlit 配置台 + Plotly 网络图与极化曲线）**。

## 1 研究问题
- **基座层**：在存在阵营分群与信息回音室（`community` 拓扑、`bridges=1`）的社交网络中，个体对「研究生在课程论文写作中应该尽可能多地使用 AI 工具辅助」这一议题的立场，是否会随多轮讨论自发向两极强化？不同网络拓扑（`community` 回音室 vs `small_world` 跨群接触）如何重塑群体极化与簇结构？
- **干预层**：当系统在第 3 轮触发「跨群桥接与理性评论推送」干预（新增 6 条跨群连边并注入跨群理性评论缓和效应）时，能否有效抑制回音室内的极化指数（`polarization_std`）与极端立场占比（`extreme_ratio`）？
- **理论依据**：Sunstein 群体极化与信息茧房理论（同质互动触发立场极端化）、Allport 接触假说（跨群接触促进立场折中）、以及 `design-polarization-sim.md` §1–§3 的三层架构分工。

## 2 agent 定义
- **数量**：$N = 20$（满足 $\ge 10$ 验收要求，且可在 Streamlit 侧栏按 10–40 调节）。
- **persona（中性人口学壳，不注入预设立场与说话风格）**：按学科背景循环分配中性身份标签（`经管类硕士生`、`社会学博士生`、`公共政策硕士生`、`金融学硕士生`、`法学研究生` + 编号 `#00`–`#19`），避免语言刻板印象干扰网络机制识别。
- **认知机制**：
  - 路线 A/B（本实现）：规则驱动的 `OpinionAgent.step()`，每轮区分同阵营邻居与跨阵营邻居，记录可审计的更新理由 `last_reason`；
  - 路线 C 扩展接口：保持「唯一结合缝」（`Agent.step()` → `graph.invoke()`），可将规则函数无痛替换为 `perceive → reflect → decide / hold` LangGraph 心智图。

## 3 网络与初始状态
- **拓扑与参数**：
  - 主拓扑：`community`（2 个等规模社区，社区内采用环形近邻连边 `k_intra=4`，社区间仅保留 `bridges=1` 条随机桥接边，构建典型回音室）；
  - 对照拓扑：`small_world`（Watts-Strogatz 小世界网络 `k=4, p=0.25`）。
- **camp 派生规则**：`community` 拓扑按社区归属派生（前 10 人为阵营 0，后 10 人为阵营 1）；`small_world` 拓扑按节点索引奇偶派生（天然具备高跨群接触率）。
- **初始立场分布**：双峰分布（`bimodal`），阵营 0 围绕 `-init_center`（默认 `-0.55`）、阵营 1 围绕 `+init_center`（默认 `+0.55`）叠加 `[-0.12, +0.12]` 均匀随机扰动，立场严格裁剪在 `[-1, +1]`。

## 4 互动规则
- **每轮更新规则（mock 规则版）**：
  - 若当前节点仅接触同阵营邻居（纯回音室）：立场向所属阵营极点（`-1` 或 `+1`）按步长 `echo_strength=0.14` 强化；
  - 若当前节点同时接触跨阵营邻居：同时受同阵营均值微弱牵引（`0.5 * echo_strength`）与跨阵营均值拉回（`cross_pull=0.22`）；
  - 若干预已激活：额外叠加跨群理性评论缓和项 `intervention_damping * (0 - old)`（`0.18`）；
  - 若无邻居连边：保持原立场（对应心智图的 `hold` 短路分支）。
- **评论流通**：路线 A/B 以结构化规则痕迹字符串 `last_reason` 模拟评论暴露机制（可逐轮追溯「纯同阵营回音强化」或「跨阵营拉回 + 干预收敛」）；路线 C 可接入 `seen_comments` 文本流。
- **发言权**：当前版本默认全员发声，预留 `degree_weighted` 扩展位。

## 5 干预与 A/B
- **干预名称**：跨群桥接与理性评论推送（`intervention_enabled`）。
- **实现方式与触发轮次**：在第 3 轮（`intervention_round=3`）开始时，在两个阵营之间随机新增 `intervention_bridges=6` 条跨群连边（提升结构自变量 `cross_cutting_ratio`），并激活跨群理性评论缓和机制（`intervention_damping=0.18`）。
- **A/B 对照设计**：严格固定 `seed=42` 与全部网络/初始参数，仅翻转 `intervention_enabled`（`False` vs `True`）运行两次，比较逐轮 `polarization_std`、`extreme_ratio` 及同一 Agent（如 `#00`）的轨迹分叉。
- **预期差异**：A 组（无干预）因回音室强化，极化指数与极端占比持续攀升；B 组（干预）在第 3 轮后跨群接触率跃升，极化指数明显下降且极端占比大幅回落。

## 6 指标
- **结果指标（极化指标组）**：
  1. `polarization_std`：全体立场的总体标准差（`statistics.pstdev`）；
  2. `n_clusters`：全体立场升序排列后按断口阈值 `0.35` 切分的簇数；
  3. `extreme_ratio`：`|opinion| >= 0.6` 的极端立场占比；
  4. `mean_opinion`：全体立场均值。
- **结构自变量**：`cross_cutting_ratio`（跨阵营连边占网络总边数的比例），用于刻画网络结构的跨群接触程度。
- **每轮采集方式**：在 `PolarizationModel._record_snapshot()` 中于第 0 轮及每轮 `step()` 后统一采集，写入 `history_metrics` 与 `trajectory`。

## 7 可复现与留痕
- **seed 策略**：Mesa 3.x `super().__init__(rng=cfg.seed)` 与 `random.Random(cfg.seed)` 双重固定随机种子；通过自动化断言验证同配置、同 seed 两次运行的 `metrics_by_round` 与 `trajectory` 100% 逐项一致。
- **落盘字段**：完整保存为 `runs/run_*.json`，包含 `config`（全部实验参数）、`cost`（`backend/llm_calls/estimated_cny`）、`edges_final`（终态连边）、`metrics_by_round`（逐轮五项指标与干预状态）、`trajectory`（逐轮每个 Agent 的 `id/camp/persona/opinion/reason`），同时导出 `runs/summary_ab.csv` 汇总表。

## 8 实现路线与计划
- **选定路线**：**路线 A（必做）+ 路线 B（Streamlit 配置台）**。
- **目录结构**：
  - `DESIGN.md`：本设计文档；
  - `src/metrics.py`：极化五件套与结构指标纯函数；
  - `src/world.py`：Mesa 3.x `PolarizationModel`、`OpinionAgent`、网络构建与落盘逻辑；
  - `src/run_experiments.py`：一键运行基线、A/B 干预、拓扑对照与同 seed 复现断言；
  - `src/app.py`：Streamlit 交互式配置台 + Plotly 终态网络图 + A/B 极化演化曲线 + Agent 轨迹抽查表；
  - `runs/`：落盘的 `run_baseline.json`、`run_intervention.json`、`run_small_world.json`、`summary_ab.csv`。

## 9 裁决点（HITL）
- **人在哪里判断**：位于**实验控制层**——研究者在 Streamlit 侧栏决定是否勾选「启用跨群桥接与理性评论推送干预」、设定触发轮次与桥接边数，并点击「运行仿真（同 seed A/B 对比）」按钮。
- **与 `design-polarization-sim.md` §4.6 / §10.3 的对照**：Streamlit 侧栏的干预开关与运行按钮在概念上对应 LangGraph 的 `interrupt` 人工裁决点——人类只决定「宏观政策干预何时以何种参数介入世界」，而**绝不介入单个 Agent 的认知层**（否则会破坏仿真的涌现效度，把社会仿真变成人类手工摆拍）。

## 10 已知风险
1. **mock 规则与真实 LLM 行为方向可能相反**：规则模型依赖显式设定的回音强化与跨群拉回系数，而真实 LLM 往往存在中庸偏好（RLHF 导致的趋中倾向），因此 mock 实验用于验证结构机制与工程管线，不能直接替代真实人或真实 LLM 行为效度。
2. **小规模网络边界效应**：$N=20$ 时单条桥接边变化对 `cross_cutting_ratio` 影响显著，扩大规模（如 $N=50$）后需相应按比例调整桥接边数量。
3. **簇数指标对阈值敏感**：`n_clusters` 依赖 `gap_threshold=0.35`，需与 `polarization_std` 和 `extreme_ratio` 配对解读，避免单一指标误判。
