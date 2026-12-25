import argparse
import csv
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

API_URL = "https://serpapi.com/search.json"


def main():
    api_key = os.environ.get("Serp_API_KEY", "").strip()
    if not api_key:
        print("请先设置 Serp_API_KEY 环境变量。")
        return

    parser = argparse.ArgumentParser(description="检索 Google Scholar 并导出 CSV")
    parser.add_argument("--query", required=True, help="检索词")
    parser.add_argument("--start", type=int, default=0, help="结果偏移量，下一页填 20")
    args = parser.parse_args()
    query = args.query.strip()
    if not query or args.start < 0:
        parser.error("--query 不能为空，--start 必须为非负整数")

    params = urlencode(
        {"engine": "google_scholar", "q": query, "num": 20, "start": args.start, "api_key": api_key}
    )
    try:
        with urlopen(f"{API_URL}?{params}", timeout=30) as response:
            data = json.load(response)
    except HTTPError as error:
        parser.exit(1, f"SerpAPI 请求失败（HTTP {error.code}）。\n")
    except (URLError, OSError, ValueError):
        parser.exit(1, "SerpAPI 请求失败或返回了无法解析的 JSON。\n")
    if data.get("error"):
        message = str(data["error"]).replace(api_key, "[已隐藏]")
        if (data.get("search_information") or {}).get("organic_results_state") != "Fully empty":
            parser.exit(1, f"SerpAPI 返回错误：{message}\n")

    results = data.get("organic_results") or []
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    output = Path(__file__).with_name("my_scholar.csv")
    try:
        with output.open("w", encoding="utf-8-sig", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(("title", "summary", "year", "times_cited", "query", "source", "retrieved_at"))
            for result in results:
                summary = (result.get("publication_info") or {}).get("summary") or ""
                # 常见格式为“作者 - 期刊, 年份 - 来源站点”。
                publication = summary.rsplit(" - ", 1)[0] if summary.count(" - ") >= 2 else summary
                years = re.findall(r"(?<![\w.])(?:1[5-9]|20)\d{2}(?!\w|\.\d)", publication)
                year = years[-1] if years else ""
                cited_by = (result.get("inline_links") or {}).get("cited_by") or {}
                cited = cited_by.get("total") if cited_by.get("cites_id") or cited_by.get("pid") else None
                writer.writerow(
                    (result.get("title"), summary, year, cited, query, "Google Scholar", retrieved_at)
                )
    except OSError as error:
        parser.exit(1, f"CSV 写入失败：{error}\n")
    print(f"已将 {len(results)} 条记录写入 {output.resolve()}")


if __name__ == "__main__":
    main()
