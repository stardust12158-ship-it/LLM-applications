"""通过知网可见页面检索论文，并按需验证下载的 PDF。"""

import argparse
import csv
import json
import os
import re
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import Error, sync_playwright
from pypdf import PdfReader
from pypdf.errors import PdfReadError

ENTRY = "https://kns.cnki.net/kns8s/search"
SEARCH = "#txt_search, input.search-input"
SUBMIT = "input.search-btn, button.search-btn"
ROWS = ".result-table-list tbody tr"
TITLE = "td.name a.fz14, td.name a[href]"
NEXT = "a#PageNext, a.next, a[title='下一页']"
HEADING = ".wx-tit h1, h1"
ABSTRACT = "#ChDivSummary, #EnglishDivSummary, .abstract-text"
PDF = re.compile(r"^(?:\s*PDF\s*下载\s*|\s*下载\s*PDF\s*)$", re.I)
FIELDS = ("title", "authors", "publication_year", "container_title", "abstract", "doi",
          "detail_url", "query", "source", "retrieved_at")


def visible(locator):
    return next((item for item in locator.all() if item.is_visible()), None)


def site_text(page, selector):
    for item in page.locator(selector).all():
        text = item.inner_text().strip()
        if text:
            return text
    return ""


def metadata(page, name):
    locator = page.locator(f'meta[name="{name}" i]')
    return [value for item in locator.all() if (value := item.get_attribute("content"))]


def year(text):
    match = re.search(r"(?<!\d)(?:19|20)\d{2}(?!\d)", text)
    return match.group() if match else ""


