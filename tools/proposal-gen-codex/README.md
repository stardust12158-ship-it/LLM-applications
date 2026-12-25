# W5　从研究空白到开题方案

基于课堂 proposal-gen，将编排职责交给 Codex 主会话，拆出 8 个角色。把主空白、研究目标和候选假设分别交给研究者选择。原配置位于 W4 子项目，发布版改用通用的 gap/ 输入路径。

## 最小试跑

把目录复制到 .agents/skills/proposal-gen-codex/，把 codex-agents 中的 8 个 TOML 复制到研究项目 .codex/agents/。在支持自定义角色的新会话核对可用性。准备上一步的 gap/20-gaps.md 和 gap/30-verification.md。

> 使用 proposal-gen-codex，先按证据强弱展示已核验的候选。只进行第一轮主空白选择，分别解释可推进和暂缓的理由，等我裁决。

预期第一轮得到证据分档和待选问题。继续运行后，检查 proposal/40-questions.md、50-hypotheses.md、60-overview.md 及裁决记录。不要让模型代替研究者填写需本人完成的文字。

本地案例从 C-08 出发，先将政策特征构建、企业数据匹配和研究主问题分开。若测度还不确定，优先核实数据，避免让评比分数替代可行性判断。

[返回工具目录](../../README.md) · [查看完整研究流程](../../docs/workflow.md)
