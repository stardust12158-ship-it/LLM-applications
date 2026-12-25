import argparse
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description="检索 AMiner 论文并导出 CSV")
    parser.add_argument("--query", required=True, help="检索词")
    parser.add_argument("--limit", type=int, choices=range(1, 21), default=5, metavar="1–20")
    parser.add_argument("--page", type=int, choices=range(1, 11), default=1, metavar="1–10")
    args = parser.parse_args()
    query = args.query.strip()
    if not query:
        parser.error("--query 不能为空")
    token = os.getenv("AMINER_API_KEY", "").strip()
    if not token:
        parser.error("请设置 AMINER_API_KEY 为 AMiner 控制台生成的 Token")

    params = urlencode({"query": query, "page": args.page, "size": args.limit})
    request = Request(f"https://datacenter.aminer.cn/gateway/open_platform/api/paper/search?{params}")
    request.add_unredirected_header("Authorization", token)
    try:
        with urlopen(request, timeout=30) as response:
            data = json.load(response)
    except HTTPError as error:
        parser.exit(1, f"AMiner 请求失败（HTTP {error.code}）。\n")
    except (URLError, OSError, ValueError):
        parser.exit(1, "AMiner 请求失败或响应无法解析。\n")
    if data.get("code") != 200 or data.get("success") is False:
        parser.exit(1, f"AMiner 返回错误码 {data.get('code')}。\n")
    papers = data.get("data") or []
    if not isinstance(papers, list):
        parser.exit(1, "AMiner 返回了未预期的结果结构。\n")

    fields = ["id", "title", "title_zh", "year", "venue_name", "first_author", "doi", "n_citation_bucket"]
    retrieved = datetime.now(timezone.utc).isoformat(timespec="seconds")
    output = Path(__file__).with_name("my_aminer.csv")
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fields + ["query", "source", "retrieved_at"])
        writer.writeheader()
        for paper in papers:
            row = {field: paper.get(field) for field in fields}
            writer.writerow(dict(row, query=query, source="AMiner", retrieved_at=retrieved))
    print(f"已将 {len(papers)} 条记录写入 {output.resolve()}")


if __name__ == "__main__":
    main()
