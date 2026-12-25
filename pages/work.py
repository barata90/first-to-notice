"""The pages with the work itself: changes, campaigns, partners, reports."""

import datetime as dt
from collections import Counter

from watch.campaigns import GOALS
from watch.partners import PARTNERS
from watch.sources import PLAYER_ADS

from .home import REPORTS
from .kit import CAMP, LOG, NAME, OFFERS, TODAY, VENDORS, C, F, chart, day, esc, impact, now, page, rm, rows, short, was

KIND = {"Product": "New or gone", "Journey": "Pages and steps", "Campaign": "Offers and rewards", "Terms": "Rates, fees, limits", "Message": "Words and claims"}
SIDE = {"customer": "Good for customers", "platform": "Good for the platform", "neutral": "Neutral"}


def options(pairs, first):
    return f'<option value="">{first}</option>' + "".join(f'<option value="{esc(v, quote=True)}">{esc(n)}</option>' for v, n in pairs)


def proof(r):
    def copy(side, seen):
        if r[f"{side}_crawl"] == "LIVE":
            return f"<li>{'Old' if side == 'old' else 'New'} text read on the live page on {day(seen)}.</li>"
        return f"<li>{'Old' if side == 'old' else 'New'} text in the copy of {day(seen)}, Common Crawl {r[f'{side}_crawl'].replace('CC-MAIN-', '')}, record <code>{r[f'{side}_digest'][:12]}</code>.</li>"
    note = f"<li>{esc(r['note'])}</li>" if r["note"] else ""
    return f'<details><summary>Proof</summary><ul>{copy("old", r["seen_old"])}{copy("new", r["seen_new"])}{note}<li><a href="https://{esc(r["page"].replace(" ", "%20"), quote=True)}" rel="noopener">Open the page today</a></li></ul></details>'


def changes():
    who = [(k, NAME[k]) for k in dict.fromkeys(sorted((r["who"] for r in LOG), key=lambda w: -F["by_who"][w]))]
    items = "".join(f"""<li id="{r['id']}" data-who="{r['who']}" data-kind="{r['dim']}" data-side="{r['side']}" data-impact="{r['impact']}">
<p class="when">{short(r['when'])}<br>{impact(r['impact'])}</p>
<div class="what"><h3>{esc(r['title'])}</h3><p>{esc(NAME[r['who']])}, {KIND[r['dim']].lower()}</p></div>
<div class="swapped"><p>{was(r['before'])}</p><p>{now(r['after'])}</p></div>
<div class="so"><p>{esc(r['why'])}</p><p><b>Next step.</b> {esc(r['act'])}</p>{proof(r)}</div></li>""" for r in LOG)
    t = F["terms_side"]
    body = f"""<div class="wrap intro"><h1>What changed, from what to what</h1><p>{F['changes']} changes at {F['platforms_web']} platforms since 2024. Of the {F['by_dim']['Terms']} changes of rates, fees and limits, {t['platform']} favour the platform and {t['customer']} favour the customer.</p>
<p><a href="#compare">Compare two versions of any text</a></p></div>
<section class="wrap"><form class="filters" id="filters" aria-label="Filter the log">
<label>Platform<select name="who">{options(who, 'All')}</select></label>
<label>Kind<select name="kind">{options([(k, v) for k, v in KIND.items()], 'All')}</select></label>
<label>Who gains<select name="side">{options(SIDE.items(), 'All')}</select></label>
<label>Impact<select name="impact">{options([('5', '5 only'), ('4', '4 and 5'), ('3', '3 to 5')], 'All')}</select></label>
<label class="grow">Search<input type="search" name="q" placeholder="referral, fee, loan"></label></form>
<p class="count" id="count" role="status">{F['changes']} changes</p>
<h2 class="sr">The log</h2><ul class="entries" id="log">{items}</ul><p id="none" hidden>No entry fits all of these. <button type="button" class="link" id="clear">Clear the filters</button></p></section>
<section class="wrap" id="compare"><div class="rule"><h2>Compare two versions</h2><p>Paste the terms from last month and the terms from today. The tool lists the numbers that changed first, because that is where the money is. Nothing leaves your browser.</p></div>
<div class="diff"><label>Old text<textarea id="a" rows="9" spellcheck="false"></textarea></label><label>New text<textarea id="b" rows="9" spellcheck="false"></textarea></label></div>
<p class="actions"><button type="button" id="run">Compare</button><button type="button" class="quiet" id="sample">Use an example</button></p>
<div id="result" class="result" role="status" hidden></div></section>"""
    page("changes", "What changed", f"A dated log of {F['changes']} changes at Malaysian wallets and digital banks: before, after, impact, reason and next step.", body)


