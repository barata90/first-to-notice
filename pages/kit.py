"""Shared parts of every page: the frame, the numbers and a few small pieces of HTML."""

import csv
import datetime as dt
import json
import re
from html import escape as esc
from pathlib import Path

from reports import charts as C
from watch.sources import PLAYERS, VENDORS

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "site" / "public"
SITE = "https://first-to-notice.vercel.app"
REPO = "https://github.com/barata90/first-to-notice"
F = json.loads((ROOT / "data" / "facts.json").read_text())
OFFERS = json.loads((ROOT / "data" / "offers.json").read_text())
NAME = {k: v["name"] for k, v in PLAYERS.items()}
TODAY = dt.date.fromisoformat(F["today"])

NAV = [("changes", "Changes"), ("campaigns", "Campaigns"), ("partners", "Partners"), ("reports", "Reports"), ("library", "Library"), ("method", "How I work"), ("report", "Dashboard")]


def rows(name):
    with (ROOT / "data" / f"{name}.csv").open(encoding="utf-8") as h:
        return list(csv.DictReader(h))


LOG = rows("changes")
BY_ID = {r["id"]: r for r in LOG}
CAMP = rows("campaigns")


def day(s, year=True):
    return dt.date.fromisoformat(s[:10]).strftime("%-d %B %Y" if year else "%-d %B")


def short(s):
    return dt.date.fromisoformat(s[:10]).strftime("%-d %b %Y")


def rm(v):
    return f"RM{v:,.0f}"


def chart(draw, wide=720, slim=342):
    """The same chart drawn twice: for a wide column and for a phone."""
    return f'<div class="chart wide">{draw(wide)}</div><div class="chart slim">{draw(slim)}</div>'


def was(text):
    return f"<del>{esc(text)}</del>"


def now(text):
    return f"<ins>{esc(text)}</ins>"


def impact(n):
    return f'<span class="impact" role="img" aria-label="Impact {n} of 5">{"".join("<i class=on></i>" if i < int(n) else "<i></i>" for i in range(5))}</span>'


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def page(path, title, description, body, data=None, wide_head=""):
    here = path
    nav = "".join(f'<a href="/{p}"{" aria-current=page" if p == here else ""}>{n}</a>' for p, n in NAV)
    url = SITE + ("/" if path == "index" else f"/{path}")
    name = "First to Notice" if path == "index" else f"{title} | First to Notice"
    block = f'<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}</script>' if data is not None else ""
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(name)}</title>
<meta name="description" content="{esc(description, quote=True)}">
<meta name="author" content="Amrin Barata">
<meta name="theme-color" content="#a9d8ec">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(name, quote=True)}">
<meta property="og:description" content="{esc(description, quote=True)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/card.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
</head>
<body data-page="{path}">
<a class="skip" href="#main">Skip to the text</a>
<header class="top"><div class="wrap bar"><a class="name" href="/">First to Notice</a><button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button><nav id="nav" aria-label="Pages">{nav}</nav></div>{wide_head}</header>
<main id="main">{body}</main>
<footer><div class="wrap foot">
<div><p><b>Amrin Barata</b><br>Market research and data analysis</p><p><a href="https://github.com/barata90">GitHub</a><a href="https://www.linkedin.com/in/barata-a-81b051b6/">LinkedIn</a><a href="{REPO}">Code of this project</a></p></div>
<p>Independent work from public pages, read up to {day(F['today'])}. Not linked to the companies named here, and not financial advice. Check the original page before you act on an offer.</p>
</div></footer>
{block}
<script src="/app.js" defer></script>
</body>
</html>
"""
    (PUBLIC / f"{path}.html").write_text(html, encoding="utf-8")
    return path


__all__ = ["BY_ID", "C", "CAMP", "F", "LOG", "NAME", "OFFERS", "PLAYERS", "PUBLIC", "REPO", "ROOT", "SITE", "TODAY", "VENDORS", "chart", "day", "esc", "impact", "now", "page", "rm", "rows", "short", "slug", "was"]
