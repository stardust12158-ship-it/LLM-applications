# 个人科研工具清单与复现入口

[首页](../README.md) · [每周要求](weeks.md) · [实测结果](checks.md) · [48 张截图](screenshots.md)

以下为课程工具仓库的分享索引。点击工具名可进入说明和源码。先阅读各自的运行条件，再按仓库根目录执行。示例中 `py -3.12` 可以替换为用户的 Python 3.12 解释器。

| 工具 | 来源与用途 | 角色 | 同学可以复核的内容 |
|---|---|---|---|
| [my-paper-search](../tools/my-paper-search/) | 在课堂三源检索上扩展到七个来源，增加开放 PDF 核验 | 自研改进 · 科研加速 | 记录来源和时间，区分接口总命中与导出条数 |
| [research-reference](../tools/research-reference/) | 自设计的库内文献溯源与方法借鉴 Skill，复用 Zotero 和 ChromaDB | 自研 · 科研加速 | 本地演示区分题录、笔记和摘录，真实案例再回查 PDF |
| [review-gen-codex](../tools/review-gen-codex/) | 将课堂综述分工移植到 Codex，增加修改回执核对 | 自研改进 · 科研加速 | 对比通过和失败两种回执 |
| [mcp-stata 3.3.0](https://github.com/tmonk/mcp-stata) | Thomas Monk 开发的本地 Stata 连接工具，课堂清单外 | 第三方框架 | 从新会话取得样本量并与本地 Stata 对照 |
| [econ-write](https://github.com/hanlulong/econ-writing-skill) | hanlulong 的经济学写作技能，课堂清单外 | 第三方 · 科研加速 | 检查因果措辞是否超出证据范围 |

## 课堂改进与结果

1. **检索**。从各自独立的脚本改为统一的来源选择、题录核验和初筛流程。W2 三源共导出 26 条，另有 100 条 OpenAlex 样本，初筛 51 条拟纳入、38 条拟排除、11 条待定。原始样本和改进后的脚本属于不同阶段，不将两组直接相加。[来源与留痕](../W2_文献检索/检索策略与三源对比.md)
2. **溯源**。从“找到相似的论文”进一步检查“找到的页面是否支持这句话”。运行 `py -3.12 tools/research-reference/scripts/demo.py`，对照 note、excerpt、comment 三个字段。真实论文中，城市能源效率与企业专利的测量单位不同。只有读到变量定义后，才适合判断能否借鉴。[实证页码案例](workflow.md)
3. **复审**。同一份回执用 V3 验收成功，改用 V4 即拒绝。这样能发现上次修改证据被误用于本次交稿的问题。检查器只核对版本和清单，研究者仍需确认论证是否成立。[运行示例](../tools/review-gen-codex/README.md)

## 课堂外工具的最小试跑

### Stata MCP

本机环境为 Stata/MP 18 与 mcp-stata 3.3.0，须自备 Stata 授权。准备 uv，在支持标准输入输出 MCP 的客户端把命令设为 `uvx`，参数为 `--from mcp-stata@3.3.0 mcp-stata`。若无法定位 Stata，在服务的 STATA_PATH 变量填自己的可执行文件路径。重启服务并检查是否列出 stata_run。使用新的独立会话，确保没有未保存的数据。把下列命令交给 stata_run。

~~~stata
sysuse auto, clear
regress price mpg weight
display e(N)
display _b[mpg]
~~~

本次连接测试在创建独立会话时超时，未取得回归输出。以下为复现时的检查标准。先检查是否有 74 条观测，再在同一设定下核对 mpg 系数。若客户端重启了 Stata，需要重跑载入数据和回归两步。这个示例用来检查工具连接与估计结果的传递。W6 的 Card 估计另由 StatsPAI 和 Python 完成。

### econ-write

使用本地 2026 年 9 月留存的 Skill 文件，未记录上游提交号。下载上表的项目，找到包含 SKILL.md 的目录，放入项目的 .agents/skills/econ-write/，从新会话确认技能可用。可用这句提示测试：

> 用 econ-write 审阅这句话。我只有横截面相关性证据，原稿写“政策提高了企业专利产出”。请指出超出证据的动词，保留研究对象与结果变量，不新增系数或引用。

检查输出是否将因果判断收窄为相关关系。日常论文写作中，全文生成和润色由 Gemini 4 Neon 完成，econ-write 用于检查结构和措辞。示例不代表对未经复核的生成文本作学术背书。

## 公开档案说明

- 七周目录保留课堂记录的结构。个人标识、部分路径与服务请求编号已匿名化，模型内部推理字段已隐去。保留实验提示、最终回答、次数、统计结果和脚本。历史哈希针对当时原件，公开文件以[本版清单](originals.sha256)为准。部分历史路径、Zotero 本地跳转和会话编号仅作过程记录。运行时优先采用 tools 下的独立说明。
- W3 数据库仅包含五条讲义示例及两套向量，个人 Zotero 数据库和全文索引不在包内。W4 附件 Chen 与 Zhang（2026），*Research on the Impact of the "Dual Pilot" Policy on Corporate Green Technological Innovation: A Quasi-Natural Experiment Based on Low-Carbon City Pilots and Intellectual Property Demonstration Initiatives*，© 2026 Frontiers in Humanities and Social Sciences。[出版页](https://fhssjournal.org/index.php/ojs/article/view/528) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。PDF 原文未改，仅用于非商业课程学习。其他课堂材料和软件按各自原有条款使用。
- 本清单与示例整理使用 Codex 辅助。这里展示工具和验证记录，超星提交的实名 PDF 另行准备。
