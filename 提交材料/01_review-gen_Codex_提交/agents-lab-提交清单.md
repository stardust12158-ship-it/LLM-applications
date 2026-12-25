# 第四周第一个实验交付清单

本次交付对应 Week 04 `agents-lab.md`。用第三周的政策组合与低碳转型综述材料，在 Codex 中完成角色调度、G-大纲交互和四项观察。 实验讲义（课程讲义 agents-lab.md）

| 讲义要求 | Codex 版提交材料 |
|---|---|
| 7 个角色，配置和提示词齐全 | 1 个主会话编排 Skill 和 6 个子代理 TOML。每个子角色的 TOML 含角色名、职责说明与完整的 `developer_instructions`。 [角色清单](Codex-综述实验.md#七个角色) |
| 至少一次到 G-大纲的完整试跑交互 | 已完成证据交接、候选大纲、独立评审和归档。用户在 G-大纲选定 A，试跑结束于裁决记录。 [试跑运行记录](review/42-试跑运行记录.md) |
| 四条观察结果 | 模糊指令调度、权限对照、两次预置驳回、同语料单会话对照。 [四项观察笔记](review/43-四项观察笔记.md) |
| 结课作业的 agents 配置 | 随目录保留 [.agents/skills/review-gen-codex](.agents/skills/review-gen-codex/SKILL.md)、[.codex/agents](.codex/agents) 和只读 [Zotero MCP 配置](.codex/config.toml.example)。 |

Codex 主会话加载编排 Skill 并调用六个命名子代理。子代理继承主会话沙箱。课堂要求的权限对照在独立临时草稿上用两种 Codex 沙箱实际测试。真实试跑使用已有证据卡，核验范围见试跑记录。

`gap-hypothesis` 对应第三节的另一个实验。


压缩包保留 Codex 配置需要的隐藏目录。打开 [运行说明](Codex-综述实验.md) 可查看角色及用法。配置为整理时的版本，包含试跑后补充的写作与返修指令。运行记录、笔记和裁决描述的是当时实际发生的 G-大纲试跑。两次连续拒绝是实验中的预置输入。

W3 文献池和进度原档在原综述项目中。随包附有这次使用的五条证据、DOI 与馆藏定位。

补充（2026-12-08）：除 Codex 版实现外，另提供 opencode V2 版 7 个完整角色文件，位于 `.opencode/agents/review-gen/`（orchestrator + researcher、outline-drafter、writer、editor、reviewer、audit-scribe），含配置头（frontmatter）与角色提示词，满足作业清单「`.opencode/agents/review-gen/` 下 7 个完整角色文件」。Codex 版（`.codex/agents` 与 `.agents/skills/review-gen-codex`）保留为实际试跑所用实现。