def live():
    """Offers that ran on the day of the report, by platform and end date."""
    run = [c for c in CAMP if c["live"] == "1"]
    start, stop = dt.date(2026, 12, 1), dt.date(2027, 6, 30)
    span = (stop - start).days
    months = "".join(f'<span style="left:{100 * (d - start).days / span:.2f}%">{d.strftime("%b")}</span>' for d in [dt.date(2026, 12, 1), *(dt.date(2027, m, 1) for m in range(1, 7))])
    blocks = []
    for who in ("gxbank", "ryt", "aeon", "boost"):
        mine = sorted((c for c in run if c["who"] == who), key=lambda c: (c["end"] or "9999", c["name"]))
        lines = []
        for c in mine:
            end = dt.date.fromisoformat(c["end"]) if c["end"] else None
            left = (end - TODAY).days if end else None
            width = 100 * ((min(end, stop) if end else stop) - start).days / span
            when = f"{left} days left" if end else "No end date"
            lines.append(f'<li><p><b>{esc(c["name"])}</b> <span>{esc(c["reward"])}</span></p><div class="track"><i class="{"open" if not end else "soon" if left <= 7 else ""}" style="width:{width:.1f}%"></i></div><p class="left{" near" if end and left <= 7 else ""}">{when}</p></li>')
        blocks.append(f'<section><h3>{NAME[who]} <span>{len(mine)} running</span></h3><ul>{"".join(lines)}</ul></section>')
    today = 100 * (TODAY - start).days / span
    return f'<div class="calendar" style="--today:{today:.2f}%"><div class="months" aria-hidden="true"><div>{months}</div></div>{"".join(blocks)}</div>'


GOAL_WORDS = {"Save": "Save", "Spend": "Spend", "Borrow": "Borrow", "Refer": "Bring a friend", "Join": "Join or activate", "Protect": "Buy cover", "Invest": "Invest", "Business": "Business", "Engage": "Open the app"}


def campaigns():
    g, k = F["goals"], F["kinds"]
    banks = ("gxbank", "ryt", "aeon", "boost")
    top = max(v for w in banks for v in g[w].values())
    order = sorted(GOALS, key=lambda goal: -sum(g[w][goal] for w in banks))
    cell = lambda v: f'<td style="--v:{(v / top) ** 1.5:.2f}"{" class=dark" if v / top > 0.9 else ""}>{v or "<span>0</span>"}</td>'  # noqa: E731
    goals = "".join(f"<tr><th scope=row>{GOAL_WORDS[x]}</th>{''.join(cell(g[w][x]) for w in banks)}</tr>" for x in order)
    kinds = "".join(f"<tr><th scope=row>{n}</th>{''.join(f'<td class=plain>{k[w].get(i, 0)}</td>' for w in banks)}</tr>" for i, n in (("sure", "Sure reward"), ("chance", "Draw or contest"), ("rate", "Better rate")))
    all_ = {w: sum(g[w].values()) for w in banks}
    ends = Counter(c["end"] for c in CAMP if c["live"] == "1")
    tng = list(F["tng"].items())
    body = f"""<div class="wrap intro"><h1>Who pays customers to do what</h1><p>{F['campaigns']} campaigns of four digital banks, with the habit each one pays for. {F['live_campaigns']} were running on {day(F['today'])}.</p></div>
<section class="wrap" id="rate-check"><div class="rule"><h2>What does a savings banner really pay?</h2><p>Change the amount or the months, and the order changes. The red bar is the biggest banner.</p></div>
<div class="rates"><form id="rates" aria-label="Savings calculator">
<label for="money">Amount<output id="money-out">{rm(30000)}</output></label><input type="range" id="money" min="1000" max="100000" step="1000" value="30000">
<fieldset><legend>I can leave it for</legend><div class="pick">{''.join(f'<label><input type="radio" name="months" value="{m}"{" checked" if m == 12 else ""}><span>{m} months</span></label>' for m in (3, 6, 12))}</div></fieldset>
<label class="tick"><input type="checkbox" id="tasks" checked><span>I will do the monthly tasks</span></label>
<label class="tick"><input type="checkbox" id="fresh" checked><span>It is new money for the bank</span></label></form>
<div><p id="rate-line" class="big" role="status"></p><ol id="rate-list" class="ratelist"></ol></div></div>
<p class="fine">Rules read on the banks' own pages on {day(OFFERS['read'])}. Simple interest. Boost Bank names no rate after month three, so those months count at 2%. The AEON Bank figure assumes that its promotion is renewed once more. Not financial advice.</p></section>
<section class="wrap" id="today"><div class="rule"><h2>Running today, and what ends next</h2><p>{ends['2026-12-31']} offers end on 31 December. Red marks an end within seven days. The dark line is {day(F['today'], False)}.</p></div>{live()}</section>
<section class="wrap" id="goals"><div class="rule"><h2>Each bank pays for a different habit</h2><p>Campaigns that started between November 2025 and December 2026, the months in which all four are covered well.</p></div>
<div class="split"><div class="scroll"><table class="heat"><thead><tr><th scope="col">Pays people to</th>{''.join(f'<th scope="col">{NAME[w]}</th>' for w in banks)}</tr></thead><tbody>{goals}</tbody><tbody class="rest">{kinds}<tr class="sum"><th scope=row>All campaigns</th>{''.join(f'<td class=plain>{all_[w]}</td>' for w in banks)}</tr></tbody></table></div>
<ul class="read"><li><b>GXBank</b> wants borrowers. Nine of its 26 campaigns are about loans.</li><li><b>Ryt Bank</b> is a year old and buys first uses: a first payment, a first card in a phone wallet.</li><li><b>AEON Bank</b> fills stamp cards. They send people to its own shops and partners.</li><li><b>Boost</b> likes draws, 12 of 26. A draw has a fixed cost, whatever the turnout.</li></ul></div></section>
<section class="wrap finding"><div class="text"><h2>Touch 'n Go's wallet sells travel</h2><p>The wallet opened its promotion pages to the web in June 2026. I sorted all {F['tng_total']} that were archived. A third is about trips and paying abroad.</p><p class="fine">Sorted by words in the title, so a few may sit in the wrong row.</p></div>
<div class="figure">{chart(lambda w: C.bars(w, tng, label="Promotion pages of the Touch 'n Go eWallet by theme", hot=("Travel and paying abroad",), left=200 if w > 500 else 172), 640)}</div></section>"""
    page("campaigns", "Campaigns", f"{F['campaigns']} campaigns of Malaysian digital banks by goal, reward and end date, and a calculator for what a savings banner really pays.", body, {"offers": OFFERS["offers"]})


