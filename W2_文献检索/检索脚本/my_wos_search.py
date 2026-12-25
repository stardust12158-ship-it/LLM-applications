import argparse
import csv
import json
import os
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

API_URL = "https://api.clarivate.com/apis/wos-starter/v1/documents"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # 重定向视为错误，确保一次查询只向指定端点发出一次请求。
        return None


def main():
    parser = argparse.ArgumentParser(description="检索 Web of Science 并导出 CSV")
    parser.add_argument("--query", required=True, help="以空格分隔的检索词")
    parser.add_argument("--from-year", type=int, help="起始发表年份")
    args = parser.parse_args()
    words = args.query.split()
    if not words or any('"' in word or "\\" in word for word in words):
        parser.error("--query 须提供裸词，不能包含双引号或反斜杠")

    query = " AND ".join(f'TS=("{word}")' for word in words)
    current_year = date.today().year
    if args.from_year is not None:
        if not 1000 <= args.from_year <= current_year:
            parser.error(f"--from-year 必须介于 1000 和 {current_year} 之间")
        query += f" AND PY={args.from_year}-{current_year}"

    api_key = os.environ.get("WOS_API_KEY", "").strip()
    if not api_key:
        parser.error("请先设置 WOS_API_KEY 环境变量")

    opener = build_opener(NoRedirect())
    rows = []
    try:
        params = urlencode({"q": query, "db": "WOS", "limit": 1, "page": 1, "sortField": "RS+D"})
        request = Request(f"{API_URL}?{params}", headers={"X-ApiKey": api_key})
        with opener.open(request, timeout=30) as response:
            data = json.load(response)
        retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        total_hits = (data.get("metadata") or {}).get("total")
        hits = data.get("hits") or []
        for hit in hits[:1]:
            source = hit.get("source") or {}
            identifiers = hit.get("identifiers") or {}
            cited = next(
                (item.get("count") for item in hit.get("citations") or [] if item.get("db") == "WOS"),
                None,
            )
            rows.append(
                (
                    hit.get("title"),
                    source.get("publishYear"),
                    source.get("sourceTitle"),
                    (identifiers.get("doi") or "").lower(),
                    cited,
                    query,
                    "Web of Science",
                    retrieved_at,
                    total_hits,
                )
            )

        output = Path(__file__).with_name("my_wos.csv")
        with output.open("w", encoding="utf-8-sig", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow((
                "title", "publish_year", "source_title", "doi", "times_cited",
                "query", "source", "retrieved_at", "total_hits",
            ))
            writer.writerows(rows)
    except HTTPError as error:
        parser.exit(1, f"WoS 请求失败（HTTP {error.code}）。\n")
    except (URLError, OSError, ValueError) as error:
        parser.exit(1, f"WoS 检索或 CSV 写入失败：{error}\n")
    print(f"已将 {len(rows)} 条记录写入 {output.resolve()}")
    if total_hits is not None:
        print(f"WoS 命中总数：{total_hits}")


if __name__ == "__main__":
    main()
