# W4　分工综述与返修校验

课堂多角色综述的 Codex 移植。主会话编排，6 个角色负责研究、大纲、写作、编辑、评审和记录。新增版本、范围和修改要求 ID 的机械核对，防止多轮返修丢失早期裁决。

## 离线复核

从仓库根目录运行，无第三方依赖。

~~~powershell
$base = 'tools/review-gen-codex'
Get-Content -Raw -Encoding utf8 "$base/references/receipt.json" | py -3.12 "$base/scripts/check_revision.py" "$base/references/constraints.json" outline V3
~~~

输出 `Revision receipt passed: outline / V3`。把命令末尾换为 V4，程序应拒绝旧版回执。通过只表示逐项回应和版本匹配，论证本身仍需评审。详见[交接规则](references/revision-handoff.md)。

## 多角色试跑

把本目录复制到研究项目 .agents/skills/review-gen-codex/，另将 codex-agents 中的 6 个 TOML 复制到该项目 .codex/agents/。在支持自定义角色的 Codex 新会话中确认角色可用，缺失时不能声称完成独立复审。

> 用 review-gen-codex，基于我已确认的文献和概念矩阵提出两种大纲，调用独立评审者核对，在 G-大纲停下。

课堂试跑选择了方案 A，记录了模糊指令调度、权限差异、预置驳回和单会话对照。

[返回工具目录](../../README.md) · [查看完整研究流程](../../docs/workflow.md)
