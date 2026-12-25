# 获取并核验论文 PDF

## 确认论文与版本

1. 按 DOI、题名、文章链接或文献清单定位论文。按标准化 DOI 去重，缺少 DOI 时综合题名、作者和年份去重。批量时保留清单顺序，按用户指定的版本下载。
2. 用 DOI、出版社页面、Crossref 或 OpenAlex 核对题录。只有关键词时，按 [技能入口](../SKILL.md) 的来源规则先检索。核对开放获取链接的落地页和版本。
3. 优先找可访问的正式发表版，再查机构仓储、学科仓储和作者公开稿。记录正式发表版、接受稿、预印本或版本待确认。对于需要订阅的论文，使用用户已有的授权访问，或查找公开副本。

## 按编号下载公开 PDF

在技能目录中用装有 `pypdf` 的 Python 运行。只有关键词时，先检索并确认目标论文，再用对应编号下载单篇。

```powershell
python scripts/my_arxiv_search.py --arxiv-id 1706.03762v7 --output "arxiv-example.pdf"
python scripts/my_openalex_search.py --doi 10.7717/peerj.4375 --output "openalex-example.pdf"
```

- arXiv 用官方条目提供的 PDF 链接，报告实际下载的 arXiv 编号及版本。
- OpenAlex 先检查 `best_oa_location`，再尝试 `locations` 中其他开放 PDF 直链。下载来自期刊或仓储，使用公开链接。没有可核验 PDF 时返回开放落地页与下载失败原因。
- 两条命令先验证 PDF 和论文身份再保存，并报告文件、来源、下载链接、UTC 下载时间、版本和页数。输出目录须已存在。若当前 Python 缺少 `pypdf`，可改用课程已配置的 Windows 知网环境 `%LOCALAPPDATA%/my-paper-search/cnki-venv/Scripts/python.exe`。
- 接口参数和开放字段见 [arXiv API 手册](https://info.arxiv.org/help/api/user-manual.html) 与 [OpenAlex 单条记录接口](https://help.openalex.org/api/get-single-entities/) · [OpenAlex 开放位置说明](https://help.openalex.org/data/works/open-access/)。

## 下载实际文件

1. 用已核实的公开 PDF 链接直接下载。若返回 HTML 或需要页面触发下载，打开落地页，使用可见的 PDF 链接、下载按钮或浏览器 PDF 阅读器的保存功能。等待下载完成，并确认本地文件可读。
2. 知网使用 [知网检索与 PDF 下载](cnki.md) 的 `--download` 流程。脚本会尝试下载第一条结果。处理清单时逐篇用完整题名检索，并复核首条题录和文件。遇到机构登录或验证码，等待用户完成验证，或查找其他合法来源。
3. 遇到验证页、下载失效、补充材料或全文不可访问时，尝试下一可核实来源。记录无法取得的论文及原因，继续处理清单中剩余论文。

## 核验和交付

1. 用 [verify_paper.py](../scripts/verify_paper.py) 读取 PDF、检查页数并核对开头两页的 DOI 或题名。从技能目录运行下面的命令，或使用脚本的绝对路径。使用装有 `pypdf` 的 Python，现有知网专用环境也可运行。

   ```powershell
   python scripts/verify_paper.py "paper.pdf" --doi "10.1016/j.enpol.2024.114465" --title "Detecting energy injustices: Climbing the ladder of hidden morality"
   ```

2. 遇到扫描件、封面页、题名变体或匹配失败时，用 PDF 阅读器、OCR 或 `pdfinfo` 和 `pdftotext` 复核题名、作者、页数和来源。结合文件内容和来源页确认是论文全文。实际文件可读、页数大于零且论文身份确认后，才计入下载成功。
3. 保存到用户指定位置。用作者、年份和短题名命名，必要时加稳定后缀区分同名文件。单篇交付 PDF 和来源。批量交付成功文件和逐篇清单，按需打包 ZIP。清单记录题名、DOI、版本、来源页、文件名、页数、处理状态和失败原因。
