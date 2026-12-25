# 库内检索与核验

以下示例从仓库根目录执行，如已安装为项目技能，按实际位置调整脚本路径。用户已给作者、年份、期刊、题名或 DOI 时优先 lookup，多条件做大小写不敏感的同时包含匹配，返回后核对字段。没有输出时减少条件重试。已知键用 locate。

~~~powershell
$env:PYTHONIOENCODING='utf-8'
$py = '.\.venv-zotero-mcp\Scripts\python.exe'
$rr = 'tools/research-reference/scripts/reference.py'
& $py $rr lookup 'Sewerin' '2019' 'balance'
& $py $rr notes --key N5VFS7MW
& $py $rr notes --text '政策组合'
& $py $rr search --pair '河北农村煤改气与供暖公平' 'rural heating coal to gas Hebei energy injustice'
& $py $rr locate N5VFS7MW 'Simpson' 'balance'
~~~

## 区分检索来源

- search 返回 zotero_chroma 和文献候选。其段落索引可能只收录开头，不能据此断定正文没有提及某方法。

## 复核步骤

1. 模糊问题由助手改写为英文短语，与中文同时传入。保留地点和样本，避免预设方向。可重复 --pair 批量查不同表达。脚本从本机 Zotero MCP 配置获取模型和索引路径，在临时副本上离线检索。文献和片段各取前 50，按父条目去重，排除不在本地个人库的记录。中英文按 1 比 4 融合倒数名次。候选前五条逐一核对，第一名未必正确。向量库不一定覆盖新增条目，必要时用 lookup 补查。
2. 元数据及附件取自 ZOTERO_STORAGE 的上级目录内 zotero.sqlite，默认 用户主目录下的 Zotero/storage。lookup 覆盖有作者或本地存储型 PDF 的条目。只用仍在个人库且未进回收站的条目。若本地数据库被锁或路径不可访问，说明原因，不能报作零命中。
3. notes 只读查询 Zotero 笔记、批注摘录和评论。--key 指定文献条目键，--text 在库内阅读记录中做短语匹配。用返回的 key 回查题录。独立笔记没有父条目，不能自动归给某篇论文。page 是批注页标签，不一定等于 PDF 页序。没有文字结果时说明未匹配，不推断没有图片或手绘批注。用原始 PDF 核实引用，不把个人评论当作作者原话。
4. locate 按不同短语命中数返回每个附件最多五页，优先截取第一个命中的短语附近。区分附录和正文、PDF 页序和印刷页码。若片段不足，用 pypdf 查整页和相邻页。复杂公式、表格、乱码须核对版面，无法核对则注明。索引可能仅覆盖首页，OCR 缺失也会漏检。关联文件、缺失附件或只读笔记可用本地读取技能复查。
5. 找依据时区分直接、间接、条件和反向证据。核引用时区分直接支持、部分支持、不支持与无法核验。假设、讨论、二手转述和研究结果分开。不支持需指出不符之处，缺材料仅记无法核验。无反例命中不等于不存在。
