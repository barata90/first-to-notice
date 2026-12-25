"""The Monday run: read the watched pages, compare them with last week, and draft a list for a person to check.

    python -m watch.weekly          # read, compare, write drafts/<week>.md and data/watch_state.json
    python -m watch.weekly --seed   # start from the pages in the cache

It keeps numbers, dates and a fingerprint of each page, never the text. A draft is not a report: somebody opens each page first.
"""

import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.parse as U
import urllib.robotparser
from pathlib import Path

from . import archive
from .build import NEW_WORDS
from .campaigns import R
from .collect import AGENT, CACHE, curl
from .sources import LIVE, PLAYERS

ROOT = Path(__file__).resolve().parent.parent
STATE, DRAFTS = ROOT / "data" / "watch_state.json", ROOT / "drafts"
MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*"
FACTS = re.compile(rf"RM ?\d[\d,]*(?:\.\d+)?(?: ?(?:million|billion|k))?|\d+(?:\.\d+)?%|\b\d{{1,2}} {MONTH} \d{{4}}\b|\b\d+ (?:months|days)\b", re.I)


def facts(text):
    """The numbers and dates on a page, written the same way each time."""
    found = (re.sub(r"\s+", " ", m).replace("RM ", "RM").strip(" ,") for m in FACTS.findall(text))
    return sorted({re.sub(r"(\d)\.0+%", r"\1%", f) if f.endswith("%") else f.lower() if f[-1] == "s" else f.title() if re.search(MONTH, f, re.I) else f for f in found})


def snapshot(text):
    flat = re.sub(r"\s+", " ", re.sub(r"\d", "", text)).strip()
    return {"facts": facts(text), "words": len(flat.split()), "print": hashlib.sha1(flat.encode()).hexdigest()[:16]}


def read_pages():
    rules = {}
    for who, urls in LIVE.items():
        for url in urls:
            host = "{0.scheme}://{0.netloc}".format(U.urlparse(url))
            if host not in rules:
                rules[host] = urllib.robotparser.RobotFileParser()
                text = curl(host + "/robots.txt", wait=20).decode("utf8", "replace")
                rules[host].parse(text.splitlines() if "gent" in text else [])
            if not rules[host].can_fetch(AGENT, url):
                continue
            body = curl(url)
            text = archive.text(body) if len(body) > 2000 else ""
            yield who, url, text if len(text) > 300 else None  # a few words are an error page or a robot check
            time.sleep(1.5)


def compare(before, after):
    """What a page gained and lost. None if nothing a reader would notice has changed."""
    if before is None:
        return {"new": after["facts"], "gone": [], "words": 0, "first": True}
    new, gone = [f for f in after["facts"] if f not in before["facts"]], [f for f in before["facts"] if f not in after["facts"]]
    if not new and not gone and before["print"] == after["print"]:
        return None
    return {"new": new, "gone": gone, "words": after["words"] - before["words"], "first": False}


def ending(today, days=14):
    """Offers in the log that end soon."""
    last = today + dt.timedelta(days=days)
    return sorted(({"who": PLAYERS[c["who"]]["name"], "name": c["name"], "end": c["end"]} for c in R if c["end"] and today.isoformat() <= c["end"] <= last.isoformat()), key=lambda c: (c["end"], c["who"], c["name"]))


def draft(today, found, silent, notes):
    year, week, _ = today.isocalendar()
    out = [f"# Draft for week {week} of {year}", "", f"Read on {today:%-d %B %Y}. Open each page before anything goes into the log.", ""]
    out += ["## Pages that changed", ""]
    for who, url, c in found:
        parts = []
        if c["new"]:
            parts.append("new: " + ", ".join(c["new"][:14]))
        if c["gone"]:
            parts.append("gone: " + ", ".join(c["gone"][:14]))
        if not parts:
            parts.append(f"words only, {c['words']:+d}")
        out.append(f"- [ ] **{PLAYERS[who]['name']}** [{re.sub(r'^https?://(www.)?', '', url)}]({url}): {'; '.join(parts)}")
    if not found:
        out.append("Nothing changed.")
    out += ["", "## App releases with news", ""]
    out += [f"- [ ] **{PLAYERS[w]['name']}** {v}, {d}" for w, d, v in notes] or ["None."]
    out += ["", "## Offers that end within two weeks", ""]
    out += [f"- [ ] {c['end']} **{c['who']}** {c['name']}" for c in ending(today)] or ["None."]
    if silent:
        out += ["", "## Pages that did not answer", ""] + [f"- {u}" for u in silent]
    if today.day <= 7:
        out += ["", "First Monday of the month: write the monthly report too."]
    return f"{year}-W{week:02d}", "\n".join(out) + "\n"


def releases(since):
    from .collect import apps

    apps()
    data = json.loads((CACHE / "apps.json").read_text())
    return sorted((w, d, v) for w, a in data.items() for d, v, note in a["versions"] if d > since and NEW_WORDS.search(note))


def main(seed=False):
    CACHE.mkdir(exist_ok=True)
    state = json.loads(STATE.read_text()) if STATE.exists() else {"read": "", "pages": {}}
    if seed:
        rows = json.loads((CACHE / "live.json").read_text())
        state = {"read": f"{rows[0]['ts'][:4]}-{rows[0]['ts'][4:6]}-{rows[0]['ts'][6:8]}", "pages": {r["url"]: snapshot((CACHE / "html" / f"{r['digest']}.txt").read_text()) for r in rows}}
        STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False) + "\n")
        print(len(state["pages"]), "pages stored")
        return
    today = dt.date.today()
    found, silent = [], []
    for who, url, text in read_pages():
        if text is None:
            silent.append(url)
            continue
        now = snapshot(text)
        change = compare(state["pages"].get(url), now)
        if change:
            found.append((who, url, change))
        state["pages"][url] = now
    name, text = draft(today, found, silent, releases(state["read"]))
    state["read"] = today.isoformat()
    DRAFTS.mkdir(exist_ok=True)
    (DRAFTS / f"{name}.md").write_text(text, encoding="utf-8")
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False) + "\n")
    print(f"drafts/{name}.md: {len(found)} pages changed, {len(silent)} did not answer")


if __name__ == "__main__":
    main("--seed" in sys.argv)
