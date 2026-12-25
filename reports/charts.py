"""Small charts as SVG, shared by the site and the PDF reports. Each one is drawn for the width it is given."""

import csv
import datetime as dt
from html import escape as esc
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
INK, SOFT, MUTE, GRID = "#14264d", "#42527a", "#64719a", "#dbe6ef"
SKY, PALE, RED = "#a9d8ec", "#eef6fa", "#d7301f"
BANK = {"gxbank": "#1d5fbf", "ryt": "#0e8f7e", "aeon": "#9a3f97", "boost": "#b8820a", "policy": "#64719a"}
NAME = {"gxbank": "GXBank", "ryt": "Ryt Bank", "aeon": "AEON Bank", "boost": "Boost", "policy": "Policy rate"}
REST = "#c3d3e0"


def rows(name):
    with (DATA / f"{name}.csv").open(encoding="utf-8") as h:
        return list(csv.DictReader(h))


def day(s):
    return dt.date.fromisoformat(s[:10]).toordinal()


def svg(w, h, label, *parts):
    return f'<svg viewBox="0 0 {w} {h:.0f}" width="{w}" height="{h:.0f}" role="img" aria-label="{esc(label, quote=True)}" xmlns="http://www.w3.org/2000/svg">{"".join(parts)}</svg>'


