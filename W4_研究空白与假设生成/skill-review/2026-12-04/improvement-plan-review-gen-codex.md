# review-gen-codex 改进计划

## High Priority Improvements

### 1. review/SKILL.md 第 39 行

原文

```text
只有当前清单获 Reviewer 判定通过，才委派 Writer 起草。
```

改为

```text
只有当前小节、获准池版本和证据清单都与通过记录相符，才委派 Writer 起草。
```

### 2. review/SKILL.md 第 41 行

原文

```text
3. **G4 写后核查。** Reviewer 对当版稿件逐条核查题名和 Key、原文支撑、与证据卡的一致性。把原文缺失、论点超出证据等异常交用户裁决，尤其关注因果、数值与争议性结论。需要新增或替换支撑文献的返修，先对新证据做 G3，再复查修改后的引用。
```

改为

```text
3. **G4 写后核查。** 将当版草稿和引用账本交 Reviewer，逐条核查题名与 Key、原文支撑及证据卡一致性。只有同版 G4 通过且节评达标的稿件才交 Editor。问题能通过收窄或删除论点解决时，交 Writer 返修并复查；原文缺失或实质分歧仍未解决时，请用户裁决。需要补换证据时先做 G3，再复查受影响的引用。分数与引用核验结论分别记录。
```

### 3. review/SKILL.md 第 30 行

原文

```text
- **G-终审**：展示稿件版本、四维评分、未决问题及引用核验状态，等用户确认后才归档定稿。
```

改为

```text
- **G-终审**：展示稿件版本、四维评分、未决问题及引用核验状态。润色改动了事实、证据或适用边界时，先退回 Writer 并复查受影响引用。若审查后再改正文或引用对应关系，重新提交受影响部分及新版供用户确认。通过后将核验过的题名锚点转换为编号并核对对应关系，再归档定稿。
```

### 4. agents/review-gen-reviewer.toml 第 12 行

原文

```text
列明涉事原句、页码或段落、状态及可操作修订。
```

改为

```text
列明涉事原句、页码或段落、状态及可操作修订。按小节与稿件版本返回 G4 结论，使用「通过」「返修」「需用户裁决」。尚有支撑不足或对应错误时给返修或需用户裁决，节级评分另列。
```

### 5. review/references/revision-handoff.md 第 39 行

原文

```text
在当前第四周目录的 PowerShell 中运行以下命令。变量 `$receiptJson` 为 Reviewer 返回的 JSON 文本。
```

改为

```text
在综述项目根目录运行以下 PowerShell 示例。用当前环境的 Python 3.9 或更新版本。若依赖课程自带环境，将 `python` 换成指向课程 `.venv-zotero-mcp` 的解释器路径。`$receiptJson` 为 Reviewer 返回的 JSON 文本，最后两项换成实际范围和版本。
```

### 6. review/references/revision-handoff.md 第 42 行

原文

```text
$receiptJson | ..\.venv-zotero-mcp\Scripts\python.exe
```

改为

```text
$OutputEncoding = [System.Text.Encoding]::UTF8
$receiptJson | python
```
