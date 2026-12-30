# 从文献检索到实证复核｜社科研究 AI 工具集

[课程工具清单与下载](docs/course-tools.md) · [按周看实验与要求](docs/weeks.md) · [跟着研究问题走一遍](docs/workflow.md) · [查看实测记录](docs/checks.md) · [课程材料](https://haichaozheng.github.io/ai4s-showcase/weekly.html)

**如何把城市的能源政策组合与高耗能企业的能源创新联系起来？** 这条研究线索贯穿文献综述、研究空白核验和开题设计。最关键的一步是回到论文的变量表。城市能源效率、企业发明专利和绿色技术创新在不同研究里承担不同角色，引用时不能互换。

仓库包含 10 个工具目录，其中有 6 个 Skill。W1 的评论统计、W2 的检索练习、W6 的 Card 数据与 W7 的仿真各有独立样本。

## 每周作业与截图

按周查看实验报告、脚本与截图。工具的安装方法和运行示例见[科研工具清单](docs/course-tools.md)。

[查看全部截图](docs/screenshots.md) · [逐文件校验清单](docs/originals.sha256)

| 周目录 | 文件数 | 截图数 |
|---|---:|---:|
| [W1_环境验收与脚本](W1_%E7%8E%AF%E5%A2%83%E9%AA%8C%E6%94%B6%E4%B8%8E%E8%84%9A%E6%9C%AC/) | 4 | 4 |
| [W2_文献检索](W2_%E6%96%87%E7%8C%AE%E6%A3%80%E7%B4%A2/) | 37 | 0 |
| [W3_文献综述](W3_%E6%96%87%E7%8C%AE%E7%BB%BC%E8%BF%B0/) | 28 | 12 |
| [W4_研究空白与假设生成](W4_%E7%A0%94%E7%A9%B6%E7%A9%BA%E7%99%BD%E4%B8%8E%E5%81%87%E8%AE%BE%E7%94%9F%E6%88%90/) | 174 | 0 |
| [W5_开题报告与研究设计](W5_%E5%BC%80%E9%A2%98%E6%8A%A5%E5%91%8A%E4%B8%8E%E7%A0%94%E7%A9%B6%E8%AE%BE%E8%AE%A1/) | 13 | 0 |
| [W6_StatsPAI接入与实证分析](W6_StatsPAI%E6%8E%A5%E5%85%A5%E4%B8%8E%E5%AE%9E%E8%AF%81%E5%88%86%E6%9E%90/) | 19 | 0 |
| [W7_dsh上手与谢林隔离模型仿真](W7_dsh%E4%B8%8A%E6%89%8B%E4%B8%8E%E8%B0%A2%E6%9E%97%E9%9A%94%E7%A6%BB%E6%A8%A1%E5%9E%8B%E4%BB%BF%E7%9C%9F/) | 77 | 32 |
| [W8_LangGraph智能体与社会仿真](W8_LangGraph%E6%99%BA%E8%83%BD%E4%BD%93%E4%B8%8E%E7%A4%BE%E4%BC%9A%E4%BB%BF%E7%9C%9F/) | 39 | 0 |

八周实验共 391 个文件，其中包括 48 张截图。

## 先跑一个不需要账号的例子

在仓库根目录使用 PowerShell 和 Python 3.12。已激活虚拟环境时可将 `py -3.12` 换为该环境的解释器。

~~~powershell
py -3.12 tools/research-reference/scripts/demo.py
Get-Content -Raw -Encoding utf8 tools/review-gen-codex/references/receipt.json | py -3.12 tools/review-gen-codex/scripts/check_revision.py tools/review-gen-codex/references/constraints.json outline V3
~~~

第一条命令从临时模拟库取回一条题录、一则笔记和一条带评论的摘录。第二条校验修改要求有没有在同一版本的评审回执中逐项回应。成功时显示 `Revision receipt passed: outline / V3`。两个示例均不接触个人文献库。

## 工具目录

| 阶段 | 工具和运行说明 | 用途与交付给下一步的材料 | 来源与角色 |
|---|---|---|---|
| W1 | [mini-emotion](tools/mini-emotion/) | 统计包含关键词的评论数及峰值年份，核对计数口径 | 课堂脚本实践 · 科研加速 |
| W2 | [my-paper-search](tools/my-paper-search/) | 多源检索、核对题录与开放附件，导出检索 CSV | 课堂检索扩展 · 科研加速 |
| W3 | [rag-demo](tools/rag-demo/) | 比较字面命中和向量近邻，理解误召回 | 课堂实验改编 · 检索基础 |
| 跨周 | [research-reference](tools/research-reference/) | 在个人库找出处、核引用、比较方法，输出页码证据 | 自设计 Skill · 科研加速 |
| W3 | [zotero-review-lab](tools/zotero-review-lab/) | 将筛选、概念矩阵、引用核对和返修整合为可续跑的综述 | 基于课堂流程的个人改编 · 科研加速 |
| W4 | [review-gen-codex](tools/review-gen-codex/) | 让研究、写作和复审分工，检查跨轮返修是否漏项 | 多角色流程移植 · 科研加速 |
| W4 | [gap-hypothesis-lab](tools/gap-hypothesis-lab/) | 用最相近的论文反查候选空白，保存保留理由 | 课堂框架改编 · 科研加速 |
| W5 | [proposal-gen-codex](tools/proposal-gen-codex/) | 从已核验的空白生成问题卡、假设清单与研究概述 | 多角色流程移植 · 科研加速 |
| W6 | [statspai-iv](tools/statspai-iv/) | 经 MCP 估计 IV，独立计算检验结果并模拟企业面板 | 第三方框架上的实验脚本 · 实证复核 |
| W7 | [dsh-experiments](tools/dsh-experiments/) | 独裁者游戏采样、隔离模型对照和轨迹审计 | 实验辅助脚本 · AI 作为研究组成部分 |

## 如何使用 Skill

直接阅读各目录的 README 即可选用单个工具。需要自动发现时，把包含 SKILL.md 的目录复制到自己的研究项目 `.agents/skills/<技能名>/`（Codex）或 `.opencode/skills/<技能名>/`（OpenCode）。两个 Codex 多角色工具另有角色文件，按各自说明安装。不要覆盖同名配置。第三方模型、数据库权限和 MCP 服务各自配置，仓库不附账号或可用密钥。

## 来源与范围

课程主线来自[人工智能大模型应用课程](https://haichaozheng.github.io/ai4s-showcase/intro.html)。OpenCode、Codex、Zotero MCP、StatsPAI、dsh 和课堂插件归各自开发者。个人工作主要包括脚本扩展、多角色移植、证据定位及验证流程。工具开发、文档整理与测试使用了 AI 辅助。tools/ 下使用合成样例和可复用脚本，原始作业保留在各周目录。
