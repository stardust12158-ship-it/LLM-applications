import argparse
import csv
import json
import os
import re
from datetime import datetime, timezone
from http.client import HTTPException
from importlib.util import find_spec
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen


from download_open_pdf import download_pdf


API_URL = "https://api.openalex.org/works"


def fetch_json(url):
    request = Request(url)
    key = os.getenv("OPENALEX_API_KEY")
    if key:
        request.add_unredirected_header("Authorization", f"Bearer {key}")
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def download_work(doi, output):
    doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi.strip(), flags=re.I)
    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        raise ValueError("请输入有效的 DOI 或 doi.org 链接")

    fields = "id,doi,title,best_oa_location,locations"
    url = f"{API_URL}/https://doi.org/{quote(doi, safe='/')}?{urlencode({'select': fields})}"
    work = fetch_json(url)
    title = work.get("title") or ""
    work_id = (work.get("id") or "").rsplit("/", 1)[-1]
    if not re.fullmatch(r"W\d+", work_id) or not title:
        raise ValueError("OpenAlex 记录缺少可核验的论文编号或题名")
    output = output or Path(f"openalex-{work_id}.pdf")
    if output.exists():
        raise FileExistsError(f"目标文件已存在：{output}")
    if output.suffix.lower() != ".pdf" or not output.parent.is_dir():
        raise ValueError("请选择已有目录下以 .pdf 结尾的输出文件")

    locations = [work.get("best_oa_location") or {}, *(work.get("locations") or [])]
    tried = set()
    landing_pages = []
    failures = []
    for location in locations:
        if not location.get("is_oa"):
            continue
        landing = location.get("landing_page_url")
        if landing and landing not in landing_pages:
            landing_pages.append(landing)
        pdf_url = location.get("pdf_url")
        if not pdf_url or pdf_url in tried or urlsplit(pdf_url).hostname == "content.openalex.org":
            continue
        tried.add(pdf_url)
        try:
            result = download_pdf(pdf_url, output, doi=doi, title=title)
        except (URLError, ConnectionError, TimeoutError, ValueError, HTTPException) as error:
            failures.append(str(error))
            continue
        return dict(result, source="OpenAlex", title=title, doi=doi,
                    version=location.get("version") or "unknown",
                    landing_page=landing)

    return dict(status="no_verified_pdf", doi=doi, title=title,
                landing_pages=landing_pages, download_errors=failures)


def main():
    parser = argparse.ArgumentParser(description="检索 OpenAlex 题录或按 DOI 下载公开 PDF")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--query", help="检索词")
    mode.add_argument("--doi", help="下载已确认 DOI 对应的开放 PDF")
    parser.add_argument("--output", type=Path, help="PDF 输出路径，适用于 --doi")
    parser.add_argument("--limit", type=int, default=5, help="最多返回条数（1 至 100）")
    args = parser.parse_args()
    if args.output is not None and args.query is not None:
        parser.error("--output 只能与 --doi 一起使用")
    if args.doi is not None:
        if find_spec("pypdf") is None:
            parser.error("下载和核验 PDF 需要 pypdf")
        try:
            result = download_work(args.doi, args.output)
        except (OSError, ValueError, HTTPException) as error:
            parser.exit(1, f"OpenAlex 下载失败：{error}\n")
        print(json.dumps(result, ensure_ascii=True))
        raise SystemExit(0 if result["status"] == "verified" else 1)

    query = args.query.strip()
    if not query or not 1 <= args.limit <= 100:
        parser.error("请输入检索词，并将 --limit 设为 1 至 100")

    fields = ["id", "title", "publication_year", "doi", "cited_by_count"]
    params = urlencode({"search": query, "per_page": args.limit, "select": ",".join(fields)})
    try:
        works = fetch_json(f"{API_URL}?{params}")["results"]
    except HTTPError as error:
        parser.exit(1, f"OpenAlex 请求失败（HTTP {error.code}）。\n")
    except (URLError, OSError, ValueError, KeyError) as error:
        parser.exit(1, f"OpenAlex 检索失败：{error}\n")

    output = Path(__file__).with_name("my_openalex.csv")
    retrieved = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fields + ["query", "source", "retrieved_at"])
        writer.writeheader()
        for work in works:
            row = {field: work.get(field) for field in fields}
            writer.writerow(dict(row, query=query, source="OpenAlex", retrieved_at=retrieved))
    print(f"已将 {len(works)} 条记录写入 {output.resolve()}")


if __name__ == "__main__":
    main()
