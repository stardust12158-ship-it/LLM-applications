"""Check that a locally downloaded PDF is readable and matches its citation."""

import argparse
import json
import logging
import re
import sys
import unicodedata
from pathlib import Path


def title_key(value):
    normalized = unicodedata.normalize("NFKC", value).casefold()
    return "".join(character for character in normalized if character.isalnum())


def verify_pdf(path, doi, title):
    if not path.is_file():
        return {"status": "file_missing"}

    try:
        with path.open("rb") as candidate:
            if not candidate.read(1024).lstrip().startswith(b"%PDF-"):
                return {"status": "invalid_pdf", "reason": "Missing PDF header"}
    except OSError as error:
        return {"status": "file_unreadable", "reason": str(error)}

    try:
        from pypdf import PdfReader
        from pypdf.errors import PyPdfError
    except ImportError:
        return {"status": "parser_unavailable", "reason": "pypdf is unavailable"}

    try:
        with path.open("rb") as candidate:
            document = PdfReader(candidate)
            page_count = len(document.pages)
            if not page_count:
                return {"status": "invalid_pdf", "reason": "PDF has zero pages"}
            opening = "\n".join(
                document.pages[index].extract_text() or ""
                for index in range(min(2, page_count))
            )
    except (OSError, ValueError, PyPdfError) as error:
        return {"status": "invalid_pdf", "reason": str(error)}

    title_text = title_key(title)
    doi_key = re.sub(
        r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi.strip(), flags=re.I
    )
    # PDF extraction can insert spaces or line breaks between DOI components.
    doi_pattern = r"\s*".join(re.escape(character) for character in doi_key)
    if doi_pattern and re.search(doi_pattern + r"(?![a-z0-9/_-])", opening, flags=re.I):
        return {"status": "verified", "pages": page_count, "matched": "doi"}
    if title_text and title_text in title_key(opening):
        return {"status": "verified", "pages": page_count, "matched": "title"}
    return {"status": "identity_unverified", "pages": page_count}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--doi", default="")
    parser.add_argument("--title", default="")
    args = parser.parse_args()
    if not (args.doi.strip() or title_key(args.title)):
        parser.error("provide a DOI or the article title")

    logging.getLogger("pypdf").setLevel(logging.ERROR)
    result = verify_pdf(args.pdf, args.doi, args.title)
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result["status"] == "verified" else 1


if __name__ == "__main__":
    sys.exit(main())