def normalized(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def verify_pdf(path, title):
    # 尾部可附带 XML，由 PDF 解析器定位交叉引用表和页面。
    reader = PdfReader(path, strict=False)
    pages = len(reader.pages)
    if pages < 1:
        raise ValueError("PDF 页数为零")
    expected = normalized(title)
    first_page = normalized(reader.pages[0].extract_text() or "")
    document_title = normalized(getattr(reader.metadata, "title", "") or "")
    return {"pages": pages, "title_verified": bool(expected and (
        expected in first_page or expected == document_title
    ))}


def save_state(directory, state, records):
    with (directory / "my_cnki.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    status = directory / "run.json"
    pending = status.with_suffix(".tmp")
    pending.write_text(json.dumps(dict(state, retrieved=len(records)), ensure_ascii=False, indent=2),
                       encoding="utf-8")
    pending.replace(status)


def challenge(page):
    # 知网页面可能预载不可见的验证码控件。
    for frame in page.frames:
        if frame != page.main_frame:
            try:
                rect = frame.frame_element().bounding_box()
            except Error:
                continue
            if not rect or rect["y"] + rect["height"] <= 0 or rect["width"] < 20:
                continue
        try:
            if frame.locator("body").inner_text(timeout=500).strip().startswith(
                ("访问验证", "安全验证", "请完成验证", "请完成安全验证", "用户登录", "机构登录")
            ):
                return True
            for gate in frame.locator("#tcaptcha_transform_dy, iframe[src*='captcha']").all():
                rect = gate.bounding_box()
                if rect and rect["y"] >= 0 and rect["width"] > 20:
                    return True
        except Error:
            continue
    return bool(re.search(r"(?:login|captcha|verify)", page.url, re.I))


def await_page(page, ready, label, manual_wait, progress):
    deadline = time.monotonic() + 10
    waiting = False
    while not page.is_closed():
        blocked = challenge(page)
        if not blocked and ready():
            if waiting:
                progress("running", label)
            return
        if not waiting and (blocked or time.monotonic() >= deadline):
            waiting = True
            deadline = time.monotonic() + manual_wait
            progress("waiting_for_user", label)
            page.bring_to_front()
            print(f"请在浏览器检查「{label}」，完成登录、机构访问或验证后脚本会继续。", flush=True)
        elif waiting and time.monotonic() >= deadline:
            break
        page.wait_for_timeout(400)
    raise RuntimeError(f"页面未就绪：{label}")


def result_rows(page, query, retrieved):
    records = []
    for row in page.locator(ROWS).all():
        link = row.locator(TITLE).first
        if not link.count():
            continue
        href = link.evaluate("node => node.href")
        if not href.startswith(("https://", "http://")):
            continue
        records.append(dict(
            title=link.inner_text().strip(), authors="; ".join(row.locator("td.author a").all_inner_texts()),
            publication_year=year(site_text(row, "td.date")), container_title=site_text(row, "td.source a, td.source"),
            abstract="", doi="", detail_url=href, query=query, source="CNKI", retrieved_at=retrieved,
        ))
    return records


def enrich(page, record):
    record["authors"] = "; ".join(metadata(page, "citation_author")) or record["authors"]
    record["publication_year"] = year(" ".join(metadata(page, "citation_publication_date") +
                                               metadata(page, "citation_date"))) or record["publication_year"]
    record["container_title"] = next(iter(metadata(page, "citation_journal_title")), record["container_title"])
    record["abstract"] = site_text(page, ABSTRACT)
    doi = " ".join(metadata(page, "citation_doi")) or site_text(page, "#doi, .doi")
    pattern = r"(10\.\d{4,9}/[^\s<>，；]+)"
    match = (re.search(pattern, doi) if doi else re.search(
        rf"DOI\s*[:：]\s*{pattern}", page.locator("body").inner_text(), re.I
    ))
    record["doi"] = match.group(1).rstrip("。.;；") if match else ""
    record["detail_url"] = page.url


def get_pdf(page, record, directory, manual_wait, progress, downloads):
    downloads.clear()
    button = visible(page.get_by_text(PDF)) or visible(page.get_by_role("button", name=PDF))
    if button:
        try:
            button.click(timeout=5000)
        except Error:
            pass
    deadline = time.monotonic() + (8 if button else 0)
    waiting = False
    while not downloads and not page.is_closed():
        if not waiting and (challenge(page) or time.monotonic() >= deadline):
            waiting = True
            deadline = time.monotonic() + manual_wait
            progress("waiting_for_user", "PDF 下载")
            print("请在知网页面完成机构访问或验证，然后点击 PDF 下载。", flush=True)
        elif waiting and time.monotonic() >= deadline:
            break
        page.wait_for_timeout(400)
    if not downloads:
        return {"status": "no_download", "reason": "未收到浏览器下载事件"}
    path = directory / "cnki_download.pdf"
    downloads[0].save_as(path)
    try:
        result = verify_pdf(path, record["title"])
    except (OSError, PdfReadError, ValueError) as error:
        path.unlink()
        return {"status": "invalid_pdf", "reason": str(error)}
    return dict(result, path=str(path), status="verified" if result["title_verified"] else "title_unverified")


def collect(context, entry, args, directory, state, records):
    downloads = []
    def watch(page):
        page.on("download", lambda download: downloads.append(download))

    for page in context.pages:
        watch(page)
    context.on("page", watch)
    search = context.pages[0] if context.pages else context.new_page()
    detail = context.new_page()
    def progress(status, stage):
        state.update(status=status, stage=stage)
        save_state(directory, state, records)

    search.goto(entry, wait_until="domcontentloaded")
    await_page(search, lambda: visible(search.locator(SEARCH)), "搜索框", args.manual_wait, progress)
    visible(search.locator(SEARCH)).fill(args.query)
    visible(search.locator(SUBMIT)).click()
    page_number = 1
    seen = set()
    while len(records) < args.limit:
        def current():
            return result_rows(search, args.query, state["retrieved_at"])

        def ready():
            rows = current()
            return (rows and rows[0]["detail_url"] not in seen) or visible(
                search.get_by_text(re.compile(r"^(未找到相关文献|无符合条件的记录|没有找到符合条件的文献)"))
            )

        await_page(search, ready, f"第 {page_number} 页结果", args.manual_wait, progress)
        rows = current()
        if not rows:
            break
        for row in rows:
            if row["detail_url"] in seen:
                continue
            seen.add(row["detail_url"])
            records.append(row)
            save_state(directory, state, records)
            try:
                detail.goto(row["detail_url"], wait_until="domcontentloaded")
                await_page(detail, lambda: normalized(row["title"]) in normalized(site_text(detail, HEADING)),
                           f"详情页 {len(records)}", args.manual_wait, progress)
                enrich(detail, row)
            except (Error, RuntimeError) as error:
                state["detail_errors"].append({"title": row["title"], "reason": str(error)})
            save_state(directory, state, records)
            if len(records) == args.limit:
                break
        if len(records) == args.limit:
            break
        next_page = visible(search.locator(NEXT)) or visible(search.get_by_role("link", name="下一页"))
        if not next_page or not next_page.is_enabled() or next_page.get_attribute("aria-disabled") == "true":
            break
        next_page.click()
        page_number += 1
    if args.download and records:
        target = records[0]
        detail.goto(target["detail_url"], wait_until="domcontentloaded")
        await_page(detail, lambda: normalized(target["title"]) in normalized(site_text(detail, HEADING)),
                   "下载目标详情页", args.manual_wait, progress)
        detail.bring_to_front()
        state["download"] = dict(get_pdf(detail, target, directory, args.manual_wait, progress, downloads),
                                 title=target["title"])


def main():
    parser = argparse.ArgumentParser(description="用可见浏览器检索知网并导出题录")
    parser.add_argument("--query", required=True)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--download", action="store_true", help="尝试下载第一条结果的 PDF")
    parser.add_argument("--output-dir", type=Path, default=Path.cwd() / "cnki-results")
    parser.add_argument("--manual-wait", type=int, default=180, help="等待手动验证或下载的秒数")
    parser.add_argument("--entry-url", default=ENTRY, help="知网入口或学校图书馆提供的入口地址")
    args = parser.parse_args()
    args.query = args.query.strip()
    if not args.query or args.limit < 1 or args.manual_wait < 1:
        parser.error("需要非空检索词、正数条数和正数等待时间")

    now = datetime.now(timezone.utc)
    directory = args.output_dir.resolve() / now.strftime("%Y%m%dT%H%M%S%fZ")
    directory.mkdir(parents=True)
    state = dict(query=args.query, requested=args.limit, source="CNKI", retrieved_at=now.isoformat(),
                 download_requested=args.download, detail_errors=[], status="running")
    records = []
    save_state(directory, state, records)
    print(f"输出目录：{directory}", flush=True)
    profile = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "my-paper-search" / "cnki-profile"
    try:
        with sync_playwright() as playwright:
            context = playwright.chromium.launch_persistent_context(
                profile, channel="chrome", headless=False, accept_downloads=True)
            try:
                collect(context, args.entry_url, args, directory, state, records)
            finally:
                context.close()
        download = state.get("download", {}).get("status")
        state["status"] = "partial" if (state["detail_errors"] or (
            args.download and download != "verified"
        )) else "completed"
        state["stage"] = "finished"
    except (Error, OSError, RuntimeError, KeyboardInterrupt) as error:
        state.update(status="partial" if records else "failed", error=str(error) or "用户中断")
    finally:
        save_state(directory, state, records)
        print(f"{state['status']}，已保存 {len(records)} 条。", flush=True)
    return 0 if state["status"] == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
