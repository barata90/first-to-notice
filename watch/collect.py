"""Fill the cache: archived pages, live pages, release notes, site ranks and official statistics.

    python -m watch.collect            # everything, about 15 minutes the first time
    python -m watch.collect live apps  # only the weekly part, about 3 minutes

The cache holds other people's text, so git ignores it. The repository keeps facts, dates and pointers.
"""
import datetime as dt
import hashlib
import html
import io
import json
import re
import subprocess
import sys
import time
import urllib.parse as U
import urllib.robotparser
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import archive
from .sources import LIVE, PLAYERS, VENDORS, WEB

CACHE = Path(__file__).resolve().parent.parent / "cache"
AGENT = "first-to-notice/1.0 (market research project; github.com/barata90/first-to-notice)"
SKIP = re.compile(r"robots\.txt|sitemap|/blog/|/newsroom/|/articles?|\.(png|jpg|svg|css|js|xml)$|/careers|/cn/|/zh/|/zh$|/ms/|/ms$|/bm/|/bm$|\[BM\]|\(BM\)|_BM|/my/", re.I)


def curl(url, agent=AGENT, wait=60):
    return subprocess.run(["curl", "-sL", "-m", str(wait), "-A", agent, url], capture_output=True, check=False).stdout


def clean(url):
    return U.unquote(re.sub(r"^https?://(www\.)?", "", url)).split("?")[0].split("#")[0].rstrip("/")


def _sizes(crawls):
    with ThreadPoolExecutor(12) as ex:
        return dict(zip(crawls, ex.map(archive.index_size, crawls), strict=True))


def pages():
    crawls = archive.crawls()
    size = _sizes(crawls)
    jobs = [(c, w, p) for c in crawls for w in WEB for p in PLAYERS[w]["prefix"]]
    with ThreadPoolExecutor(24) as ex:
        found = [dict(x, site=w, fn=x["filename"], off=x["offset"], len=x["length"]) for (c, w, p), xs in
                 zip(jobs, ex.map(lambda j: list(archive.captures(j[0], j[2], size[j[0]])), jobs), strict=True) for x in xs]
    keep = [x for x in found if x["status"] == "200" and not SKIP.search(U.unquote(x["url"]))]
    (CACHE / "html").mkdir(parents=True, exist_ok=True)

    def save(x):
        path = CACHE / "html" / f"{x['digest']}.txt"
        if not path.exists():
            try:
                path.write_text(archive.text(archive.fetch(x)[1]))
            except Exception as error:  # one broken record must not stop the run
                print("skipped", x["url"], repr(error)[:80])

    with ThreadPoolExecutor(16) as ex:
        list(ex.map(save, {x["digest"]: x for x in keep}.values()))
    live_rows = [x for x in _load("sel.json", []) if x["crawl"] == "LIVE"]
    _save("sel.json", keep + live_rows)
    print(len(keep), "archived pages")


def live():
    rules, rows, now = {}, [], dt.datetime.now(dt.UTC).strftime("%Y%m%d%H%M%S")
    for who, urls in LIVE.items():
        for url in urls:
            host = "{0.scheme}://{0.netloc}".format(U.urlparse(url))
            if host not in rules:
                rules[host] = urllib.robotparser.RobotFileParser()
                text = curl(host + "/robots.txt", wait=20).decode("utf8", "replace")
                rules[host].parse(text.splitlines() if "gent" in text else [])
            if not rules[host].can_fetch(AGENT, url):
                print("not allowed by robots.txt", url)
                continue
            body = curl(url)
            if len(body) < 2000:
                print("no answer", url)
                continue
            digest = "LIVE" + hashlib.sha1(body).hexdigest()[:20].upper()
            (CACHE / "html").mkdir(parents=True, exist_ok=True)
            (CACHE / "html" / f"{digest}.txt").write_text(archive.text(body))
            rows.append({"url": url, "ts": now, "status": "200", "digest": digest, "site": who, "crawl": "LIVE", "mime": "text/html"})
            time.sleep(1.5)
    _save("live.json", rows)
    _save("sel.json", _load("sel.json", []) + rows)
    print(len(rows), "live pages")


