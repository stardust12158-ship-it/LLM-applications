# review-gen-codex 一轮迭代报告

2026-12-02。按 [初始质量审查](quality-report-review-gen-codex.md) 和 [提升计划](improvement-plan-review-gen-codex.md) 更新，主要解决多轮返修过程中前一轮约束丢失的问题。

## 实施记录

| 文件 | 更新 |
|---|---|
| [SKILL.md](../.agents/skills/review-gen-codex/SKILL.md) | 增加五种触发示例和范围说明。返修时按需加载裁决交接规程，使用同版回执校验。 |
| [Audit Scribe](../.codex/agents/review-gen-audit-scribe.toml) | 为已确认且跨轮有效的要求分配稳定 ID，记录范围和出处，按后续明确裁决更新状态。 |
| [裁决交接规程](../.agents/skills/review-gen-codex/references/revision-handoff.md) | 新增约束清单、版本化 Reviewer 回执和运行示例。 |
| [校验脚本](../.agents/skills/review-gen-codex/scripts/check_revision.py) | 新增在本地运行的只读校验，检查回执版本、作用域、重复或遗漏的 ID、待核状态和定位。 |

## 复核结果

| 维度 | 权重 | 迭代前 | 迭代后 | 复核依据 |
|---|---:|---:|---:|---|
| 触发描述 | 25% | 75 | 95 | 五个匹配课程用语的示例，明确区分单篇阅读、单独检索和 gap-hypothesis。 |
| 内容组织 | 30% | 82 | 94 | 主规程聚焦调度，JSON 格式、示例与返修步骤按需加载。 |
| 指令风格 | 20% | 95 | 95 | 维持清晰的动作指令与原有闸口，明确当版证据位置和反馈来源。 |
| 结构完整性 | 25% | 90 | 96 | 可查的原裁决出处、独立回执与脚本，六个角色配置和链接均已核对。 |
| **加权总分** | **100%** | **84.9（B）** | **95.0（A）** | 四维本地复核，分数衡量配置与规程。 |

## 运行验证

- Python 校验通过 12 项检查，覆盖完整回执、漏项、未核实、缺少位置、错版本、重复 ID、已撤销或超出范围的 ID、错误作用域和无效 JSON。
- 两个实际的 Codex Reviewer 子代理分别检查合成 V3 和 V4。V3 报出 C01 固定总量与产出挂钩配额对照缺失，以及 C02 单一政策比较基准缺失。实际回执交给脚本后退出码为 1。V4 恢复两项，四条约束均有定位，脚本退出码为 0。
- 首次子代理试验遇到用量上限，续跑后取得回执并完成上述测试。脚本处理的是回执的完整性和版本。内容是否满足约束取决于 Reviewer 检查及人的裁决。实时 Zotero 和写后 G4 仍待后续单节任务验证。
- 已逐一对比原试跑目录 7 个文件的 SHA-256，均一致。原方案 A 的裁决和完成记录可从 [试跑进度](../review/PROGRESS.md) 回查。

原版文件已备份。 [原版 Skill](backup/before-iteration-2026-12-02/SKILL.md) · [原版 Audit Scribe](backup/before-iteration-2026-12-02/review-gen-audit-scribe.toml)
