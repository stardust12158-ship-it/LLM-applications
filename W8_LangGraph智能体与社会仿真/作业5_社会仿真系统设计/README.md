# 作业 5：社会仿真系统设计与最小实现（路线 A + 路线 B）

对应实验文档：`langgraph-sim-app-lab.md` §4（主作业）与 `design-polarization-sim.md`。

## 目录结构
- `DESIGN.md`：按 §4.4 模板填写的完整设计文档（覆盖八要素 + HITL 裁决点 + 风险分析）
- `src/metrics.py`：极化指标五件套与网络跨群连边比例
- `src/world.py`：Mesa 3.x + NetworkX 舆论极化仿真世界与 JSON 落盘
- `src/run_experiments.py`：一键运行基线、A/B 干预、拓扑对照与同 seed 复现断言
- `src/app.py`：Streamlit 交互式配置台（路线 B）
- `runs/`：真实运行落盘的 `run_baseline.json`、`run_intervention.json`、`run_small_world.json`、`summary_ab.csv`
- `实验记录与反思题.md`：运行输出摘要与 §6 全部 6 道反思题答案

## 运行方式

### 1. 运行路线 A 对照实验与复现校验
```powershell
cd W8_LangGraph智能体与社会仿真/作业5_社会仿真系统设计
python src/run_experiments.py
```

### 2. 启动路线 B Streamlit 配置台
```powershell
cd W8_LangGraph智能体与社会仿真/作业5_社会仿真系统设计
streamlit run src/app.py
```

## 验收标准核对（对应 §4.5）
- [x] $N=20 \ge 10$ 个 agent 在网络中运行 $T=8 \ge 3$ 轮，逐轮立场与更新理由均可查
- [x] 改变网络拓扑（`community` vs `small_world`），同 seed=42 对照出现显著差异
- [x] 跨群桥接与理性评论推送干预的 A/B 对比（同 seed=42）跑出明显差异
- [x] 同配置 + 同 seed=42 两次运行结果 100% 逐项一致（已由脚本 `assert` 验证）
- [x] `config` / `trajectory` / `metrics_by_round` / `cost` 完整落盘至 `runs/*.json` 与 `runs/summary_ab.csv`
- [x] 路线 B Streamlit 配置台支持侧栏改参数 → 运行 → Plotly 网络图与 A/B 曲线出图闭环
- [x] `DESIGN.md` 按模板逐项回答全部八要素
