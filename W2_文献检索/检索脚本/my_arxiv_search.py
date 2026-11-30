import argparse  # 读取命令行参数
import csv
import time  # 在重试前等待
import xml.etree.ElementTree as ET  # 解析 Atom XML
from datetime import datetime, timezone
from pathlib import Path
from http.client import HTTPException  # 捕获 HTTP 连接或响应读取异常
from urllib.error import HTTPError  # 区分 HTTP 状态错误和网络故障
from urllib.parse import urlencode  # 编码查询参数
from urllib.request import urlopen  # 发出 HTTP GET 请求

API_URL = "https://export.arxiv.org/api/query"  # 使用官方手册示例中的 HTTPS 地址
ATOM = {
    "atom": "http://www.w3.org/2005/Atom",
    "opensearch": "http://a9.com/-/spec/opensearch/1.1/",
}


def fetch_papers(query):  # 获取 arXiv 返回的原始 XML
    params = urlencode({"search_query": f"all:{query}", "start": 0, "max_results": 5})  # 从第 0 条起取前 5 条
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


def main():  # 读取参数、检索论文并展示结果
    parser = argparse.ArgumentParser(description="检索 arXiv 的前 5 条论文")  # 创建命令行解析器
    parser.add_argument("--query", required=True, help="在所有字段中检索的关键词或检索式")  # 要求传入检索词
    parser.add_argument("--csv", type=Path, help="将检索结果与留痕写入新的 CSV 文件")
    args = parser.parse_args()
    query = args.query.strip()
    if not query:  # 检查去掉空白后是否还有检索词
        parser.error("--query 不能为空")  # 提示参数错误并退出
    try:  # 在入口统一处理请求和解析错误
        root = ET.fromstring(fetch_papers(query))  # 将 API 响应解析为 XML 树
    except (OSError, HTTPException, ET.ParseError) as error:  # 捕获网络、HTTP 或 XML 错误
        parser.exit(1, f"检索失败：{error}\n")  # 向标准错误输出原因并返回失败状态
    entries = root.findall("atom:entry", ATOM)  # 找出 Atom 命名空间中的论文条目
    if not entries:  # 判断是否有匹配结果
        print("没有找到匹配的论文。")  # 提示查询结果为空
    rows = []
    for entry in entries[:5]:  # 最多显示 5 条结果
        title = " ".join(entry.findtext("atom:title", "", ATOM).split())  # 合并标题中的换行和连续空白
        year = entry.findtext("atom:published", "", ATOM)[:4]  # 提取首次提交日期的年份
        article_url = entry.findtext("atom:id", "", ATOM).strip()  # 读取论文的 arXiv 地址
        arxiv_id = article_url.split("/abs/", 1)[-1]  # 保留完整编号，包括旧式编号的类别前缀
        abstract = " ".join(entry.findtext("atom:summary", "", ATOM).split())
        print(f"{title} | {year} | {arxiv_id}")
        rows.append((title, year, arxiv_id, abstract))

    if args.csv:
        total = root.findtext("opensearch:totalResults", "", ATOM)
        retrieved = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            with args.csv.open("x", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(("title", "year", "arxiv_id", "abstract", "query", "source", "retrieved_at", "total_hits"))
                writer.writerows((*row, f"all:{query}", "arXiv", retrieved, total) for row in rows)
        except OSError as error:
            parser.exit(1, f"CSV 写入失败：{error}\n")
        print(f"已将 {len(rows)} 条记录写入 {args.csv.resolve()}")


if __name__ == "__main__":  # 仅在直接执行脚本时启动检索
    main()  # 执行命令行入口
