"""Fetch the evidence of an entry again and check it.

    python -m watch.verify RY-01 GX-02   # some entries
    python -m watch.verify               # all of them, a few minutes

Each entry points at two records in Common Crawl: the last copy with the old text, and the first with the new one. The script
downloads exactly these records and looks for the two texts. A copy of a live page cannot be fetched again, so there it reads the page of today.
"""

import csv
import re
import sys
from pathlib import Path

from . import archive
from .collect import curl
from .log import E

ROOT = Path(__file__).resolve().parent.parent


def evidence():
    with (ROOT / "data" / "changes.csv").open(encoding="utf-8") as h:
        return {r["id"]: r for r in csv.DictReader(h)}


def body(row, side):
    if row[f"{side}_crawl"] == "LIVE":
        return archive.text(curl(row[f"{side}_url"]))
    return archive.text(archive.fetch({"filename": row[f"{side}_file"], "offset": row[f"{side}_offset"], "length": row[f"{side}_length"]})[1])


def check(entry, row):
    clean = lambda s: s.replace("\u200d", "").replace("\u200b", "")  # noqa: E731
    old, new = clean(body(row, "old")), clean(body(row, "new"))
    return bool(re.search(entry["old"], old)), bool(re.search(entry["new"], new))


def main(ids):
    rows, bad = evidence(), 0
    for e in E:
        if ids and e["id"] not in ids:
            continue
        r = rows[e["id"]]
        try:
            a, b = check(e, r)
        except Exception as error:
            print(f"{e['id']}  could not be read: {repr(error)[:90]}")
            bad += 1
            continue
        live = r["new_crawl"] == "LIVE"
        if live and not b and len(body(r, "new")) < 300:
            print(f"{e['id']}  old text {r['seen_old']} {'found' if a else 'MISSING'}. The live page gave no answer to the script today.")
            bad += not a
            continue
        note = "" if a and b else "  (the page may have moved on since 25 December)" if a and live else "  CHECK THIS"
        bad += not (a and (b or live))
        print(f"{e['id']}  old text {r['seen_old']} {'found' if a else 'MISSING'}, new text {r['seen_new']} {'found' if b else 'missing'}{note}")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(set(sys.argv[1:])) else 0)
