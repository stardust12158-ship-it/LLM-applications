# 在 Codex 中运行 review-gen

在 Codex 中以本文件所在的第四周目录为工作目录。在新对话输入 `$review-gen-codex`，加上研究主题、已有材料和本轮停点。可用以下两种指令。

- `$review-gen-codex 列出角色、调用顺序和人工闸口。`
- `$review-gen-codex 用现有综述证据试跑到 G-大纲，等我选大纲。` 若要沿用已有检索结果，请附获准文献池、证据卡和批准记录的路径。接续已有试跑时可说 `$review-gen-codex 按 review/PROGRESS.md 续跑。`

## 七个角色

| 角色 | 在 Codex 中的位置或名称 | 主要交付 |
|---|---|---|
| Orchestrator | [编排 Skill](.agents/skills/review-gen-codex/SKILL.md) | 由主会话发起真实委派、回收报告，在 G-纳入、G-大纲、G-终审停下等裁决。 |
| Researcher | [review_gen_researcher](.codex/agents/review-gen-researcher.toml) | 检索记录、候选池、证据卡。 |
| Outline Drafter | [review_gen_outline_drafter](.codex/agents/review-gen-outline-drafter.toml) | 概念矩阵、备选大纲与取舍。 |
| Writer | [review_gen_writer](.codex/agents/review-gen-writer.toml) | 分节草稿、题名锚点和引用账本。 |
| Editor | [review_gen_editor](.codex/agents/review-gen-editor.toml) | 润色稿和需复核的问题。 |
| Reviewer | [review_gen_reviewer](.codex/agents/review-gen-reviewer.toml) | 大纲独立评审、G3 写前相关性、G4 写后引用三查、节级及终审评分。 |
| Audit Scribe | [review_gen_audit_scribe](.codex/agents/review-gen-audit-scribe.toml) | 初始化工作目录，归档阶段产物，维护进度与裁决记录。 |

候选大纲附 Reviewer 的四维评分再交用户裁决。分节时，Writer 先交检索清单，G3 通过后起草，稿件再交 G4 核查。每节首轮后最多重检两次，仍不足时由用户裁决检索方向。

## Zotero 与文件权限

随附 [Zotero MCP 配置示例](.codex/config.toml.example)。如需实时检索，保存为该项目的 `.codex/config.toml` 并将 `command` 指向本机课程环境的 `zotero-mcp` 可执行文件。它只暴露 7 项检索或读取工具，并关闭 Zotero 写入。实时检索时请打开 Zotero 并启用本地 API。已有证据卡可用作试跑语料，记录来源和原文核验状态。

Researcher、Outline Drafter、Reviewer 的角色配置关闭 Shell。主会话在交接时提供相关文件摘录与位置。Writer 和 Editor 各自写分配到的 `review/drafts/` 文件，Scribe 写进度、记录和归档。这些文件范围通过角色指令约定，硬性文件访问权限由主会话沙箱统一执行。 [Codex 子代理与权限](https://learn.chatgpt.com/docs/agent-configuration/subagents#approvals-and-sandbox-controls)

## 本次试跑

从已有综述的获准池 V1.4 取 E73–E77 五条证据，依次重整证据、独立抽查、拟定两套大纲并留痕。用户在 G-大纲选定 A，试跑结束于裁决记录。 [候选大纲](review/40-outline-试跑.md) · [证据包](review/30-notes/试跑证据包.md) · [进度](review/PROGRESS.md) · [裁决记录](review/memory/decisions.md)

课堂原始流程见 [第四周实验讲义](https://haichaozheng.github.io/ai4s-showcase/materials/week04/agents-lab.md)。
