import argparse
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


def main():
    parser = argparse.ArgumentParser(description="按关键词检索 Crossref 并导出 CSV")
    parser.add_argument("--query", required=True, help="检索词")
    parser.add_argument("--limit", type=int, default=5, help="返回条数上限（1 至 1000）")
    args = parser.parse_args()
    query = args.query.strip()
    if not query or not 1 <= args.limit <= 1000:
        parser.error("请输入检索词，并将 --limit 设为 1 至 1000")

    params = {"query": query, "rows": args.limit}
    email = os.getenv("CROSSREF_MAILTO", "").strip()
    if email:
        params["mailto"] = email
    try:
        with urlopen(f"https://api.crossref.org/works?{urlencode(params)}", timeout=30) as response:
            items = json.load(response)["message"]["items"]
    except HTTPError as error:
        parser.exit(1, f"Crossref 请求失败（HTTP {error.code}）。\n")
    except (URLError, OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Crossref 检索失败：{error}\n")

    output = Path(__file__).with_name("my_crossref.csv")
    retrieved = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("title", "publication_year", "container_title", "doi", "times_cited",
                         "query", "source", "retrieved_at"))
        for item in items:
            dates = (item.get("published") or {}).get("date-parts") or [[]]
            year = next(iter(dates[0]), "")
            writer.writerow((
                next(iter(item.get("title") or []), ""),
                year,
                next(iter(item.get("container-title") or []), ""),
                item.get("DOI"),
                item.get("is-referenced-by-count"),
                query,
                "Crossref",
                retrieved,
            ))
    print(f"已将 {len(items)} 条记录写入 {output.resolve()}")


if __name__ == "__main__":
    main()
