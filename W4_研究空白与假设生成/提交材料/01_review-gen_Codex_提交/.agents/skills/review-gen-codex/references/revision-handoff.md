# 返修时保留已确认的裁决

在退回大纲、修改已经审查的小节或从中断处续跑时使用这份规程。沿用已批准范围，并把旧裁决的出处和当前版本一起交给子代理。

1. **整理有效要求。** 让 Scribe 从 `review/memory/decisions.md` 提取会跨轮生效的明确要求，初始化或更新 `review/memory/constraints.json`。旧项目可从原决策日志恢复。已有约束文件时，对照上次同步位置之后的裁决，只更新受影响的条目。查看进度或只列流程时直接读取现有记录。按用户后续明确裁决处理冲突或撤销，将旧条目标记为 `withdrawn`。遇到含义冲突交用户裁决。保持原日志只追加。
2. **交接同一范围的要求。** 标明当前稿件版本、范围、所有适用的有效约束及最新修改要求。保留它们在原裁决中的出处。对大纲使用 `outline`，对具体节使用 `section:<节号>`，对全文审查使用 `final`。适用于每个阶段的要求记为 `all`。按实际影响分别记录各范围。
3. **请独立 Reviewer 核查。** 向 Reviewer 提供可读取的返修版及本轮适用的约束清单。优先给路径、版本与改动位置，无法直接读取时交付足以覆盖各项约束的摘录。逐项对照返修成果，记录 `kept`、`missing` 或 `unverified`。只有找到具体节、段落或可回查位置时标 `kept`。备选建议和未确认意见一并交编排者审阅。
4. **核对回执再交付。** 将 Reviewer 的 JSON 回执写到标准输入并运行 `check_revision.py`。检查失败时用失败项补修或交用户裁决。脚本核对版本、ID 和状态，实际内容是否符合由 Reviewer 和用户判断。

## 约束与回执格式

约束文件示例，`decision` 指向原裁决而非新建理由。适用于每个工作阶段的 `scope` 使用 `all`。

```json
{
  "constraints": [
    {
      "id": "C01",
      "scope": "outline",
      "status": "active",
      "requirement": "保留固定总量和产出挂钩配额的明确对照",
      "decision": "memory/decisions.md#第二轮裁决"
    }
  ]
}
```

Reviewer 回执示例，`version` 使用本次实际收到的返修稿版本。

```json
{
  "version": "V3",
  "checks": [
    {"id": "C01", "status": "kept", "location": "方案 A，第 1 节，比较基准"}
  ]
}
```

在综述项目根目录运行以下 PowerShell 示例。用当前环境的 Python 3.9 或更新版本。若依赖课程自带环境，将 `python` 换成指向课程 `.venv-zotero-mcp` 的解释器路径。`$receiptJson` 为 Reviewer 返回的 JSON 文本，最后两项换成实际范围和版本。

```powershell
$OutputEncoding = [System.Text.Encoding]::UTF8
$receiptJson | python .\.agents\skills\review-gen-codex\scripts\check_revision.py .\review\memory\constraints.json outline V3
```
