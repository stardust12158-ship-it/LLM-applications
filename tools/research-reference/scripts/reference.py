"""Local Zotero retrieval. Run from the course project with its Zotero Python."""
import argparse
import html
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8")
CONFIG = Path.home() / ".config/zotero-mcp/config.json"
STORAGE = Path(os.getenv("ZOTERO_STORAGE", Path.home() / "Zotero" / "storage"))


def config():
    return json.loads(CONFIG.read_text(encoding="utf-8-sig"))["semantic_search"]


def source():
    return Path(config()["persist_directory"]).expanduser()


def read_db():
    return sqlite3.connect((source() / "chroma.sqlite3").resolve().as_uri() + "?mode=ro", uri=True)


def library():
    path = (STORAGE.parent / "zotero.sqlite").resolve()
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        rows = db.execute("""SELECT i.key, f.fieldName, v.value
            FROM items i JOIN libraries l USING(libraryID)
            JOIN itemData d USING(itemID) JOIN fields f USING(fieldID)
            JOIN itemDataValues v USING(valueID)
            WHERE l.type='user' AND i.itemID NOT IN (SELECT itemID FROM deletedItems)
            AND f.fieldName IN ('title','date','publicationTitle','DOI')""")
        items = {}
        for key, field, value in rows:
            items.setdefault(key, {"key":key, "authors":[], "pdf":{}})[field] = value
        for key, first, last in db.execute("""SELECT i.key,c.firstName,c.lastName FROM items i
            JOIN itemCreators ic USING(itemID) JOIN creators c USING(creatorID)
            JOIN creatorTypes t USING(creatorTypeID) WHERE t.creatorType='author' ORDER BY ic.orderIndex"""):
            if key in items:
                items[key]["authors"].append(f"{first} {last}".strip())
        for key, att, path in db.execute("""SELECT p.key, i.key, a.path FROM itemAttachments a
            JOIN items p ON p.itemID=a.parentItemID JOIN items i ON i.itemID=a.itemID
            WHERE a.contentType='application/pdf' AND a.path LIKE 'storage:%'
            AND i.itemID NOT IN (SELECT itemID FROM deletedItems)"""):
            if key in items:
                items[key]["pdf"][att] = Path(path[8:]).name
    return {k:v for k,v in items.items() if v["authors"] or v["pdf"]}


def notes(key, text):
    path = (STORAGE.parent / "zotero.sqlite").resolve()
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        rows = db.execute("""WITH records AS (
            SELECT itemID, parentItemID AS parent, NULL AS attachment,
                   note, NULL AS excerpt, NULL AS comment, NULL AS page
            FROM itemNotes
            UNION ALL
            SELECT n.itemID, a.parentItemID, a.itemID, NULL, n.text, n.comment, n.pageLabel
            FROM itemAnnotations n JOIN itemAttachments a ON n.parentItemID=a.itemID
        )
        SELECT p.key, i.key, r.note, r.excerpt, r.comment, r.page
        FROM records r JOIN items i ON i.itemID=r.itemID
        JOIN libraries l ON l.libraryID=i.libraryID
        LEFT JOIN items p ON p.itemID=r.parent
        WHERE l.type='user' AND (? IS NULL OR p.key=?)
        AND NOT EXISTS (SELECT 1 FROM deletedItems d
                        WHERE d.itemID IN (r.itemID,r.parent,r.attachment))""", (key, key))
        for parent, record, note, excerpt, comment, page in rows:
            if note:
                note = " ".join(html.unescape(re.sub(r"<[^>]*>", " ", note)).split())
            fields = [v for v in (note, excerpt, comment) if v and v.strip()]
            if fields and (not text or any(text.casefold() in v.casefold() for v in fields)):
                print(json.dumps(dict(key=parent, record=record, note=note, excerpt=excerpt,
                                      comment=comment, page=page), ensure_ascii=False))


def search(pairs):
    # Chroma can write on open. Keep all backfills in a disposable local copy.
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "index"
        dest.mkdir()
        with read_db() as db, sqlite3.connect(dest / "chroma.sqlite3") as copy:
            db.backup(copy)
        copy.close()
        db.close()
        for folder in source().iterdir():
            if folder.is_dir() and (folder / "header.bin").exists():
                shutil.copytree(folder, dest / folder.name)
        subprocess.run([sys.executable, str(Path(__file__).resolve()), "_query"],
                       input=json.dumps(pairs).encode(), cwd=tmp, check=True)


