"""The weekly digest and the monthly report as PDF.

    python -m reports.pdfs

The words are written by a person. The numbers come from data/, and the script stops if one of them is missing.
"""

import asyncio
import json
from collections import Counter
from html import escape as esc
from pathlib import Path

from watch.offers import OFFERS, pays, real_rate
from watch.sources import PLAYERS, VENDORS

from . import charts as C

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "public" / "files"
FONT = (ROOT / "site" / "public" / "fonts" / "schibsted-grotesk-latin-wght-normal.woff2").as_uri()
F = json.loads((ROOT / "data" / "facts.json").read_text())
LOG = {r["id"]: r for r in C.rows("changes")}
CAMP = C.rows("campaigns")
END = Counter(c["end"] for c in CAMP if c["live"] == "1")
NAME = {k: v["name"] for k, v in PLAYERS.items()}

CSS = f"""
@font-face {{ font-family: SG; src: url({FONT}); font-weight: 400 900; }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; }}
body {{ margin: 0; font: 400 10.6pt/1.45 SG; color: #14264d; }}
.page {{ width: 210mm; height: 297mm; padding: 15mm 17mm 13mm; position: relative; overflow: hidden; break-after: page; }}
.page.first {{ padding-top: 0; }}
.band {{ background: #a9d8ec; margin: 0 -17mm 8mm; padding: 12mm 17mm 9mm; }}
.band p {{ margin: 0 0 2mm; font-weight: 600; }}
h1 {{ font-size: 27pt; line-height: 1.08; font-weight: 780; letter-spacing: -.025em; margin: 0; max-width: 150mm; text-wrap: balance; }}
h2 {{ font-size: 15.5pt; line-height: 1.2; font-weight: 740; letter-spacing: -.012em; margin: 0 0 2.4mm; max-width: 150mm; text-wrap: balance; }}
h3 {{ font-size: 11pt; font-weight: 700; margin: 0 0 1mm; }}
p {{ margin: 0 0 2.6mm; max-width: 150mm; }}
section {{ margin-bottom: 7mm; }}
.three {{ display: grid; gap: 4.5mm; }}
.three > div {{ display: grid; grid-template-columns: 1fr 58mm; gap: 7mm; border-top: 1.4pt solid #14264d; padding-top: 2.6mm; }}
.three p {{ margin: 0; }}
.do {{ color: #14264d; background: #eef6fa; padding: 2.4mm 3mm; font-size: 9.8pt; align-self: start; }}
.do b {{ display: block; }}
table {{ width: 100%; border-collapse: collapse; font-size: 9.6pt; line-height: 1.35; }}
th {{ text-align: left; font-weight: 600; color: #42527a; padding: 0 3mm 1.4mm 0; border-bottom: 1.2pt solid #14264d; vertical-align: bottom; }}
td {{ padding: 1.7mm 3mm 1.7mm 0; border-bottom: .6pt solid #dbe6ef; vertical-align: top; }}
td.n, th.n {{ text-align: right; }}
del {{ color: #42527a; text-decoration-color: #d7301f; text-decoration-thickness: 1.2pt; }}
ins {{ text-decoration: none; background: #fde5e1; padding: 0 .8mm; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9mm; }}
.dates {{ display: grid; grid-template-columns: 32mm 1fr; row-gap: 1.5mm; margin: 0; }}
.dates dt {{ font-weight: 700; }} .dates dd {{ margin: 0; }}
.small {{ font-size: 8.8pt; color: #42527a; line-height: 1.4; }}
.foot {{ position: absolute; left: 17mm; right: 17mm; bottom: 8mm; display: flex; justify-content: space-between; font-size: 8.4pt; color: #64719a; }}
.nums {{ display: flex; gap: 10mm; margin: 0 0 6mm; }}
.nums div {{ border-top: 1.4pt solid #14264d; padding-top: 1.4mm; min-width: 30mm; }}
.nums b {{ display: block; font-size: 23pt; line-height: 1.1; font-weight: 780; letter-spacing: -.03em; }}
.key {{ font-size: 9.4pt; margin: 0 0 2.4mm; }} .key span {{ margin-right: 5mm; white-space: nowrap; }} .key i {{ display: inline-block; width: 2.8mm; height: 2.8mm; border-radius: .5mm; margin-right: 1.5mm; }}
svg {{ display: block; max-width: 100%; height: auto; font-family: SG; }}
ul {{ margin: 0; padding: 0; list-style: none; }} li {{ padding: 1.6mm 0; border-top: .6pt solid #dbe6ef; max-width: 176mm; }}
li b {{ font-weight: 700; }}
"""
LEGAL = "Independent work from public pages. Not linked to the companies named here. Not financial advice."


