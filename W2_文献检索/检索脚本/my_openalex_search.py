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
    parser = argparse.ArgumentParser(description="按关键词检索 OpenAlex 并导出 CSV")
    parser.add_argument("--query", required=True, help="检索词")
    parser.add_argument("--limit", type=int, default=5, help="最多返回条数（1 至 100）")
    args = parser.parse_args()
    query = args.query.strip()
    if not query or not 1 <= args.limit <= 100:
        parser.error("请输入检索词，并将 --limit 设为 1 至 100")

    fields = ["id", "title", "publication_year", "doi", "cited_by_count"]
    params = urlencode({"search": query, "per_page": args.limit, "select": ",".join(fields)})
    request = Request(f"https://api.openalex.org/works?{params}")
    key = os.getenv("OPENALEX_API_KEY")
    if key:
        request.add_unredirected_header("Authorization", f"Bearer {key}")
    try:
        with urlopen(request, timeout=30) as response:
            data = json.load(response)
            works = data["results"]
    except HTTPError as error:
        parser.exit(1, f"OpenAlex 请求失败（HTTP {error.code}）。\n")
    except (URLError, OSError, ValueError, KeyError) as error:
        parser.exit(1, f"OpenAlex 检索失败：{error}\n")

    output = Path(__file__).with_name("my_openalex.csv")
    retrieved = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fields + ["query", "source", "retrieved_at", "total_hits"])
        writer.writeheader()
        for work in works:
            row = {field: work.get(field) for field in fields}
            writer.writerow(dict(row, query=query, source="OpenAlex", retrieved_at=retrieved, total_hits=data["meta"]["count"]))
    print(f"OpenAlex 命中总数：{data['meta']['count']}")
    print(f"已将 {len(works)} 条记录写入 {output.resolve()}")


if __name__ == "__main__":
    main()
