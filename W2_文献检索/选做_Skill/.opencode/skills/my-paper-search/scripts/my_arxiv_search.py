import argparse  # 读取命令行参数
import json
import re
import time  # 在重试前等待
import xml.etree.ElementTree as ET  # 解析 Atom XML
from http.client import HTTPException  # 捕获 HTTP 连接或响应读取异常
from importlib.util import find_spec
from pathlib import Path
from urllib.error import HTTPError  # 区分 HTTP 状态错误和网络故障
from urllib.parse import urlencode, urlsplit  # 编码查询参数
from urllib.request import urlopen  # 发出 HTTP GET 请求

from download_open_pdf import download_pdf

API_URL = "https://export.arxiv.org/api/query"  # 使用官方手册示例中的 HTTPS 地址
ATOM = {"atom": "http://www.w3.org/2005/Atom"}  # 声明 Atom 命名空间


def fetch_papers(query_params):  # 获取 arXiv 返回的原始 XML
    params = urlencode(query_params)
    url = f"{API_URL}?{params}"  # 拼接完整请求地址
    for attempt in range(4):  # 首次请求失败后最多重试 3 次
        try:  # 捕获请求和读取响应时的错误
            with urlopen(url, timeout=30) as response:  # 设置网络操作超时为 30 秒
                return response.read()  # 读取响应并自动关闭连接
        except (OSError, HTTPException) as error:  # 处理网络和 HTTP 错误
            if isinstance(error, HTTPError) and error.code < 500 and error.code != 429:  # 一般客户端错误无需重试
                raise  # 交给入口报告错误
            if attempt == 3:  # 达到重试上限
                raise  # 报告最后一次失败
            time.sleep(3 * 2**attempt)  # 依次等待 3、6、12 秒


def download_preprint(arxiv_id, output):
    pattern = r"(?:\d{4}\.\d{4,5}|[a-z][a-z.-]*/\d{7})(?:v[1-9]\d*)?"
    if not re.fullmatch(pattern, arxiv_id):
        raise ValueError("请输入有效的 arXiv ID，例如 1706.03762v7")

    root = ET.fromstring(fetch_papers({"id_list": arxiv_id, "max_results": 1}))
    entry = root.find("atom:entry", ATOM)
    if entry is None:
        raise ValueError("未找到该 arXiv 论文")
    article_url = entry.findtext("atom:id", "", ATOM).strip()
    versioned_id = article_url.rsplit("/abs/", 1)[-1]
    accepted_ids = versioned_id, re.sub(r"v\d+$", "", versioned_id)
    if arxiv_id not in accepted_ids:
        raise ValueError("arXiv 返回的条目与请求编号不一致")

    link = entry.find("atom:link[@title='pdf']", ATOM)
    title = " ".join(entry.findtext("atom:title", "", ATOM).split())
    pdf_url = link.get("href") if link is not None else None
    if not pdf_url or urlsplit(pdf_url).hostname not in ("arxiv.org", "export.arxiv.org"):
        raise ValueError("arXiv 条目没有可核实的 PDF 链接")
    if not title:
        raise ValueError("arXiv 条目没有可用于核验的题名")

    output = output or Path(f"arxiv-{versioned_id.replace('/', '-')}.pdf")
    result = download_pdf(pdf_url.replace("http://", "https://", 1), output, title=title)
    return dict(result, source="arXiv", title=title, arxiv_id=versioned_id,
                version="preprint", landing_page=article_url)


def main():  # 读取参数、检索论文并展示结果
    parser = argparse.ArgumentParser(description="检索 arXiv 论文或按编号下载公开 PDF")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--query", help="在所有字段中检索的关键词或检索式")
    mode.add_argument("--arxiv-id", help="下载已确认的 arXiv 编号，可指定版本")
    parser.add_argument("--output", type=Path, help="PDF 输出路径，适用于 --arxiv-id")
    args = parser.parse_args()
    if args.output is not None and args.query is not None:
        parser.error("--output 只能与 --arxiv-id 一起使用")
    if args.arxiv_id is not None:
        if find_spec("pypdf") is None:
            parser.error("下载和核验 PDF 需要 pypdf")
        try:
            result = download_preprint(args.arxiv_id.strip(), args.output)
        except (OSError, HTTPException, ValueError, ET.ParseError) as error:
            parser.exit(1, f"arXiv 下载失败：{error}\n")
        print(json.dumps(result, ensure_ascii=True))
        return
    query = args.query.strip()
    if not query:  # 检查去掉空白后是否还有检索词
        parser.error("--query 不能为空")  # 提示参数错误并退出
    try:  # 在入口统一处理请求和解析错误
        root = ET.fromstring(fetch_papers({"search_query": f"all:{query}", "start": 0, "max_results": 5}))  # 将 API 响应解析为 XML 树
    except (OSError, HTTPException, ET.ParseError) as error:  # 捕获网络、HTTP 或 XML 错误
        parser.exit(1, f"检索失败：{error}\n")  # 向标准错误输出原因并返回失败状态
    entries = root.findall("atom:entry", ATOM)  # 找出 Atom 命名空间中的论文条目
    if not entries:  # 判断是否有匹配结果
        print("没有找到匹配的论文。")  # 提示查询结果为空
    for entry in entries[:5]:  # 最多显示 5 条结果
        title = " ".join(entry.findtext("atom:title", "", ATOM).split())  # 合并标题中的换行和连续空白
        year = entry.findtext("atom:published", "", ATOM)[:4]  # 提取首次提交日期的年份
        article_url = entry.findtext("atom:id", "", ATOM).strip()  # 读取论文的 arXiv 地址
        arxiv_id = article_url.split("/abs/", 1)[-1]  # 保留完整编号，包括旧式编号的类别前缀
        print(f"{title} | {year} | {arxiv_id}")  # 每行输出标题、年份和编号


if __name__ == "__main__":  # 仅在直接执行脚本时启动检索
    main()  # 执行命令行入口
