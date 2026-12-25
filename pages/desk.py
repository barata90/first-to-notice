"""The library (a searchable knowledge base) and the page about the method."""

from .kit import BY_ID, CAMP, LOG, NAME, PLAYERS, REPO, C, F, chart, day, esc, page, short, slug

# What I would tell a colleague about each platform before a first meeting.
READING = {
    "gxbank": "The most active in the log. It has the customers and now looks for borrowers and larger balances. It announces most changes on a notices page, often weeks ahead. Read that page first.",
    "ryt": "Built around an AI assistant, and its rewards teach people to use it. Offers change every few weeks. In June 2026 the terms page showed the new rate while the savings page still showed the old one.",
    "aeon": "A bank next to a shopping group. Rewards send people to its shops and partners, mostly by stamp card. Promotions end every quarter and are usually renewed.",
    "boost": "A wallet and a bank under one name. The bank carries the 6% offer. The wallet was suspended on 15 December 2026 and began to return on 25 December.",
    "tng": "The wallet with the most app ratings here. It opened its offers to the web in June 2026, so they can be read without the app. Travel is the biggest theme.",
    "setel": "Fuel first. The public fuel subsidy became its main message in October 2025. Its release notes say something new more often than any other app here.",
    "bigpay": "Calls itself a wallet since November 2025, and personal loans have left the menu. No Google ads in Malaysia were found.",
    "boostbank": "The bank app of Boost. Its release notes rarely say what is new, so watch the website.",
    "mae": "The app of the biggest bank. Not on the watch list for web pages, because the site could not be read by the script. Release notes only.",
    "shopeepay": "Release notes repeat the same line. Nothing to learn there: look inside the shopping app.",
    "kaf": "A smaller digital bank. Few ratings yet, and release notes that say little.",
}