def partners():
    data = {r["vendor"]: r for r in rows("vendors")}
    last = {}
    for r in rows("vendors_monthly"):
        last[r["vendor"]] = r
    order = sorted(PARTNERS, key=lambda k: -int(data[VENDORS[k][0]]["ads_90_days"]))
    cards = []
    for key in order:
        p, name = PARTNERS[key], VENDORS[key][0]
        d, seen = data[name], last[name]
        gain = int(d["rank_dec_2025"]) / int(d["rank_dec_2026"]) - 1
        ads = int(d["ads_90_days"])
        words = [w for w, on in (("AI agents", int(seen["agent_mentions"]) > 0), ("WhatsApp", seen["whatsapp"] == "1"), ("RCS", seen["rcs"] == "1")) if on]
        cards.append(f"""<li data-sells="{esc(p['sells'], quote=True)}"><div class="who"><h3>{name}</h3><p>{p['sells']}</p></div>
<div class="says"><p>{was(p['then'])}</p><p>{now(p['now'])}</p></div>
<dl><div><dt>Way in</dt><dd>{p['route']}</dd></div><div><dt>Google ads, 90 days</dt><dd>{'about ' if ads >= 100 else ''}{ads}</dd></div><div><dt>Popularity in a year</dt><dd>{'up' if gain >= 0 else 'down'} {abs(gain):.0%}, now {int(d['rank_dec_2026']):,}</dd></div><div><dt>Front page names</dt><dd>{', '.join(words) or 'None of the three'}</dd></div></dl>
<div class="so"><p>{p['reads']}</p><p><b>Ask them.</b> {p['ask']}</p></div></li>""")
    names = [v[0] for v in VENDORS.values()]
    ads = [(a, F["player_ads"][k][0], F["player_ads"][k][1]) for k, a in NAME.items() if k in PLAYER_ADS]
    table = "".join(f"<tr><th scope=row>{esc(n)}</th><td>{'about 300' if a == 300 else a}</td><td>{'not read' if b is None else b}</td></tr>" for n, a, b in sorted(ads, key=lambda x: -x[1]))
    n = F["vendor_now"]
    body = f"""<div class="wrap intro"><h1>What solution partners say, and how they sell</h1><p>Eleven companies sell the tools behind loyalty, referrals and notifications. For each one: the message then and now, the way in, the ads, the reach, and one question to ask.</p></div>
<section class="wrap finding"><div class="text"><h2>One word, eleven front pages</h2><p>Blue months say "AI agent" or "agentic". None did in September 2023, {n['agent']} do now. A word that everybody uses is no reason to buy.</p><p class="fine">One front page a month from Common Crawl. A month without a copy keeps the state before it.</p></div><div class="figure">{chart(lambda w: C.agents(w, names), 660)}</div></section>
<section class="wrap finding"><div class="text"><h2>More ads did not mean more reach</h2><p>Talon.One's website climbed the most, from place 454,568 to 177,230, with 86 ads. Braze showed about 900 and gained 23%. With eleven vendors this is a sign, not a proof.</p><p class="fine">Reach is the place on the Tranco list of popular sites, December 2025 and December 2026. Braze and OneSignal rank high partly because their code runs inside other apps.</p></div>
<div class="figure">{chart(lambda w: C.reach(w), 660)}</div></section>
<section class="wrap" id="profiles"><div class="rule"><h2>Eleven profiles</h2><p>The first line of each is the front page in autumn 2023, the second is the latest copy, both in my own words.</p></div>
<form class="filters" id="sells" aria-label="Filter the profiles"><label>What they sell<select name="sells">{options([(s, s) for s in ("Messages", "Loyalty", "Promotions and loyalty")], 'All')}</select></label></form>
<ul class="profiles">{''.join(cards)}</ul></section>
<section class="wrap finding"><div class="text"><h2>And how loud are the money apps?</h2><p>Google ads in Malaysia. Boost had shown the most ads of all, and none in the last 90 days, before its wallet stopped on 15 December.</p><p class="fine">Google Ads Transparency Center, read by hand on {day(F['today'])}. Google only: no social media, television or events.</p></div>
<div class="figure"><table class="plain-table"><thead><tr><th scope="col">Platform</th><th scope="col">Ads at any time</th><th scope="col">Last 90 days</th></tr></thead><tbody>{table}</tbody></table></div></section>"""
    page("partners", "Solution partners", "How eleven vendors of loyalty, referral and message tools present themselves, advertise and sell, and one question to ask each.", body)