def t(x, y, s, size=14, fill=INK, anchor="start", weight=400, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{extra}>{esc(str(s))}</text>'


def ln(x1, y1, x2, y2, c=GRID, w=1, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{extra}/>'


def box(x, y, w, h, c, r=2, title="", extra=""):
    tip = f"<title>{esc(title)}</title>" if title else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" rx="{r}" fill="{c}"{extra}>{tip}</rect>'


def spread(ends, gap):
    """Move labels apart, keeping their order: [(y, …)] sorted from top to bottom."""
    out, floor = [], -1e9
    for y, *rest in sorted(ends, key=lambda e: e[0]):
        y = max(y, floor + gap)
        out.append((y, *rest))
        floor = y
    return out


def rates(w, kind, h=300, who=("gxbank", "ryt", "aeon", "boost"), top=6.4):
    """Rates as steps, from January 2024 to December 2026."""
    a, b = day("2024-01-01"), day("2026-12-25")
    side, left, base = (104 if w > 500 else 98), 30, h - 28
    x = lambda d: left + (d - a) / (b - a) * (w - left - side)  # noqa: E731
    y = lambda v: 14 + (top - v) / top * (base - 14)  # noqa: E731
    parts, ends = [], []
    for v in range(0, int(top) + 1, 1 if top < 4 else 2):
        parts += [ln(left, y(v), w - side, y(v)), t(left - 8, y(v) + 5, f"{v}%", 13, MUTE, "end")]
    for year in (2024, 2025, 2026):
        parts.append(t(x(day(f"{year}-01-01")), h - 6, year, 13, MUTE, "start"))
    series = {k: [(day(r["date"]), float(r["rate"])) for r in rows("rates") if r["who"] == k and r["kind"] == kind] for k in who}
    series["policy"] = [(max(a, day(r["date"])), float(r["rate"])) for r in rows("policy_rate")]
    for k, p in series.items():
        if not p:
            continue
        p = sorted(p)
        if k == "policy":
            p = [q for i, q in enumerate(p) if i == len(p) - 1 or p[i + 1][0] > a]
        d = f"M{x(p[0][0]):.1f} {y(p[0][1]):.1f}" + "".join(f"H{x(q[0]):.1f}V{y(q[1]):.1f}" for q in p[1:]) + f"H{w - side}"
        parts.append(f'<path d="{d}" fill="none" stroke="{BANK[k]}" stroke-width="{2 if k == "policy" else 3}"{" stroke-dasharray=\'2 5\'" if k == "policy" else ""} stroke-linejoin="round"/>')
        ends.append((y(p[-1][1]) + 5, NAME[k], BANK[k], p[-1][1]))
    for yy, n, c, _ in spread(ends, 17):
        parts += [f'<circle cx="{w - side + 9}" cy="{yy - 5:.1f}" r="4" fill="{c}"/>', t(w - side + 18, yy, n, 13, INK, weight=600)]
    return svg(w, h, f"{'Best advertised' if kind == 'Best' else 'Basic'} savings rates since January 2024", *parts)


FOCUS = {"Borrow": ("Borrowing", "#1d5fbf"), "Save": ("Saving", "#0e8f7e"), "Invest": ("Saving", "#0e8f7e")}


def goals(w, gx):
    """One square for each GXBank campaign, by half-year. Borrowing and saving in colour, the rest quiet."""
    halves = [k for k in gx if k >= "2024"]
    left, size, gap, row = 84, min(34, (w - 84 - 54) / 13 - 4), 4, 0
    row = size + 16
    parts = []
    for i, k in enumerate(halves):
        y = i * row + 4
        parts.append(t(0, y + size / 2 + 5, k.replace(" H1", ", first half").replace(" H2", ", second half") if w > 620 else k, 14, INK, weight=600))
        n = 0
        off = 170 if w > 620 else left - 20
        order = sorted(gx[k].items(), key=lambda g: (g[0] != "Borrow", g[0] not in ("Save", "Invest"), g[0]))
        for goal, count in order:
            for _ in range(count):
                parts.append(box(off + n * (size + gap), y, size, size, FOCUS.get(goal, ("", REST))[1], 3, f"{k}: {goal}"))
                n += 1
    return svg(w, len(halves) * row, "GXBank campaigns by half-year. Borrowing grows from none of 6 to 6 of 13.", *parts)


def agents(w, names):
    """Vendors by month: a filled cell means that the front page says 'AI agent' or 'agentic'."""
    data = {}
    for r in rows("vendors_monthly"):
        data.setdefault(r["vendor"], {})[r["month"][:7]] = int(r["agent_mentions"]) > 0
    months = [f"{y}-{m:02d}" for y in range(2023, 2027) for m in range(1, 13) if "2023-09" <= f"{y}-{m:02d}" <= "2026-12"]
    left = 104 if w > 500 else 88
    cell = (w - left) / len(months)
    first = lambda n: next((m for m in months if data[n].get(m)), "9999")  # noqa: E731
    parts, row = [], 26
    for i, n in enumerate(sorted(names, key=lambda n: (first(n), n))):
        y, state = 24 + i * row, False
        parts.append(t(0, y + 14, n, 14 if w > 500 else 13, INK))
        for j, m in enumerate(months):
            state = data[n].get(m, state)
            parts.append(box(left + j * cell, y, cell - (1.5 if w > 500 else 1), row - 8, "#1d5fbf" if state else "#e3edf4", 1))
    for y in (2024, 2025, 2026):
        parts.append(t(left + months.index(f"{y}-01") * cell, 14, y, 13, MUTE))
    return svg(w, 24 + len(names) * row, "Months in which each vendor's front page says AI agent or agentic", *parts)


def renewals(w):
    """The end date of one promotion, each time it moved."""
    r = rows("end_dates")
    a, b = day("2025-04-01"), day("2027-03-31")
    left, row = 0, 36
    if w < 500:
        b = day("2027-09-20")
    x = lambda d: left + (d - a) / (b - a) * (w - left)  # noqa: E731
    parts = []
    fmt = lambda s: dt.date.fromisoformat(s).strftime("%-d %b %Y")  # noqa: E731
    start = x(day(r[0]["seen"]))
    for i, e in enumerate(r):
        y, end, last = 8 + i * row, x(day(e["ends"])), i == len(r) - 1
        prev = start if i == 0 else x(day(r[i - 1]["ends"]))
        parts += [box(start, y, prev - start, 20, "#e3edf4", 2), box(prev if i else start, y, end - (prev if i else start), 20, "#9a3f97" if last else "#cfa3cd", 2)]
        room = end + 90 < w and (not last or w < 500)
        spot = (end + 8, "start") if room else (prev + 8, "start") if last else (end - 8, "end")
        parts.append(t(spot[0], y + 15, fmt(e["ends"]), 14 if w > 500 else 13, "#ffffff" if last and not room else INK, spot[1], 700 if last else 400, "" if last else ' text-decoration="line-through"'))
    today = x(day("2026-12-25"))
    h = 8 + len(r) * row
    parts += [ln(today, 0, today, h, RED, 2), t(today - 6, 16, "today", 13, RED, "end", 700)]
    return svg(w, h, "The end date of the AEON Bank savings promotion moved six times, from 31 May 2025 to 28 February 2027", *parts)


def market(w, h=280):
    """Transactions a month: e-money and DuitNow."""
    data = {}
    for r in rows("payments"):
        data.setdefault(r["series"], []).append((r["month"], int(r["transactions"]) / 1e6))
    side, left, base, top = 88, 34, h - 26, 700
    months = [m for m, _ in data["E-money"]]
    x = lambda i: left + i / (len(months) - 1) * (w - left - side)  # noqa: E731
    y = lambda v: 12 + (top - v) / top * (base - 12)  # noqa: E731
    parts = []
    for v in (0, 200, 400, 600):
        parts += [ln(left, y(v), w - side, y(v)), t(left - 6, y(v) + 5, v, 13, MUTE, "end")]
    for i, m in enumerate(months):
        if m[5:7] == "01" and (w > 500 or int(m[:4]) % 2):
            parts.append(t(x(i), h - 6, m[:4], 13, MUTE))
    names = []
    for n, c in (("Debit card in shops", REST), ("DuitNow", "#0e8f7e"), ("E-money", "#1d5fbf")):
        at = dict(data[n])
        pts = [(x(i), y(at[m])) for i, m in enumerate(months) if m in at]
        parts.append(f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in pts)}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>')
        names.append((pts[-1][1] + 5, {"Debit card in shops": "Debit card"}.get(n, n)))
    parts += [t(w - side + 8, yy, n, 13, INK, weight=600) for yy, n in spread(names, 17)]
    return svg(w, h, "Million transactions a month in Malaysia: e-money and DuitNow pass 600, debit cards in shops stay under 200", *parts)


def bars(w, items, unit="", label="", hot=(), left=None, prefix=""):
    """Horizontal bars with the value at the end. `hot` names the bars in colour."""
    left = left or (190 if w > 500 else 162)
    top = max(v for _, v in items) or 1
    row, parts = 30, []
    if w < 500 and max(len(n) for n, _ in items) > 24:  # long names go above the bar on a phone
        for i, (n, v) in enumerate(items):
            y, length = i * 47, v / top * (w - 72)
            parts += [t(0, y + 14, n, 14, INK), box(0, y + 21, max(length, 1.5), 15, "#1d5fbf" if not hot or n in hot else REST, 2), t(length + 8, y + 34, f"{prefix}{v:,}{unit}", 14, INK, weight=600)]
        return svg(w, len(items) * 47, label, *parts)
    for i, (n, v) in enumerate(items):
        y = i * row
        length = v / top * (w - left - (72 if prefix else 58))
        parts += [t(left - 10, y + 17, n, 14 if w > 500 else 13, INK, "end"), box(left, y + 3, max(length, 1.5), 19, "#1d5fbf" if not hot or n in hot else REST, 2), t(left + length + 8, y + 18, f"{prefix}{v:,}{unit}", 14, INK, weight=600)]
    return svg(w, len(items) * row, label, *parts)


def reach(w):
    """Ads against the gain in website popularity, one row for each vendor."""
    data = sorted(({"n": r["vendor"], "ads": int(r["ads_90_days"]), "gain": int(r["rank_dec_2025"]) / int(r["rank_dec_2026"]) - 1} for r in rows("vendors")), key=lambda d: -d["gain"])
    left, row, gap = (104, 30, 40) if w > 500 else (88, 28, 14)
    half = (w - left - gap) / 2
    room = 46
    parts = [t(left, 14, "Gain in popularity" if w > 500 else "Popularity", 13, SOFT, weight=600), t(left + half + gap, 14, "Google ads, 90 days" if w > 500 else "Ads", 13, SOFT, weight=600)]
    for i, d in enumerate(data):
        y = 26 + i * row
        up = max(d["gain"], 0) / data[0]["gain"] * (half - room)
        ads = d["ads"] / max(x["ads"] for x in data) * (half - room)
        parts += [t(0, y + 16, d["n"], 14 if w > 500 else 13, INK), box(left, y + 3, max(up, 1.5), 18, "#0e8f7e", 2), t(left + up + 6, y + 17, f"{d['gain']:+.0%}".replace("-", "\u2212"), 13, INK, weight=600), box(left + half + gap, y + 3, max(ads, 1.5), 18, REST, 2), t(left + half + gap + ads + 6, y + 17, d["ads"], 13, INK, weight=600)]
    return svg(w, 26 + len(data) * row, "Gain in website popularity and number of Google ads for eleven vendors", *parts)


def key(*items):
    return '<p class="key">' + "".join(f'<span><i style="background:{c}"></i>{esc(n)}</span>' for n, c in items) + "</p>"