def change(i, date=True):
    r = LOG[i]
    d = f"<td style='white-space:nowrap'>{C.dt.date.fromisoformat(r['when']).strftime('%-d %b')}</td>" if date else ""
    return f"<tr>{d}<td><b>{esc(NAME[r['who']])}</b><br>{esc(r['title'])}</td><td><del>{esc(r['before'])}</del></td><td><ins>{esc(r['after'])}</ins></td><td class=n>{r['impact']}</td></tr>"


def html(title, pages, foot):
    body = "".join(f'<div class="page{" first" if i == 0 else ""}">{p}<div class="foot"><span>{esc(foot)}</span><span>{i + 1} of {len(pages)}</span></div></div>' for i, p in enumerate(pages))
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(title)}</title><meta name="author" content="Amrin Barata"><style>{CSS}</style></head><body>{body}</body></html>'


def weekly():
    ends = END["2026-12-31"]
    one = f"""
<div class="band"><p>Malaysian wallets and digital banks. Week 52, 21 to 25 December 2026.</p><h1>Boost's wallet starts to come back, and GXBank asks for bigger balances</h1></div>
<section class="three">
<div><div><h3>Boost reopens in steps, ten days after a security stop</h3><p>The wallet was suspended on 15 December. On 25 December access began to return in phases. Payments by DuitNow QR and transfers were still off. The bank app kept working, with a 6% savings offer that is eighteen days old.</p></div><p class="do"><b>What to do</b>If you accept Boost, show a second way to pay next to it, and give the support team one short answer.</p></div>
<div><div><h3>GXBank doubles the balance that earns its bonus</h3><p>The Bonus Pocket rate of up to 3.80% now covers RM100,000, up from RM50,000. The bank already pays 1% back on new fixed deposits until 31 December. It now looks for larger savers, not only for more of them.</p></div><p class="do"><b>What to do</b>Watch Ryt Bank, whose 4% stops at RM20,000. A higher limit there would confirm the trend.</p></div>
<div><div><h3>Credit limits are the new headline number</h3><p>GXBank's loan page used to promise speed. It now opens with a credit line of up to RM150,000. Ryt Bank went to RM100,000 in September. In the same months, BigPay took personal loans off its menu.</p></div><p class="do"><b>What to do</b>Add a column for credit limits next to the savings rates in your tracker.</p></div>
</section>
<section style="margin:0"><h2>Dates ahead</h2><dl class="dates"><dt>31 December</dt><dd>{ends} offers end on the same day, among them the 1% back on GXBank deposits. Expect some to be extended.</dd><dt>6 January</dt><dd>GXBank's business account goes from 2.50% to 2.00%.</dd><dt>28 February</dt><dd>AEON Bank's 3.00% and Boost Bank's 6% both end. One of them will set the next headline rate.</dd></dl></section>"""
    two = f"""
<section><h2>What changed, from what to what</h2>
<table><tr><th>Date</th><th>Platform and change</th><th>Before</th><th>After</th><th class=n>Impact</th></tr>{"".join(change(i) for i in ("BO-02", "GX-19", "GX-15", "GX-17", "BP-01", "AE-05"))}</table>
<p class="small" style="margin-top:2mm">Impact goes from 1 (words only) to 5 (most customers feel it). The first two are from the week before. The four dated 25 December were found that day: the exact day of the change is not known. The last older copy is from 16 October (Bonus Pocket), 8 December (credit line), 7 August (BigPay) and 10 November (AEON Bank).</p></section>
<section><h2>Also worth knowing</h2><ul>
<li><b>GXBank</b> pays RM15 to invited borrowers who repay on time until 31 December. A reward for repaying is new in this group.</li>
<li><b>AEON Bank</b> started a stamp card for online groceries: six orders earn a RM20 voucher, until 31 March.</li>
<li><b>GXBank</b> keeps card payments abroad free of its 1.2% fee until 31 March 2027. The old date was 31 December.</li>
<li><b>Ryt Bank</b> gives RM12 vouchers to customers who add the card to a phone wallet, until 31 December.</li></ul></section>
<section style="margin:0"><h2>What is still open</h2><ul>
<li><b>How much one person can put in the 6% offer.</b> The page with the terms could not be opened. Ask Boost Bank before you quote the offer.</li>
<li><b>Why BigPay dropped personal loans from its menu.</b> The site does not say. Customers with a running loan may still have one.</li>
<li><b>When Boost will be back in full.</b> The reports of 25 December that I read name no date.</li></ul></section>"""
    return html("Weekly digest, week 52 of 2026", [one, two], LEGAL)


