# review-gen-codex 提升计划

本轮安排三项改动，两个高优先级、一个中优先级。先补裁决交接，再补遗漏校验，最后收紧触发描述。工作量预计 25–40 分钟，预期规程质量从 84.9 分提升到约 95 分。

## High Priority Improvements

### 1. 跨轮保留有效裁决

**File**: SKILL.md:8,12,30；review-gen-audit-scribe.toml:10；新增 references/revision-handoff.md

**Dimension**: Content Organization

**Impact**: +3 points

**Current**：交接时提供用户已确认的范围和版本，收到明确裁决后记录版本、理由和处理决定。后续角色依赖编排者临时汇总。

**Suggested**：把已确认且必须跨轮保留的约束从原裁决提取为带 ID、适用范围和出处的简短清单。返修同时转交既有有效约束和本轮要求。只有实际的新裁决能撤销旧约束。缺少旧版清单时按原日志重建，历史记录保留。

**Reason**：直接修复 V3 遗漏 V2 已加对照条件的问题。

### 2. 阻断缺项和未核实回执

**File**: SKILL.md；新增 scripts/check_revision.py

**Dimension**: Structural Integrity

**Impact**: +3 points

**Current**：规程要求复核相关证据，缺少能指出上一轮约束被漏报的工具。

**Suggested**：让独立 Reviewer 对交接清单的每项 ID 回报状态和实际位置。用标准库脚本检查缺项、完整性、版本不符或未核实状态，失败时保持返修。用基于实际观察的合成 V2/V3 复现一次。

**Reason**：降低仅靠模型语言判断导致的遗漏，保留学术含义由 Reviewer 和用户裁决。

## Medium Priority Improvements

### 3. 细化触发并按需加载细节

**File**: SKILL.md:3,8

**Dimension**: Description Quality

**Impact**: +4 points

**Current**：在 Codex 中启动、续跑或验收第四周 review-gen 多智能体综述实验。

**Suggested**：加入开始、续跑、G-大纲试跑、分节与复核等自然说法，并把返修处理、格式与示例放进按需阅读的参考文档。

**Reason**：避免日常文献检索把主会话拉进多角色综述流程。保持课程入口与现有角色可用。

## Low Priority Improvements

本轮采用现有项目的角色划分和人工闸口。真实的 Zotero 原文 G4 运行留待具体写作任务验收。
