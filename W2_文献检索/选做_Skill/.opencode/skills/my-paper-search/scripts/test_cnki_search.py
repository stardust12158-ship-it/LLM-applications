"""用本地模拟站点测试 Playwright 的检索和下载流程。"""

import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from pypdf import PdfWriter


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def do_GET(self):
        if self.path == "/paper.pdf":
            writer = PdfWriter()
            writer.add_blank_page(width=100, height=100)
            writer.add_metadata({"/Title": "模拟论文 1"})
            payload = io.BytesIO()
            writer.write(payload)
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", 'attachment; filename="paper.pdf"')
            self.end_headers()
            self.wfile.write(payload.getvalue() + b"\n<cnki><fixture>true</fixture></cnki>")
            return

        if self.path.startswith("/detail/"):
            number = int(self.path.rsplit("/", 1)[-1])
            doi = '<meta name="citation_doi" content="10.1234/fixture">' if number == 1 else ""
            page = f"""
                {doi}<meta name="citation_author" content="作者甲">
                <h1>模拟论文 {number}</h1><div id="ChDivSummary">摘要 {number}</div>
                <a href="/paper.pdf">PDF下载</a>
            """
        elif self.path == "/next":
            page = """
                <h1>安全验证</h1><button onclick="location.href='/page2'">通过</button>
                <script>setTimeout(() => document.querySelector('button').click(), 1800)</script>
            """
        elif self.path.startswith(("/results?", "/page2")):
            second = self.path == "/page2"
            next_link = "" if second else '<a id="PageNext" href="/next">下一页</a>'
            rows = "".join(
                f'<tr><td class="name"><a class="fz14" href="/detail/{i}">模拟论文 {i}</a></td>'
                '<td class="author"><a>表格作者</a></td><td class="source">模拟期刊</td>'
                '<td class="date">日期2026-01-01</td></tr>'
                for i in (range(4, 7) if second else range(1, 4))
            )
            page = f'<table class="result-table-list"><tbody>{rows}</tbody></table>{next_link}'
        else:
            page = """
                <form action="/results"><input name="q" id="txt_search">
                <input class="search-btn" type="submit" value="检索"></form>
            """
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())


def main():
    script = Path(__file__).with_name("my_cnki_search.py")
    with ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server, tempfile.TemporaryDirectory() as directory:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        completed = subprocess.run(
            [sys.executable, str(script), "--query", "企业创新", "--limit", "5", "--download",
             "--entry-url", f"http://127.0.0.1:{server.server_port}/",
             "--manual-wait", "8", "--output-dir", directory],
            check=True, timeout=60, capture_output=True,
            env=dict(os.environ, LOCALAPPDATA=directory, PYTHONIOENCODING="utf-8"),
        )
        assert "完成登录、机构访问或验证后脚本会继续" in completed.stdout.decode()
        run = next(path for path in Path(directory).iterdir() if (path / "run.json").is_file())
        state = json.loads((run / "run.json").read_text(encoding="utf-8"))
        with (run / "my_cnki.csv").open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        assert [row["title"] for row in rows] == [f"模拟论文 {i}" for i in range(1, 6)]
        assert all(row["publication_year"] == "2026" and row["query"] == "企业创新" for row in rows)
        assert rows[0]["authors"] == "作者甲" and rows[4]["abstract"] == "摘要 5"
        assert rows[0]["doi"] == "10.1234/fixture" and not rows[1]["doi"]
        assert state["status"] == "completed" and not state["detail_errors"]
        assert state["download"]["status"] == "verified" and state["download"]["pages"] == 1
        assert (run / "cnki_download.pdf").read_bytes().endswith(b"</cnki>")
        server.shutdown()
    print("本地模拟通过：两页取五条、等待验证后恢复、详情字段、缺失 DOI、PDF XML 尾部、页数和标题。")


if __name__ == "__main__":
    main()
