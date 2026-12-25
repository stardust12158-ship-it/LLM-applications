# 跨周自设计工具　文献溯源与方法借鉴

从个人 Zotero 文献库找文献、找依据、核引用、找方法、比方法、借方法。复用 Zotero 的附件关系和 Zotero MCP 生成的 Chroma 索引。中文问题改写由 [Skill](SKILL.md) 指导助手完成，脚本负责本地查找、语义排序和 PDF 定位。

## 不接个人库也能运行

~~~powershell
py -3.12 tools/research-reference/scripts/demo.py
~~~

仅用标准库，在临时目录创建最小模拟数据，返回 EXAMPLE1、笔记 Check the sample. 和第 7 页模拟批注。模拟库运行完即清理。该例验证题录和阅读记录读取，不测试向量召回。

## 换成自己的 Zotero

先确认本地数据库可读。设置 ZOTERO_STORAGE 为实际 storage 文件夹，其上级应有 zotero.sqlite。按下例用自己的标题和返回键。示例以 Windows PowerShell 为准。

~~~powershell
$env:PYTHONUTF8 = '1'
$env:ZOTERO_STORAGE = Join-Path $HOME 'Zotero/storage'
$rr = 'tools/research-reference/scripts/reference.py'
py -3.12 $rr lookup 'policy mix'
py -3.12 $rr notes --text '政策'
py -3.12 -m pip install pypdf
$key = Read-Host '输入 lookup 得到的条目键'
py -3.12 $rr locate $key 'novelty' 'measurement'
~~~

locate 读取本地存储型 PDF。附件未下载、仅有链接或扫描件时可能无法定位。页面序号与印刷页码可能不同。高亮、评论和作者的主张分别核对。

## 已有语义索引时

本地实测环境为 [Zotero MCP](https://github.com/54yyyu/zotero-mcp) 服务包 0.17.3、ChromaDB 1.5.9、sentence-transformers 6.3.0。需要已配置的用户主目录 .config/zotero-mcp/config.json，semantic_search 应有 persist_directory 和 embedding_model，缓存模型必须与建库时一致。需要 zotero_library 和 zotero_library_passages 两个集合。不要把自己的配置上传。

~~~powershell
py -3.12 -m pip install chromadb==1.5.9 sentence-transformers==6.3.0
py -3.12 $rr search --pair '城市政策组合新颖性' 'city policy mix novelty inverse mean policy interdependence'
~~~

结果标记 zotero_chroma。程序对临时副本查询，需预留一份索引的空间。对每篇文献合并中英文、文献级和段落级排名，再核对是否仍在个人库。没有索引时可单独运行 lookup、notes 和 locate。

## 改进依据

旧切片有时只覆盖前两页，导致公式无法召回。改为先找候选，再回到 PDF。四篇正文向量试验属于独立验证，详见[对照结果](../../docs/checks.md)。公开版不带私人向量数据，已去掉依赖该数据的 pilot 命令。

[返回工具目录](../../README.md) · [查看完整研究流程](../../docs/workflow.md)