TRENDS = [
    ("Credit is the next contest", "Trend", "GXBank opens its loan page with RM150,000, Ryt Bank with RM100,000. BigPay stepped back. Savings offers bring people in, credit pays the bills.", ["GX-17", "RY-07", "BP-01"]),
    ("Basic rates fall while banners rise", "Trend", "Three banks publish a rate for customers who do nothing. It fell at all three. Every higher banner since 2025 has a wait, a task or a new-money rule.", ["RY-01", "GX-01", "AE-03"]),
    ("Rewards moved behind a first use", "Trend", "A referral now pays after a transfer, a tank of fuel or a first loan. Sign-ups alone are no longer worth much.", ["RY-04", "SE-03", "GX-18"]),
    ("Banks sell inside other wallets", "Trend", "GXBank's credit line is offered inside the Touch 'n Go wallet. Look for the same product in other apps.", ["GX-21"]),
    ("Public policy moves private apps", "Trend", "The fuel subsidy gave Setel its best reason to be installed. Follow policy dates like campaign dates.", ["SE-01"]),
    ("Wallets handle real shopping now", "Market", f"An average e-money payment was RM{F['emoney']['rm_2019'] / F['emoney']['tx_2019']:.0f} in 2019 and RM{F['emoney']['rm_2025'] / F['emoney']['tx_2025']:.0f} in 2025. The number of payments tripled to {F['emoney']['tx_2025'] / 1e9:.1f} billion.", []),
    ("Partner messages converge on agents", "Partners", f"{F['vendor_now']['agent']} of 11 vendors use the word on the front page. RCS messages went from none to {F['vendor_now']['rcs']}.", []),
]
GUIDES = [
    ("Read a savings offer", "Find four things before the rate: how long, how much, what you must do, and what happens after. Then turn it into ringgit for one amount and one length of time."),
    ("Read a referral offer", "Write down who gets paid, how much, after which action, and whether the amount is certain. 'Up to' means a draw. Ask for the average."),
    ("Put a date on a change", "Use the date in the terms or in a notice if there is one. Otherwise note two dates: the last copy with the old text and the first with the new. The truth is in between."),
    ("Tell a test from a decision", "A small step within weeks, like RM95 to RM99, is usually a test. A notice with a start date weeks ahead is a decision."),
    ("Read a release note", "Skip the ones that repeat. A note that names a feature, a rate or a partner is dated evidence, and often earlier than the website."),
    ("Judge an ad count", "A count shows effort, not effect. Compare it with something the vendor cannot buy directly, such as website popularity or customers you can call."),
    ("Score the impact", "5 if most customers earn less, pay more or lose the service. 4 for a new product or new terms for a large group. 3 if one group notices. 2 for a small step. 1 for words only."),
    ("Write the entry", "One line for what changed, with before and after. One line for why it matters. One line for what to do. If there is nothing to do, the entry can wait."),
]
WORDS = [
    ("Base and bonus rate", "The base is paid to everyone. The bonus needs a task, a wait or new money. Adverts show the sum."),
    ("DuitNow", "Malaysia's shared system for instant transfers and QR payments between banks and wallets."),
    ("E-money", "Money stored in a wallet or card. It is not a bank deposit."),
    ("New money", "Money that comes from another bank after a set date. Moving your own balance around does not count."),
    ("Overnight policy rate", "The rate set by Bank Negara Malaysia, 2.75% since 9 July 2025. A savings rate far above it is a marketing cost."),
    ("PIDM", "The public insurer of deposits. It covers up to RM250,000 for each depositor at each member bank."),
    ("RCS", "Text messages with pictures, buttons and a checked sender. The successor of SMS for companies."),
    ("Stamp card", "Do the same thing a few times and get a reward. It teaches a habit and costs little until the card is full."),
    ("Agentic", "Software that plans and carries out several steps by itself. In adverts it can also mean a chat window."),
    ("Soft launch", "A product that appears in a menu before anyone announces it. The menu is the first sign."),
]
SOURCES = [
    ("Common Crawl", "Older copies of public pages", "Monthly", "High. Each record has a date and a fingerprint.", "Comes by about once a month, and misses pages."),
    ("Live pages", "Today's text of the watched pages", "Weekly", "High for what is on the page that day.", "Read only where the site allows robots."),
    ("App Store version history", "Release notes with dates", "Weekly", "High for dates, low for detail.", "Last 25 versions. iPhone only."),
    ("GXBank notices", "Changes of terms, with start dates", "Weekly", "High. The bank's own words.", "One bank only."),
    ("Google Ads Transparency Center", "Who advertises, and how much", "Monthly", "Good. Large numbers are rounded.", "Google only. Read by hand."),
    ("Tranco list", "Popularity of websites", "Monthly", "Good for direction.", "Counts traffic from code inside other apps."),
    ("Bank Negara Malaysia", "Policy rate and payment figures", "Monthly", "High. Official.", "Payment figures arrive months later: June 2026 is the latest."),
    ("Press", "The Boost suspension", "When needed", "Good when two titles agree.", "Lowyat.NET, 16 December. Malay Mail and SoyaCincau, 25 December."),
]


def refs(ids):
    return "" if not ids else "<p>" + "".join(f'<a href="/changes#{i}">{esc(BY_ID[i]["title"])}</a>' for i in ids) + "</p>"


def note(title, tag, body, extra="", words=""):
    return f'<li id="{slug(title)}" data-tag="{tag}"><p class="tag">{tag}</p><div><h3>{esc(title)}</h3>{body}{extra}</div></li>'


def profile(k):
    a = F["apps"][k]
    mine = [r for r in LOG if r["who"] == k]
    live = sum(c["who"] == k and c["live"] == "1" for c in CAMP)
    ads = F["player_ads"].get(k)
    facts = [("In the log", f"{len(mine)} changes" if mine else "Release notes only"), ("App Store rating", f"{a['rating']} from {a['ratings']:,} ratings"), ("Release notes with news", f"{a['useful']} of {a['notes']}")]
    if live:
        facts.insert(1, ("Offers running", str(live)))
    if ads and ads[1] is not None:
        facts.append(("Google ads, 90 days", str(ads[1])))
    dl = "".join(f"<div><dt>{x}</dt><dd>{y}</dd></div>" for x, y in facts)
    newest = f'<p>Latest: <a href="/changes#{mine[0]["id"]}">{esc(mine[0]["title"])}</a>, {short(mine[0]["when"])}.</p>' if mine else ""
    return note(NAME[k], "Platform", f"<p>{esc(READING[k])}</p><dl>{dl}</dl>{newest}")


