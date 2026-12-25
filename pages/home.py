"""The first page: find the change, then see what the job looks like when it is done every week."""

from .kit import BY_ID, LOG, NAME, OFFERS, VENDORS, C, F, chart, esc, impact, now, page, rm, short, was

# Facts from two archived copies of one page, in my own words. The third value says whether it changed.
SHEET = [
    ("The headline", "Up to 4%", "Up to 4%"),
    ("Paid", "Every day", "Every day"),
    ("Basic rate, for everyone", "3.00%", "2.05%"),
    ("Bonus, with a full stamp card", "+1.00%", "+1.95%"),
    ("Together", "4.00%", "4.00%"),
    ("The bonus counts on", "The first RM20,000", "The first RM20,000"),
    ("Everything above that earns", "3.00%", "2.05%"),
    ("New customers get 4% for", "30 days", "30 days"),
]

RING = '<svg class="ring" viewBox="0 0 120 48" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M70 4C38 1 7 9 5 25c-2 15 30 20 60 18 29-2 52-10 50-22C113 8 78 2 48 8"/></svg>'


def hero():
    left = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(a)}</dd></div>" for k, a, _ in SHEET)
    right = "".join(f'<button type="button" class="line" data-changed="{int(a != b)}" data-was="{esc(a, quote=True)}"><span>{esc(k)}<small>June: {esc(a)}</small></span><b>{esc(b)}{RING if a != b else ""}</b></button>' for k, a, b in SHEET)
    r = F["ryt"]
    return f"""<div class="wrap hero">
<div class="lead"><h1>Three numbers on this page changed. Can you find them?</h1>
<p>First to Notice is my market watch on Malaysian wallets and digital banks. Here is one savings page of Ryt Bank, saved on two days. Tap the lines on the August copy that are different.</p></div>
<div class="sheets">
<section class="sheet old" aria-label="Copy of 13 June 2026"><h2>13 June 2026</h2><dl>{left}</dl></section>
<section class="sheet new" aria-label="Copy of 10 August 2026"><h2>10 August 2026<span class="with-june">, next to 13 June</span></h2><div class="lines">{right}</div></section>
</div>
<div class="verdict"><p id="score" role="status">Found 0 of 3</p><button type="button" id="show">Show me</button></div>
<div class="payoff" id="payoff" hidden><p class="big">With {rm(30000)} and no stamp card, a year now pays {rm(r['lazy_after'])} instead of {rm(r['lazy_before'])}.</p><p>The headline still says 4%. The new rates started on 18 June 2026. Finding this in week one, instead of from a customer, is the job I do here. <a href="/changes#RY-01">See the entry and its proof</a></p></div>
</div>"""


def findings():
    year = OFFERS["year"]
    boost = next(o for o in year if o["banner"] == 6)
    top = [(o["name"], o["pays"]) for o in year]
    g = F["gx_goals"]
    first, last = g["2024 H1"], g["2026 H2"]
    n = F["vendor_now"]
    names = [v[0] for v in VENDORS.values()]
    refs = [("RY-04", "Ryt Bank"), ("SE-03", "Setel"), ("AE-04", "AEON Bank")]
    ref = "".join(f"<tr><th scope=row>{p}</th><td>{was(BY_ID[i]['before'])}</td><td>{now(BY_ID[i]['after'])}</td></tr>" for i, p in refs)
    return f"""
<section class="wrap finding"><div class="text"><h2>A 6% banner can pay less than a 4% one</h2>
<p>What {rm(30000)} of new money earns in a year, with every task done. The 6% lasts three months. The 4% is locked for twelve, and comes with 1% back.</p>
<p><a href="/campaigns#rate-check">Try your own amount</a></p></div>
<div class="figure">{chart(lambda w: C.bars(w, top, label=f"Ringgit earned in a year on RM30,000. The fixed deposit pays {year[0]['pays']}, the 6% offer {boost['pays']}.", hot=("Boost Bank TimeJar",), left=228 if w > 500 else 176, prefix="RM"), 640)}</div></section>

<section class="wrap finding"><div class="text"><h2>GXBank paid people to save. Now it pays them to borrow</h2>
<p>One square is one campaign. In the first half of 2024, none of {sum(first.values())} was about loans. In the last six months it was {last['Borrow']} of {sum(last.values())}.</p>
{C.key(('Borrowing', '#1d5fbf'), ('Saving', '#0e8f7e'), ('Everything else', C.REST))}
<p><a href="/campaigns#goals">Compare the four banks</a></p></div>
<div class="figure">{chart(lambda w: C.goals(w, g), 660)}</div></section>

<section class="wrap finding"><div class="text"><h2>Rewards now buy a first use, not a sign-up</h2>
<p>Three platforms made the same move within a year. The prize got smaller, and two of them now want something first: a transfer, or a tank of fuel. AEON Bank has since taken the amount off its page.</p>
<p><a href="/changes?kind=Campaign">All campaign changes</a></p></div>
<div class="figure"><table class="swap"><caption>Referral and sign-up rewards</caption><tbody>{ref}</tbody></table></div></section>

<section class="wrap finding"><div class="text"><h2>An end date is often a review date</h2>
<p>AEON Bank's 3.00% promotion has had seven end dates. GXBank published {F['extended']} notices that extend a campaign, and {F['shortened']} that shorten one.</p>
<p><a href="/campaigns#today">What ends next</a></p></div>
<div class="figure">{chart(C.renewals, 660)}</div></section>

<section class="wrap finding"><div class="text"><h2>Nine of eleven solution partners reached for the same word</h2>
<p>A blue month means that the vendor's front page says "AI agent" or "agentic". Now {n['agent']} do, and two have dropped it again. So I log what each one asks for, promises and advertises.</p>
<p><a href="/partners">Read the eleven profiles</a></p></div>
<div class="figure">{chart(lambda w: C.agents(w, names), 660)}</div></section>"""


