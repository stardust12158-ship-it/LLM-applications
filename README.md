# 第六周作业｜StatsPAI 接入 MCP 与 IV 实证分析

> 实验主题：安装计量库 → 注册 MCP 让 opencode 里的 agent 直接调用估计器 → Card (1995) 锚定验证 → 审计链路 → 换成自己的数据。

## 主报告

[lab.md](lab.md)：交付清单、Card 1995 对话记录、审计链路、个人数据入口、检查清单自测答案。

## 交付与过程材料

| 内容 | 文件 |
|---|---|
| MCP 注册成功输出 | [mcp/01-mcp-list.txt](mcp/01-mcp-list.txt) |
| Card 1995 锚定验证对话（MCP 调用记录） | [mcp/02-card1995.json](mcp/02-card1995.json) |
| 审计链路 + Anderson-Rubin（原始对话） | [mcp/03-audit.json](mcp/03-audit.json) |
| from_stata + detect/recommend（原始对话） | [mcp/04-personal.json](mcp/04-personal.json) |
| MCP 工具清单（45 个） | [mcp/tools-list.json](mcp/tools-list.json) |
| 出版级表格（Word / Excel / Markdown） | [outputs/card1995_regtable.docx](outputs/card1995_regtable.docx) · [.xlsx](outputs/card1995_regtable.xlsx) · [.md](outputs/card1995_regtable.md) |
| NumPy 与 linearmodels 独立复算（核对 0.1323） | [outputs/verify-independent.txt](outputs/verify-independent.txt) |
| 复现脚本 | [scripts/](scripts/) |
| 模拟占位面板（仅演示流程） | [data/sim_energy_firms.csv](data/sim_energy_firms.csv) |

## 关键结果（实测，StatsPAI 1.53.0）

- 2SLS：`educ` 系数 **0.1323**（SE 0.0492，95% CI [0.0358, 0.2288]），第一阶段 F **16.72**，N=3,010
- 审计：`weak_instrument` passed、`overid_test` not_applicable、`anderson_rubin_ci` missing → 补算 AR 区间 **[0.0384, 0.2612]**（报告改用 AR 口径）
- 独立核实：NumPy 与 linearmodels 复算 0.132289，与 MCP 结果最大绝对差 1.44e-12

## 环境

- 项目虚拟环境 `.venv-statspai`（Python 3.12.16，`statspai 1.53.0`）
- 已在项目 `opencode.jsonc` 注册 `statspai` MCP（`type: local`，解释器绝对路径 + `-m statspai.agent.mcp_server`）
