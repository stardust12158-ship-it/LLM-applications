# W2　多源检索与题录核验

在课堂三源脚本上扩展 OpenAlex、AMiner、Crossref、知网，增加开放 PDF 获取和核对。具体来源、参数和许可边界见 [SKILL.md](SKILL.md)。这里负责发现文献，库内核验另用 [research-reference](../research-reference/)。

## 启动

从仓库根目录运行。Crossref 示例只需 Python 3.12 标准库及联网权限。

~~~powershell
py -3.12 tools/my-paper-search/scripts/my_crossref_search.py --query "energy policy mix innovation" --limit 5
~~~

成功后读取 scripts/my_crossref.csv，检查题名、检索式、来源和检索时间。此命令使用固定输出名，再次运行前先归档上一份结果。下载或核验 PDF 时另装 pypdf。知网脚本需 Playwright 和 Chrome，遵守数据库访问权限。付费源需要各自的环境变量，切勿提交密钥。

## 课堂案例

大语言模型评测练习中，三源规范化标题去重后保留 26 篇。OpenAlex 另导出 100 条用于初筛。两组结果有交集的可能，不能相加作为文献总数。先按 DOI 再按题名核查版本，能避免同一研究被重复计入。

[返回工具目录](../../README.md) · [查看完整研究流程](../../docs/workflow.md)
