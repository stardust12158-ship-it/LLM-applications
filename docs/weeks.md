# 课程要求与实际产出对照

[回到工具列表](../README.md) · [课程周历](https://haichaozheng.github.io/ai4s-showcase/weekly.html)

课程本地讲义用学期周编号，setup 对应 W1，week 11 至 week 16 依次对应 W2–W7。表中“留存”对应各周原件。另见[截图索引](screenshots.md)和独立的工具目录。

| 周次与讲义 | 作业要验证的内容 | 实际留存与可复用经验 |
|---|---|---|
| W1 · setup | 验收 Python、编辑器和 OpenCode，运行评论统计，尝试词典打分与项目约定 | 有环境截图和关键词脚本。重新运行 124,126 条评论，“涨停”命中 6,604 条，2015 年最多。当前脚本统计含词评论，不输出每日情绪分。 |
| W2 · opencode-search、skill | 三源脚本、来源与时间可追溯的 CSV、至少 20 篇不同论文、对比与初筛，迭代检索 Skill | 主题为大语言模型方法与评测。arXiv、Scholar、WoS 规范题名去重后为 26 篇，OpenAlex 另有 100 条原始题录。扩展为七个来源，保留 PDF 核验与知网模拟测试。 |
| W3 · RAG、Zotero、review-gen | 语义与字面对照、只读文献访问、综述 Skill、阶段决策及终稿 | 综述转向政策组合与低碳转型。候选、证据卡、概念矩阵和终稿分开保存。V1.7 进度记录为 88 处引用对应 59 项参考文献，不能把引用次数当篇数。 |
| W4 · agents、gap-hypothesis | 综述 7 个角色、到大纲的试跑及四项观察，空白分析 8 个角色、两次裁决与反证 | 有 Codex 编排和 6 个综述角色，OpenCode 有 1 主 7 子配置。保留独立复审和修改回执。个人空白 Skill 聚焦识别链，后续假设交给 W5。 |
| W5 · proposal-gen | 问题与目标卡、假设排序和修改记录、研究概述，研究问题正文由本人完成 | 角色文件历史上保存在 W4 项目。W5 有 20、30 号证据与核验材料，以及 40、50、60 号开题材料。选定 C-08，关注新颖性、互补性、连贯性与高耗能企业能源创新。 |
| W6 · statspai | MCP 注册、Card 复核、审计链路、个人数据识别与方法建议 | 已留存对话、审计和回归表。个人入口测试用 180 家模拟企业、12 年数据。模拟结果不支撑真实企业的因果结论。 |
| W7 · dsh-intro、谢林实验 | 版本和轨迹摘要、独裁者游戏 A/B、E1–E5 及对照解释 | 保留两份本地报告及采样、审计脚本。标准 A 只得到 1 个值，追加 A′ 与 B 必须分列。E5 对齐调度后才可比较两种实现。 |
| W8 · LangGraph、MCP、Subagents、社会仿真 | StateGraph 循环与心智图、只读 Zotero MCP 接入与兜底、Subagents 委派时间线与预算对比、GitHub 工具栈规范、Mesa 3.x + Streamlit 社会仿真设计与 A/B 对比 | 保留全部 5 份作业源码、实验记录、反思题与原始运行日志。Zotero MCP 命中个人清洁能源/绿色信贷文献库（Ma et al., 2023），Subagents 完成 11 步多轮委派至 PASS，社会仿真通过同 seed 复现断言与 A/B 极化对照。 |

## 如何选取个人工具清单

建议从实际使用过的工具中选取。可重点介绍 [my-paper-search](../tools/my-paper-search/)、[research-reference](../tools/research-reference/)、[review-gen-codex](../tools/review-gen-codex/) 以及 W8 的 LangGraph 智能体与社会仿真实验。每项均有独立说明。引用课堂改编版时说明保留和修改的部分。个人使用体验需要本人复核和补充。