def apps():
    out = {}
    for who, p in PLAYERS.items():
        slug, number = p["app"]
        for _ in range(4):
            page = curl(f"https://apps.apple.com/my/app/{slug}/id{number}").decode("utf8", "replace")
            if "Version History" in page:
                break
            time.sleep(6)
        versions = []
        for item in re.findall(r"<li>(.*?)</li>", page[page.find(">Version History</h1>"):], re.S):
            when = re.search(r'<span[^>]*>([^<]*)</span>\s*<time datetime="([\d-]+)"', item)
            note = re.search(r"HTML_TAG_START -->(.*?)<!-- HTML_TAG_END", item, re.S)
            if when:
                versions.append((when[2], when[1], html.unescape(re.sub(r"<[^>]+>", "\n", note[1])).strip() if note else ""))
        avg, n = re.search(r'"ratingAverage":([\d.]+)', page), re.search(r'"totalNumberOfRatings":(\d+)', page)
        out[who] = {"name": p["name"], "id": number, "versions": versions, "avg": avg and float(avg[1]), "count": n and int(n[1])}
        time.sleep(3)
    _save("apps.json", out)
    print(sum(len(a["versions"]) for a in out.values()), "release notes")


def vendors():
    crawls = archive.crawls()
    size = _sizes(crawls)
    jobs = [(c, k, p) for k, (_, p, _) in VENDORS.items() for c in crawls] + [(c, "insider", "com,insiderone)/") for c in crawls]

    def one(job):
        c, k, p = job
        for x in archive.captures(c, p + " ", size[c], limit=1):
            if x["status"] == "200":
                try:
                    body = archive.fetch(x)[1]
                except Exception:
                    return None
                text = re.sub(r"\s+", " ", archive.text(body))
                h1 = re.search(rb"<h1[^>]*>(.*?)</h1>", body, re.S | re.I)
                n = lambda pattern, text=text: len(re.findall(pattern, text))
                return {"site": k, "ts": x["ts"], "crawl": c, "url": x["url"], "digest": x["digest"], "fn": x["filename"], "off": x["offset"], "len": x["length"],
                        "title": text.split("  ")[0][:120], "h1": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h1[1].decode("utf8", "replace"))).strip() if h1 else "",
                        "words": n(r"[A-Za-z']+"), "ai": n(r"\bAI\b|\bA\.I\.|[Aa]rtificial [Ii]ntelligence"), "agent": n(r"\b[Aa]gentic\b|\bAI [Aa]gents?\b"),
                        "wa": n("WhatsApp"), "rcs": n(r"\bRCS\b")}
        return None

    with ThreadPoolExecutor(20) as ex:
        _save("vendor_text.json", [x for x in ex.map(one, jobs) if x])


def ranks():
    """Tranco ranks a site by traffic signals from several lists. One list for each month."""
    wanted = {v[2] for v in VENDORS.values()} | {"gxbank.my", "rytbank.my", "aeonbank.com.my", "myboost.co", "tngdigital.com.my", "setel.com", "bigpayme.com"}
    day, months = dt.date(2023, 9, 1), []
    while day <= dt.date.today():
        months.append(day.isoformat())
        day = (day.replace(day=28) + dt.timedelta(days=7)).replace(day=1)

    def one(month):
        number = curl(f"https://tranco-list.eu/daily_list_id?date={month}&subdomains=false").decode().strip()
        raw = curl(f"https://tranco-list.eu/download/{number}/1000000", wait=170)
        if raw[:2] == b"PK":
            z = zipfile.ZipFile(io.BytesIO(raw))
            raw = z.read(z.namelist()[0])
        return month, number, {d: int(r) for r, _, d in (line.partition(",") for line in raw.decode().splitlines()) if d in wanted}

    with ThreadPoolExecutor(4) as ex:
        _save("tranco.json", list(ex.map(one, months)))


def market():
    for name in ("systems", "instruments", "channels"):
        (CACHE / f"pay_{name}.csv").write_bytes(curl(f"https://storage.data.gov.my/finsector/payments/{name}.csv"))
    rows = []
    for year in range(2020, dt.date.today().year + 1):
        r = subprocess.run(["curl", "-s", "-H", "Accept: application/vnd.BNM.API.v1+json", f"https://api.bnm.gov.my/public/opr/year/{year}"], capture_output=True, check=False)
        rows += [(x["date"], x["new_opr_level"]) for x in json.loads(r.stdout)["data"]]
    _save("opr.json", sorted(rows))


def _save(name, data):
    CACHE.mkdir(exist_ok=True)
    (CACHE / name).write_text(json.dumps(data, ensure_ascii=False))


def _load(name, default):
    path = CACHE / name
    return json.loads(path.read_text()) if path.exists() else default


STEPS = {"pages": pages, "live": live, "apps": apps, "vendors": vendors, "ranks": ranks, "market": market}

if __name__ == "__main__":
    for step in sys.argv[1:] or STEPS:
        STEPS[step]()
