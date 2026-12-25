---
name: my-paper-search
description: 本技能适用于“帮我检索文献”“按 DOI 下载免费 PDF”“下载这个 arXiv 版本”“查这篇论文的 DOI”“核验这份 PDF”等请求。按论文题名、编号或清单核对题录，导出检索结果，获取并核验公开 PDF。来源包括知网、AMiner、Crossref、OpenAlex、arXiv、Google Scholar（SerpAPI）和 Web of Science Starter API。
---

# 论文检索与全文下载

## 按请求执行

- 查找论文或导出题录时，按下方来源规则运行检索。
- 下载或核验 PDF 时，读取[全文下载与核验](references/fulltext.md)。核对目标后，用 arXiv ID 下载指定预印本，用 DOI 查 OpenAlex 开放副本。只有关键词时先列候选，再按用户确认的目标下载。

## 选择检索来源

按用户指定的检索词和来源执行。未指定来源时，找中文论文选知网（CNKI），其他关键词检索默认查 arXiv。

**WoS 查询。** 用户指定 WoS 且终端已配置 `WOS_API_KEY` 时，调用 Starter API 一次，最多返回一条。缺少变量时请用户配置个人密钥。查询失败时报告状态码。

| 来源 | 脚本与参数示例 | 输出 |
| --- | --- | --- |
| 知网（CNKI） | [my_cnki_search.py](scripts/my_cnki_search.py) `--query "企业创新" --limit 5`，按需加 `--download` | 可见 Chrome 检索。生成题录 CSV、运行状态及按需下载的 PDF。见[知网使用说明](references/cnki.md)。 |
| AMiner | [my_aminer_search.py](scripts/my_aminer_search.py) `--query "large language model" --limit 5`，用 `--page 2` 查第二页 | `my_aminer.csv`，使用免费的基础检索，默认 5 条，每页最多 20 条。通过 `AMINER_API_KEY` 提供控制台生成的 Token。被引字段为区间。 |
| Crossref | [my_crossref_search.py](scripts/my_crossref_search.py) `--query "large language model" --limit 5` | `my_crossref.csv`，默认 5 条，单次最多 1000 条。公开接口可直接访问，可用 `CROSSREF_MAILTO` 提供联系邮箱。 |
| OpenAlex | [my_openalex_search.py](scripts/my_openalex_search.py) `--query "large language model" --limit 5` | `my_openalex.csv`，默认 5 条，单页最多 100 条。支持匿名查询，可选环境变量 `OPENALEX_API_KEY`。按 DOI 下载时使用 `--doi`，仅从开放来源站取文件。 |
| arXiv | [my_arxiv_search.py](scripts/my_arxiv_search.py) `--query "large language model"` | 终端输出最多 5 条标题、首次提交年份和 arXiv ID。指定 `--arxiv-id` 可下载该版本的预印本 PDF。 |
| Google Scholar | [my_scholar_search.py](scripts/my_scholar_search.py) `--query "large language model"`，用 `--start 20` 查第二页 | `my_scholar.csv`，每次请求最多 20 条 |
| Web of Science | [my_wos_search.py](scripts/my_wos_search.py) `--query "large language model"`，用 `--from-year 2023` 筛选起始年份 | `my_wos.csv`，最多一条，含检索式、数据库、UTC 检索时间和接口总命中数 |

## 运行并交付

1. 仅在用户明确要求 AMiner、Google Scholar 或 WoS 查询时，检查对应环境变量 `AMINER_API_KEY`、`Serp_API_KEY` 或 `WOS_API_KEY` 是否已配置。缺少时提示配置。将密钥通过进程环境传入，避免输出或写入文件。
2. 用 Python 运行所选脚本。知网脚本需要 Playwright、Chrome 和 pypdf。arXiv、OpenAlex 的 PDF 下载模式和独立核验脚本需要 pypdf。Google Scholar 按用户要求的页数查询，页数未指定时查第一页。知网输出到当前项目的独立运行目录，或通过 `--output-dir` 指定位置。其余 CSV 脚本从临时副本运行，文件会生成在副本旁边。
3. 核对 CSV 表头和记录数。将 CSV 保存到用户指定目录或当前项目，保留已有同名文件，除非用户要求覆盖。报告实际查询、条数和文件路径。arXiv 直接报告终端结果。查询失败时报告错误。