def library():
    items = [profile(k) for k in PLAYERS]
    items += [note(t, tag, f"<p>{esc(b)}</p>", refs(ids)) for t, tag, b, ids in TRENDS]
    items += [note(t, "Guide", f"<p>{esc(b)}</p>") for t, b in GUIDES]
    items += [note(t, "Word", f"<p>{esc(b)}</p>") for t, b in WORDS]
    items += [note(t, "Source", f"<p>{esc(use)}. {esc(trust)}</p><p>Limit: {esc(limit)}</p><p>Read: {often.lower()}.</p>") for t, use, often, trust, limit in SOURCES]
    tags = ["Platform", "Trend", "Market", "Partners", "Guide", "Word", "Source"]
    plural = {"Platform": "Platforms", "Trend": "Trends", "Market": "Market", "Partners": "Partners", "Guide": "Guides", "Word": "Words", "Source": "Sources"}
    pick = "".join(f'<label><input type="radio" name="tag" value="{t}"><span>{plural[t]}</span></label>' for t in tags)
    body = f"""<div class="wrap intro"><h1>The library</h1><p>{len(items)} short notes: who is who, what is going on, how to read an offer, what the words mean and how far each source can be trusted. Search first, ask later.</p></div>
<section class="wrap"><form class="search" id="find" role="search"><label for="q">Search the notes</label><input type="search" id="q" placeholder="referral, RCS, Boost, how to date a change" autocomplete="off">
<fieldset><legend class="sr">Kind of note</legend><div class="pick"><label><input type="radio" name="tag" value="" checked><span>All</span></label>{pick}</div></fieldset></form>
<p class="count" id="count" role="status">{len(items)} notes</p><h2 class="sr">Notes</h2><ul class="notes" id="notes">{''.join(items)}</ul><p id="none" hidden>Nothing found. Try one word, or a platform name.</p></section>
<section class="wrap finding"><div class="text"><h2>The market behind it</h2><p>Million transactions a month. E-money and DuitNow grew by {100 * (F['emoney']['h1_2026'] / F['emoney']['h1_2025'] - 1):.0f}% and {100 * (F['duitnow']['h1_2026'] / F['duitnow']['h1_2025'] - 1):.0f}% in the first half of 2026 against a year before.</p><p class="fine">Bank Negara Malaysia through data.gov.my, until June 2026.</p></div><div class="figure">{chart(C.market, 660)}</div></section>"""
    page("library", "Library", "A searchable knowledge base on Malaysian money apps: platform profiles, trends, guides, words and a register of sources.", body)


SKILLS = [
    ("Watch competitors' pages, journeys and terms", "Changes in products, page layouts, sign-up steps, campaign mechanics and business terms, each with a before and an after.", [("/changes", "Change log")]),
    ("Track promotions, loyalty and referral rewards", f"{F['campaigns']} offers with goal, mechanic, reward, start and end. Events, stamp cards, draws and referrals have their own labels. Notifications can only be seen from outside through release notes and the channels that vendors sell.", [("/campaigns", "Campaigns")]),
    ("Understand solution partners", "Message, way in, ads, reach and position of eleven vendors, with a question to ask each.", [("/partners", "Solution partners")]),
    ("Research the market and keep it findable", "Trends, key players, new features and official figures, in short notes with a search box.", [("/library", "Library"), ("/report#market", "Market page")]),
    ("Report every week and every month", "A weekly digest, a monthly report with a summary for managers, and trackers behind them.", [("/reports", "Reports")]),
    ("Excel and Google Sheets", "A working tracker with more than 4,000 live formulas, drop-down lists, colour rules, and reports that follow one date.", [("/files/market-tracker.xlsx", "Excel tracker")]),
    ("Write and present in clear English", "The same news in ten seconds, one minute and ten minutes. A briefing with notes for the speaker.", [("/reports", "Three lengths"), ("/files/stakeholder-briefing.pptx", "Slides")]),
    ("Think commercially", "Each entry says why it matters and what to do. A calculator turns banners into ringgit.", [("/campaigns#rate-check", "Calculator")]),
    ("Care about detail", "Two dated copies behind every entry, and tests that compare every figure on this site with the data.", [("/changes", "Open any proof")]),
    ("Keep recurring deadlines", "A script reads the pages every Monday morning and drafts a list. A person checks it and decides.", [(f"{REPO}/actions", "Weekly run")]),
    ("Handle business information with care", "Public notes and inside information never share a file. The rules are below.", [("#discretion", "Discretion")]),
    ("Analyse data", "Python, SQL and a dashboard in NusaBI, the browser-based analysis tool I wrote.", [("/report", "Dashboard")]),
]