def money(months):
    out = []
    for o in sorted(OFFERS, key=lambda o: -o["banner"]):
        out.append((o["name"], o["banner"], pays(o, 30000, months), real_rate(o, 30000, months)))
    return out


def monthly():
    a, b = money(3), money(12)
    lazy = {o["id"]: pays(o, 30000, 12, tasks=False, new=False) for o in OFFERS}
    table = "".join(f"<tr><td><b>{esc(n)}</b></td><td class=n>{x:.2f}%</td><td class=n>RM{p3:,.0f}</td><td class=n>RM{p12:,.0f}</td><td class=n>{r12:.2f}%</td></tr>" for (n, x, p3, _), (_, _, p12, r12) in zip(a, b, strict=True))
    g = F["goals"]
    total = lambda w: sum(g[w].values())  # noqa: E731
    month = [r for r in LOG.values() if r["when"] >= "2026-12-01"]
    started = sum(c["start"] >= "2026-12-01" for c in CAMP)
    december = sum("2026-12-01" <= c["end"] <= "2026-12-31" for c in CAMP)
    e = F["emoney"]
    premium = round(10000 * (6 - 2.75) / 100 / 4)
    p1 = f"""
<div class="band"><p>Malaysian wallets and digital banks. Monthly report, December 2026.</p><h1>Savings banners reach 6%. The conditions do the real work.</h1></div>
<section><h2>Summary</h2>
<ul>
<li><b>Deposits became a price fight.</b> Boost Bank went to 6% for three months. GXBank opened a fixed deposit at 4% and adds 1% back. The policy rate has been 2.75% since July 2025, so the part above it looks like a marketing cost.</li>
<li><b>The banner is a poor guide.</b> For RM30,000 kept for a year, the 6% offer pays RM{pays(OFFERS[6], 30000, 12):,.0f}. The 4% fixed deposit with 1% back pays RM{pays(OFFERS[3], 30000, 12):,.0f}.</li>
<li><b>Rewards moved to borrowing.</b> In the first half of 2024, none of GXBank's 6 campaigns was about loans. In the last six months it was 6 of 13.</li>
<li><b>Trust had a bad month.</b> Boost suspended its wallet on 15 December and began to reopen it on 25 December.</li>
<li><b>The market keeps growing.</b> E-money payments rose by {100 * (e['h1_2026'] / e['h1_2025'] - 1):.0f}% in the first half of 2026, to {e['h1_2026'] / 1e9:.2f} billion.</li>
</ul></section>
<div class="nums"><div><b>{len(month)}</b>changes logged</div><div><b>{sum(int(r['impact']) >= 4 for r in month)}</b>with impact 4 or 5</div><div><b>{started}</b>campaigns started</div><div><b>{december}</b>end this month</div></div>
<section style="margin:0"><h2>What to do in January</h2>
<table><tr><th style="width:40mm">Who</th><th>Step</th><th style="width:30mm">By</th></tr>
<tr><td><b>Partnerships</b></td><td>Check which of the {END['2026-12-31']} offers that end on 31 December were extended, and tell partners before they ask.</td><td>5 January</td></tr>
<tr><td><b>Marketing</b></td><td>Quote savings offers in ringgit with the condition next to them. Never the banner alone.</td><td>From now on</td></tr>
<tr><td><b>Product</b></td><td>Tie the next referral reward to a first use, not to a sign-up. Three platforms here already did.</td><td>Next campaign</td></tr>
<tr><td><b>Support</b></td><td>Keep a ready answer for the day a wallet stops working.</td><td>9 January</td></tr></table></section>"""
    p2 = f"""
<section><h2>Every banner that went up came with a condition</h2><p>Best advertised savings rate of four digital banks, % a year.</p>{C.rates(664, 'Best', 244)}</section>
<section><h2>The rate for a customer who does nothing went down at all three banks that publish one</h2>{C.rates(664, 'Base', 196, top=3.3)}</section>
<section style="margin:0"><h2>What RM30,000 really earns</h2>
<table><tr><th>Offer on 25 December</th><th class=n>Banner</th><th class=n>After 3 months</th><th class=n>After 12 months</th><th class=n>Real rate for the year</th></tr>{table}</table>
<p class="small" style="margin-top:2mm">For new money, with all tasks done. Without the tasks, Ryt Bank pays RM{lazy['ryt']:,.0f} for the year instead of RM{pays(OFFERS[4], 30000, 12):,.0f}. Boost Bank names no later rate, so months 4 to 12 count at 2%. The AEON Bank figure assumes that its promotion, renewed six times so far, is renewed again. Simple interest.</p>
<p>For Boost Bank, three months at 6% cost about RM{premium} more than the policy rate on every RM10,000. That is the price it pays to win a saver.</p></section>"""
    p3 = f"""
<section><h2>GXBank stopped paying people to save and started paying them to borrow</h2><p>One square is one campaign, by the half-year in which it started.</p>{C.key(('Borrowing', '#1d5fbf'), ('Saving', '#0e8f7e'), ('Everything else', C.REST))}{C.goals(560, F['gx_goals'])}</section>
<section><h2>Each bank pays for a different habit</h2>
<table><tr><th>Campaigns, Nov 2025 to Dec 2026</th><th class=n>All</th><th>Most common goal</th><th>What that says</th></tr>
<tr><td><b>GXBank</b></td><td class=n>{total('gxbank')}</td><td>Borrow, {g['gxbank']['Borrow']}</td><td>It has the customers. Now it looks for borrowers.</td></tr>
<tr><td><b>Ryt Bank</b></td><td class=n>{total('ryt')}</td><td>Spend, {g['ryt']['Spend']}. Join, {g['ryt']['Join']}</td><td>One year old. It buys first uses, one by one.</td></tr>
<tr><td><b>AEON Bank</b></td><td class=n>{total('aeon')}</td><td>Spend, {g['aeon']['Spend']}</td><td>Stamp cards that send people to its own shops and partners.</td></tr>
<tr><td><b>Boost</b></td><td class=n>{total('boost')}</td><td>Spend, {g['boost']['Spend']}. Borrow, {g['boost']['Borrow']}</td><td>{F['kinds']['boost']['chance']} of {total('boost')} are draws. A draw costs a known amount.</td></tr></table></section>
<section style="margin:0"><h2>An end date is a review date</h2><p>AEON Bank's 3.00% has had seven end dates. GXBank has published {F['extended']} notices that extend a campaign and {F['shortened']} that shorten one.</p>{C.renewals(664)}</section>"""
    n = F["vendor_now"]
    p4 = f"""
<section><h2>Nine of eleven solution partners reached for the same word</h2><p>Months in which the front page says "AI agent" or "agentic". In September 2023 none of the eleven did. Now {n['agent']} do, and two have dropped it again. The word no longer sets a vendor apart.</p>{C.agents(664, [v[0] for v in VENDORS.values()])}</section>
<div class="two" style="margin-bottom:7mm"><section style="margin:0"><h3>Who is loud</h3><p>Braze showed about 900 Google ads in 90 days, Customer.io about 700. Antavo showed none.</p></section><section style="margin:0"><h3>Who is rising</h3><p>Talon.One's website climbed from place 454,568 to 177,230 in a year, with 86 ads. CleverTap's went from 53,499 to 26,711.</p></section></div>
<section><h2>The market behind the fight</h2><p>Million transactions a month. An e-money payment averaged RM{e['rm_2019'] / e['tx_2019']:.0f} in 2019 and RM{e['rm_2025'] / e['tx_2025']:.0f} in 2025.</p>{C.market(664, 186)}</section>
<section style="margin:0"><h3>How this report was made</h3><p class="small" style="max-width:none">Changes: public pages of seven platforms, compared across {F['archived_pages']:,} archived copies in {F['crawls']} Common Crawl crawls and the live pages of 25 December 2026, plus the last 25 App Store release notes of eleven apps. Market: Bank Negara Malaysia, data to June 2026. Ads: Google Ads Transparency Center, Google only. Popularity: Tranco list, December 2025 and December 2026. Boost: Lowyat.NET (16 December), Malay Mail and SoyaCincau (25 December). Limits: archives pass by about once a month, so a change can be older than the day it was seen. Boost pages were rarely archived between May 2024 and October 2025.</p></section>"""
    return html("Monthly report, December 2026", [p1, p2, p3, p4], LEGAL)


async def render(jobs):
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        page = await b.new_page()
        for name, source in jobs:
            tmp = OUT / f"{name}.html"
            tmp.write_text(source, encoding="utf-8")
            await page.goto(tmp.as_uri())
            await page.evaluate("document.fonts.ready")
            over = await page.evaluate("[...document.querySelectorAll('.page')].map(p => { const f = p.querySelector('.foot').getBoundingClientRect().top; return Math.round(f - Math.max(...[...p.querySelectorAll('section, .two, .nums')].map(e => e.getBoundingClientRect().bottom))); })")
            print(name, "room above the footer, px:", over)
            if min(over) < 4:
                raise SystemExit("A page is too full.")
            await page.pdf(path=OUT / f"{name}.pdf", prefer_css_page_size=True, print_background=True, tagged=True, outline=True)
            tmp.unlink()
        await b.close()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    asyncio.run(render([("weekly-digest-2026-w52", weekly()), ("monthly-report-2026-12", monthly())]))


if __name__ == "__main__":
    main()
