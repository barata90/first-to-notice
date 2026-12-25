"""Read archived web pages from Common Crawl with plain range requests.

Common Crawl stores a copy of the public web about every month. The index is a sorted
text file, so a binary search finds a site in about fifteen small reads. No key, no
account, and nobody's website is touched.
"""
import gzip
import json
import re
import time
import urllib.request

AGENT = {"User-Agent": "first-to-notice/1.0"}
BASE = "https://data.commoncrawl.org/"


def _open(req, tries=6):
    for i in range(tries):
        try:
            return urllib.request.urlopen(req, timeout=60)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(1.5 * (i + 1))


def read(path, start, end):
    return _open(urllib.request.Request(BASE + path, headers={**AGENT, "Range": f"bytes={start}-{end}"})).read()


def crawls(since="CC-MAIN-2023-40"):
    html = _open(urllib.request.Request(BASE + "cc-index/collections/index.html", headers=AGENT)).read().decode()
    return [c for c in sorted(set(re.findall(r"CC-MAIN-20\d\d-\d\d", html))) if c >= since]


def index_size(crawl):
    req = urllib.request.Request(BASE + f"cc-index/collections/{crawl}/indexes/cluster.idx", method="HEAD", headers=AGENT)
    return int(_open(req).headers["content-length"])


def _blocks(crawl, prefix, size):
    path = f"cc-index/collections/{crawl}/indexes/cluster.idx"
    lo, hi = 0, size
    while hi - lo > 6000:
        mid = (lo + hi) // 2
        lines = read(path, mid, mid + 3000).split(b"\n")
        key = lines[1].decode("utf8", "replace") if len(lines) > 1 else ""
        lo, hi = (mid, hi) if key < prefix else (lo, mid)
    rows = [r.decode("utf8", "replace").split("\t")
            for r in read(path, max(0, lo - 3000), min(size - 1, hi + 20000)).split(b"\n")[1:-1]]
    for i, row in enumerate(rows):
        following = rows[i + 1][0] if i + 1 < len(rows) else "~"
        if row[0] <= prefix + "~" and following >= prefix:
            yield row


def captures(crawl, prefix, size=None, limit=12):
    """All captures whose sorted key starts with prefix, for example 'my,gxbank)/'."""
    size = size or index_size(crawl)
    for n, row in enumerate(_blocks(crawl, prefix, size)):
        if n >= limit:
            return
        raw = read(f"cc-index/collections/{crawl}/indexes/{row[1]}", int(row[2]), int(row[2]) + int(row[3]) - 1)
        for line in gzip.decompress(raw).decode("utf8", "replace").split("\n"):
            if line.startswith(prefix):
                meta = json.loads(line[line.index("{"):])
                yield {"crawl": crawl, "ts": line.split(" ")[1], **{k: meta.get(k) for k in
                       ("url", "status", "mime", "digest", "length", "offset", "filename")}}


def fetch(capture):
    """The archived page itself: (http headers, body)."""
    start = int(capture["offset"])
    raw = gzip.decompress(read(capture["filename"], start, start + int(capture["length"]) - 1))
    _, http, body = raw.split(b"\r\n\r\n", 2)
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    return http, body


def text(body):
    """Readable text of a page or PDF."""
    if b"%PDF" in body[:1024]:
        import io

        import pypdfium2
        doc = pypdfium2.PdfDocument(io.BytesIO(body))
        return "\n".join(p.get_textpage().get_text_range() for p in doc)
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(body, "lxml")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()
    return "TITLE: " + title + "\n" + re.sub(r"\n{2,}", "\n", soup.get_text("\n", strip=True))
