# 检索与筛选

**Researcher 的检索提示词**  
围绕当前研究问题拆出对象、机制、结果和同义词。用 `zotero_search_items` 分别检索短词或原始题名，默认 `qmode=titleCreatorYear`，要扩大范围时用 `everything`。另用一条描述机制或争议的完整问句调用 `zotero_semantic_search(level="articles")`。保留工具实际报告的降级、截断和返回条数。同一检索词只记一次运行的真实结果，区分返回数和库中总数。发现数量超过返回上限时明确覆盖范围。

按用户指定的库或分类核实成员资格，再合并两路结果。以库与父条目 Key 标识记录，以 DOI 或题名、作者、年份发现疑似重复，预印本与期刊版列明版本。关注漏掉的概念分支，沿核心文章参考文献找前作，用能查证的引用信息找后续研究；只有库内找到条目才列入可批准清单。记录尚未核实的线索及方向。

**Researcher 的筛选提示词**  
先写清纳排标准，再逐项比较。按“题名｜作者｜年份｜库/Key｜关键词命中/语义命中/引文追查｜建议及理由”列示；列出两路独有或共有的例子。另列待定篇目及仍需的证据。请用户对这一版候选清单作 G-纳入裁决。

**工具不可用时**  
项目已在 `opencode.jsonc` 配置本地 Zotero。在 Codex 中优先使用已注册的同名工具；也可在课程项目根目录用 Python 3.12 执行随附的只读调用器。PowerShell 示例：

```powershell
$env:PYTHONUTF8 = '1'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
'{"query":"policy mix","limit":5}' | .\.venv-zotero-mcp\Scripts\python.exe .\.opencode\skills\zotero-review-lab\scripts\zotero_read.py zotero_search_items
```

相同入口接受 `zotero_semantic_search`、`zotero_get_item_metadata`、`zotero_get_item_fulltext`、`zotero_read_pdf_pages`。每次由标准输入传入一个参数对象。仅语义工具不可用时，标注降级，以关键词和已准入 PDF 的定向阅读补足。两路都不可用时说明阻点，接受用户提供的题录/PDF，以明确来源继续；不得虚构命中或自动安装、建索引、写库。
