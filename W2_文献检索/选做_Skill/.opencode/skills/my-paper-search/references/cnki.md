# 知网检索与 PDF 下载

进入含有 SKILL.md 的技能目录，在装有 Playwright 和 pypdf 的 Python 环境中运行。用 --output-dir 指定结果保存目录。

```powershell
python scripts/my_cnki_search.py --query "企业创新" --limit 5 --download --output-dir cnki-results
```

新环境需要 Chrome、Playwright 和 pypdf。在运行脚本所用的 Python 环境中执行 `python -m pip install playwright pypdf`。

- `--query` 接受关键词或完整题名，使用知网入口的默认搜索字段。
- `--limit` 指定题录上限。当前页结果不足时，点击界面提供的下一页。
- `--download` 尝试第一条结果的 PDF。省略该参数时仅收集题录。
- `--entry-url` 可传入学校图书馆提供的知网入口。学校入口可能要求在浏览器完成机构登录。
- `--manual-wait` 控制每次等待用户的时长，默认 180 秒。收到提示后在同一个可见 Chrome 窗口完成登录或验证并回到提示所在页面。如果验证后回到了搜索框，重新提交同一检索词。下载步骤若需要机构访问，完成后在目标详情页点击 PDF 下载。脚本会检测页面或下载状态并继续。
- `--output-dir` 指定结果根目录，默认当前目录下的 `cnki-results`。每次运行会创建自己的时间戳子目录。

每次运行生成 UTF-8 BOM 编码的 `my_cnki.csv` 和 `run.json`。CSV 沿用 Crossref 脚本的 `title`、`publication_year`、`container_title`、`doi` 和检索留痕字段，并增加 `authors`、`abstract` 和 `detail_url`。缺失字段留空。详情页读取失败时保留列表题录，原因写入 `run.json`。

收到下载后，通过 pypdf 读取 PDF 页数，并用首页文本或文档题名核对论文标题。可解析但标题未核对成功的文件会以 `title_unverified` 留待人工核验。无法解析的文件记为 `invalid_pdf`，未收到浏览器下载则记为 `no_download`。

证书错误会写入 `run.json` 并结束。请用学校图书馆提供且在浏览器可正常打开的 HTTPS 入口重试。登录状态存放于独立 Chrome 配置目录 `%LOCALAPPDATA%/my-paper-search/cnki-profile`。
