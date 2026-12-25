"""Download a public PDF and save it only after verifying its identity."""

import shutil
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from verify_paper import verify_pdf


def download_pdf(url, output, *, doi="", title=""):
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError("PDF 链接须使用 HTTP 或 HTTPS")
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"目标文件已存在：{output}")
    if output.suffix.lower() != ".pdf":
        raise ValueError("输出文件名须以 .pdf 结尾")

    with TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / "download.pdf"
        request = Request(url, headers={"Accept": "application/pdf, */*;q=0.5"})
        with urlopen(request, timeout=30) as response:
            header = response.read(1024)
            if not header.lstrip().startswith(b"%PDF-"):
                raise ValueError("来源返回的内容不是 PDF")
            with temporary.open("wb") as file:
                file.write(header)
                shutil.copyfileobj(response, file)
            final_url = response.geturl()

        result = verify_pdf(temporary, doi, title)
        if result["status"] != "verified":
            raise ValueError(f"PDF 核验失败：{result['status']}")

        with output.open("xb") as file:
            try:
                with temporary.open("rb") as verified:
                    shutil.copyfileobj(verified, file)
            except OSError:
                file.close()
                output.unlink()
                raise

    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return dict(result, file=str(output), source_url=final_url, retrieved_at=retrieved_at)