def reports():
    inside = {
        "weekly": "For the team, every Monday. What happened, what to do, which dates are close, and what I could not find out.",
        "monthly": "For managers. One page with the summary and the steps for January, then three pages of evidence.",
        "deck": "For a meeting of twelve minutes. Native charts that you can edit, and what to say on each slide.",
        "excel": f"The working file: {F['changes']} changes, {F['campaigns']} campaigns, drop-down lists, and weekly and monthly reports that follow the date you type. It opens in Google Sheets too.",
        "dashboard": "For questions nobody planned. Click a bank and every chart follows. The data stays in your browser.",
    }
    verb = {"weekly": "Open the PDF", "monthly": "Open the PDF", "deck": "Download the slides", "excel": "Download the file", "dashboard": "Open the dashboard"}
    size = {"weekly": (420, 594), "monthly": (420, 594)}
    cards = "".join(f'<li class="{k}"><a href="{href}" tabindex="-1" aria-hidden="true"><img src="/img/{k}.webp" alt="" width="{size.get(k, (760, 428))[0]}" height="{size.get(k, (760, 428))[1]}"></a><div><h2>{t}</h2><p>{inside[k]}</p><p><a href="{href}">{verb[k]}</a></p></div></li>' for k, t, _, href in REPORTS)
    ends = Counter(c["end"] for c in CAMP if c["live"] == "1")["2026-12-31"]
    body = f"""<div class="wrap intro"><h1>One week, told in three lengths</h1><p>The same facts for a chat message, a meeting and a desk. People read what fits the moment they have.</p></div>
<section class="wrap lengths"><div><h2>Ten seconds</h2><p>Boost's wallet is coming back in steps, but QR payments and transfers are still off. Keep a second way to pay on the page.</p></div>
<div><h2>One minute</h2><p>Boost began to reopen its wallet on 25 December, ten days after a security stop. GXBank doubled the balance that earns its bonus to RM100,000, so it now wants larger savers. Credit limits have become the new headline: RM150,000 at GXBank, RM100,000 at Ryt Bank. On 31 December {ends} offers end on the same day. We should check them on 5 January and tell partners first.</p></div>
<div><h2>Ten minutes</h2><p>The two-page digest has the before and after of each change, the dates ahead and the open questions.</p><p><a href="/files/weekly-digest-2026-w52.pdf">Open the digest</a></p></div></section>
<section class="wrap"><ul class="library-shelf">{cards}</ul></section>"""
    page("reports", "Reports", "A weekly digest, a monthly report, a briefing with speaker notes, an Excel tracker and a live dashboard, all on the same real data.", body)


def build():
    changes()
    campaigns()
    partners()
    reports()