REPORTS = [
    ("weekly", "Weekly digest", "Two pages. Three things to know, each with a step to take.", "/files/weekly-digest-2026-w52.pdf"),
    ("monthly", "Monthly report", "Four pages for managers, with a summary and dates.", "/files/monthly-report-2026-12.pdf"),
    ("deck", "Briefing", "Eight slides for a meeting, with speaker notes.", "/files/stakeholder-briefing.pptx"),
    ("excel", "Excel tracker", "Log, campaign calendar and reports that fill themselves in.", "/files/market-tracker.xlsx"),
    ("dashboard", "Live dashboard", "Five pages in NusaBI, the analysis tool I built.", "/report"),
]


def shelf():
    items = "".join(f'<li class="{k}"><a href="{href}"><img src="/img/{k}.webp" alt="" loading="lazy" width="{w}" height="{h}"><b>{t}</b></a><p>{d}</p></li>' for (k, t, d, href), (w, h) in zip(REPORTS, [(420, 594), (420, 594), (760, 428), (760, 428), (760, 428)], strict=True))
    return f'<section class="wrap shelf"><h2>What lands on the desk</h2><ul>{items}</ul></section>'


def latest():
    seen = LOG[:5]
    items = "".join(f"<li><p class=when>{short(r['when'])}<br>{impact(r['impact'])}</p><div><h3><a href=\"/changes#{r['id']}\">{esc(r['title'])}</a></h3><p>{esc(NAME[r['who']])}</p></div><p>{was(r['before'])}</p><p>{now(r['after'])}</p></li>" for r in seen)
    return f"""<section class="wrap"><div class="rule"><h2>The latest entries</h2><p>{F['changes']} changes are in the log. Each has a before, an after, a reason to care and a next step. The bars show impact from 1 to 5.</p></div><ul class="entries mini">{items}</ul><p><a href="/changes">Open the log</a></p></section>"""


def about():
    return f"""<section class="wrap about"><div class="rule"><h2>Who does this</h2></div><div class="cols">
<div><p class="big">I am Amrin Barata, a statistician with more than ten years at Statistics Indonesia.</p><p>There I run surveys, check data quality and write briefs for people who decide. I am also a full-time master's student in artificial intelligence at Universitas Syiah Kuala.</p></div>
<div><p>This project is how I would run market intelligence for a team that works with wallets, digital banks and loyalty partners. It uses real pages, real dates and real money: {F['archived_pages']:,} archived pages, {F['release_notes']} app release notes and {F['campaigns']} campaigns.</p>
<p><a href="/method">How I work, and which skill is where</a></p></div></div></section>"""


def build():
    page("index", "First to Notice", f"What changed at {F['platforms_all']} Malaysian money apps, who it helps and what to do next. A market intelligence project on real, dated public pages by Amrin Barata.",
         findings() + shelf() + latest() + about(), wide_head=hero())