def query(pairs):
    os.environ.update(HF_HUB_OFFLINE="1", ANONYMIZED_TELEMETRY="False")
    import chromadb
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(config()["embedding_model"], local_files_only=True)
    vectors = model.encode([q for pair in pairs for q in pair], show_progress_bar=False).tolist()
    client = chromadb.PersistentClient(path="index")
    results = []
    for name in ("zotero_library", "zotero_library_passages"):
        col = client.get_collection(name, embedding_function=None)
        results.append(col.query(query_embeddings=vectors, n_results=min(50, col.count()),
                                 include=["metadatas"]))
    items = library()
    for i, (zh, en) in enumerate(pairs):
        hits = {}
        for layer, result in enumerate(results):
            for lang, weight in enumerate((0.25, 1.0)):
                seen = set()
                for m in result["metadatas"][2*i + lang]:
                    key = m.get("parent_item_key") or m["item_key"]
                    if key in seen or key not in items:
                        continue
                    seen.add(key)
                    entry = hits.setdefault(key, dict(key=key, title=items[key].get("title"), doi=items[key].get("DOI"),
                                                      ranks={}, score=0))
                    label = ("paper", "passage")[layer] + ("_zh", "_en")[lang]
                    entry["ranks"][label] = len(seen)
                    entry["score"] += weight / (10 + len(seen))
        top = sorted(hits.values(), key=lambda h: -h["score"])[:5]
        for hit in top:
            del hit["score"]
        print(json.dumps(dict(index="zotero_chroma", question=zh, english=en, candidates=top),
                         ensure_ascii=False))


def locate(key, terms):
    from pypdf import PdfReader
    meta = library().get(key)
    if not meta:
        raise SystemExit("Item not found in personal Zotero: " + key)
    print(json.dumps(meta, ensure_ascii=False))
    terms = list(dict.fromkeys(s.lower() for s in terms if s.strip()))
    found = False
    for att, filename in meta["pdf"].items():
        pdf = STORAGE / att / filename
        if pdf.is_file():
            found = True
            print(pdf)
            matches = []
            for page, obj in enumerate(PdfReader(pdf).pages, 1):
                text = " ".join((obj.extract_text() or "").split())
                text = re.sub(r"(?<=[a-z])- (?=[a-z])", "", text)
                low = text.lower()
                positions = [low.index(t) for t in terms if t in low]
                if positions:
                    start = positions[0]
                    matches.append((len(positions), page, text[max(0,start-100):start+450]))
            if not matches:
                print("No text match. Check OCR, terms and attachment.")
            for count, page, snippet in sorted(matches, key=lambda x: -x[0])[:5]:
                print(f"PDF p.{page} [{count}/{len(terms)}] zotero://open-pdf/library/items/{att}?page={page}\n{snippet}")
    if not found:
        raise SystemExit("No local PDF found. Check Zotero attachments and ZOTERO_STORAGE.")


if __name__ == "__main__":
    if sys.argv[1:] == ["_query"]:
        query(json.load(sys.stdin))
    else:
        parser = argparse.ArgumentParser()
        modes = parser.add_subparsers(required=True)
        modes.add_parser("search").add_argument("--pair", nargs=2, action="append", required=True)
        modes.add_parser("lookup").add_argument("filters", nargs="+")
        selector = modes.add_parser("notes").add_mutually_exclusive_group(required=True)
        selector.add_argument("--key")
        selector.add_argument("--text")
        pdf = modes.add_parser("locate")
        pdf.add_argument("key")
        pdf.add_argument("terms", nargs="+")
        args = parser.parse_args()
        if hasattr(args, "text"):
            notes(args.key, args.text)
        elif hasattr(args, "pair"):
            search(args.pair)
        elif hasattr(args, "filters"):
            for item in library().values():
                fields = " ".join(str(v) for k,v in item.items() if k != "pdf").casefold()
                if all(t.casefold() in fields for t in args.filters):
                    print(json.dumps(item, ensure_ascii=False))
        else:
            locate(args.key, args.terms)
