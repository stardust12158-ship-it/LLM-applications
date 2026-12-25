# my-paper-search 更新记录

更新日期为 2026-11-26。本轮依次完成初稿审查、改进计划、应用和复评。加权结果由 **90.8（A−）** 提至 **96.9（A）**。

- `SKILL.md` 补写真实触发语句和全文路径入口。全文模式按 ID 或 DOI 选定单篇，再按机构网站允许的环节执行。
- `my_arxiv_search.py` 新增 `--arxiv-id`。实测从 arXiv 下载 `1706.03762v7`，15 页，通过题名核验。
- `my_openalex_search.py` 新增 `--doi`。实测 `10.7717/peerj.4375`，在机构仓储下载到 23 页公开提交稿，通过 DOI 核验。
- `download_open_pdf.py` 复用原有 PDF 核验器，加入 UTC 下载留痕。自动化测试覆盖错误版本、公开位置回退、HTML 响应、核验失败，以及同名文件保护。
- `references/fulltext.md` 补充命令和字段说明。新增 `references/ncpssd.md`，用于用户在官网搜索、登录和下载，后接技能的本地核验。未使用账号做端到端下载。

安装版与第 2 周交付副本同步了这次变更。安装前原文件已在本机临时目录中备份。更多评分依据见 [质量审查](quality-report-my-paper-search.md)。