def method():
    skills = "".join(f'<li><h3>{t}</h3><p>{d}</p><p>{"".join(f"<a href={chr(34)}{h}{chr(34)}>{n}</a>" for h, n in links)}</p></li>' for t, d, links in SKILLS)
    week = [("Monday, 8:30", "The script has read the watched pages. I open its draft and check every line on the live page."), ("Monday, 11:00", "Real changes go into the log with an impact score. Anything with a 5 goes to the team at once."), ("Tuesday", "New offers and new end dates go into the calendar. I read the terms, not only the banner."), ("Wednesday", "Solution partners: front pages, ads, and one deeper look at a single vendor."), ("Thursday", "Write the digest. Cut what nobody would act on. A second reader checks the numbers."), ("Friday", "Send it, answer questions, file the notes in the library."), ("First Monday of the month", "Monthly report, with the month before next to it.")]
    plan = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in week)
    body = f"""<div class="wrap intro"><h1>How I work</h1><p>Notice early, prove it, say what it means, and suggest a step. The tools do the reading. The judgement is mine.</p></div>
<section class="wrap"><div class="rule"><h2>Which skill is where</h2><p>What a market intelligence role usually asks for, and where this project shows it.</p></div><ul class="skills">{skills}</ul></section>
<section class="wrap"><div class="rule"><h2>A normal week</h2></div><dl class="week">{plan}</dl></section>
<section class="wrap" id="discretion"><div class="rule"><h2>Discretion</h2></div><div class="cols"><ul class="read"><li><b>Only what anyone can open.</b> No login, no fake account, no pretending to be a customer.</li><li><b>Robots rules count.</b> If a site asks scripts to stay out, the script stays out, and I read by hand or not at all.</li><li><b>No personal data.</b> Names, faces and complaints of customers are not collected.</li></ul>
<ul class="read"><li><b>Facts, not copies.</b> The log holds numbers, dates and my own words. The full text of a page is never published.</li><li><b>Inside stays inside.</b> At work, partner terms, budgets and plans would live in a separate file with named readers, and never next to public notes.</li><li><b>Say how sure.</b> If a page could not be read, the report says so.</li></ul></div></section>
<section class="wrap"><div class="rule"><h2>How sure is it?</h2></div><div class="cols"><div><p>The log compares {F['archived_pages']:,} archived pages from {F['crawls']} crawls with the live pages of {day(F['today'])}. An entry needs two dated copies: the last with the old text and the first with the new. One command fetches both records again and checks them:</p><pre><code>python -m watch.verify RY-01</code></pre></div>
<ul class="read"><li>The archive passes by about once a month. A change can be older than the day I saw it.</li><li>Boost's pages were rarely archived between May 2024 and October 2025, so early Boost campaigns are missing.</li><li>AEON Bank shows end dates but few start dates. The start is the day I first saw the offer.</li><li>The impact score is my judgement, with a written rule. Two people would differ on some entries.</li></ul></div></section>
<section class="wrap"><div class="rule"><h2>How it was built</h2></div><div class="cols"><p>The collection and the checks are Python. The site is plain HTML, CSS and JavaScript, without a framework. The dashboard is NusaBI, which runs a database inside your browser. I built this project with an AI coding assistant.</p><p><a href="{REPO}">Read the code</a><a href="https://nusabi.vercel.app">Try NusaBI with your own data</a></p></div></section>"""
    page("method", "How I work", "The routine, the rules on discretion, the limits of the data, and where each market intelligence skill can be seen in this project.", body)


def build():
    library()
    method()
