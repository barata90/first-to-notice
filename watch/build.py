"""Turn the cache and the log into the tables in data/ and the numbers on the site.

    python -m watch.build
"""
import collections
import csv
import datetime as dt
import json
import re
from pathlib import Path

from .campaigns import GOALS, R
from .collect import CACHE, clean
from .log import E
from .offers import OFFERS, pays, real_rate
from .sources import PLAYER_ADS, PLAYERS, VENDOR_ADS, VENDORS

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TODAY = "2026-12-25"
WINDOW = ("2025-11-01", "2026-12-31")  # all four banks are covered in these fourteen months
BANKS = ("gxbank", "ryt", "aeon", "boost")

TNG = [
    ("Invest and borrow", r"flexicredit|cashloan|bizcash|asnb|principal|webull|ctos|credit score|sspn|e-mas"),
    ("Insurance", r"insur|aia|zurich|allianz|protect|takaful|walletsafe|medical|critical|healthcare|a-life|renewal|safetrip"),
    ("Sending money home", r"remit|bkash|esewa|nepal|send money|salary|বেত|নগদ|नेपाल|পাঠ|ထုတ်"),
    ("Transport and parking", r"park |parking|rfid|lpr|reload and ride|rapid|petrol|caltex|lalamove|trevo|ride into|business account"),
    ("Points and vouchers", r"goreward|collect \dx|points|lucky|winner|goyang|quiz|challenge|smarter than|99%|durian|musang|redeem|voucher|win 1k|hunt|backrooms|anniversary"),
    ("Travel and paying abroad", r"travel|oversea|china|thai|singap|japan|korea|hong kong|maca[ou]|indonesia|saudi|umrah|qris|trip|esim|flight|airlines|firefly|hotel|klook|kkday|booking\.com|hopegoo|traveloka|tiket|whoosh|alipay|weixin|wechat|legoland|vietnam|philipp|qrph|cambod|jalan|genting|weverse|daraz|suppliers|canton|lounge|foreign|rate|tourist|welcome to|visa card|chagee in|微信|personal qr"),
    ("Bills and giving", r"bill|prepaid|top up|u mobile|telco|zakat|fidyah|qurban|korban|unhcr|dbkl|indah water|reload pin|aqiqah"),
    ("Shops and entertainment", r".*"),
]
NEW_WORDS = re.compile(r"RM ?\d|\d% p\.a|QR|insurance|takaful|fixed deposit|groups|invest|credit|voice|search|statement|bills?\b|parking|EV |charg|diesel|subscri|savers|account-i|currenc|biometric|debit card|google pay|apple pay|wallet card|neko!|shielding|postcode|pass\b|referral|cash top|authoris|scanner|top-up error|task-it|motorcycle|one-tap|homepage|pay later|visa travel|BUDI|occupation", re.I)


def day(ts):
    return f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"


def read(name):
    return json.loads((CACHE / name).read_text())


def write(name, rows):
    DATA.mkdir(exist_ok=True)
    with (DATA / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def tidy(text):
    return text.replace("\u200d", "").replace("\u200b", "")


def changes(captures):
    """Date each log entry: the last copy with the old state, then the first copy with the new one."""
    by_page = collections.defaultdict(list)
    for c in captures:
        by_page[clean(c["url"])].append(c)
    text = lambda c: tidy((CACHE / "html" / f"{c['digest']}.txt").read_text()) if (CACHE / "html" / f"{c['digest']}.txt").exists() else ""  # noqa: E731
    rows = []
    for e in E:
        seen = [(c, text(c)) for c in sorted(by_page[e["page"]], key=lambda c: c["ts"])]
        former = seen if e["old_page"] == e["page"] else [(c, text(c)) for c in sorted(by_page[e["old_page"]], key=lambda c: c["ts"])]
        old = [c for c, t in former if re.search(e["old"], t)]
        first = old[0]["ts"] if old else ""
        new = [c for c, t in seen if c["ts"] > first and re.search(e["new"], t) and not re.search(e["old"], t)] or [c for c, t in seen if c["ts"] > first and re.search(e["new"], t)]
        if not old or not new:
            raise SystemExit(f"{e['id']}: no proof on {e['page']}")
        b, a = [c for c in old if c["ts"] < new[0]["ts"]][-1], new[0]
        row = {k: e[k] for k in ("id", "who", "dim", "title", "before", "after", "page", "effective", "impact", "side", "why", "act", "note")}
        row |= {"seen_old": day(b["ts"]), "seen_new": day(a["ts"])}
        for side, c in (("old", b), ("new", a)):
            row |= {f"{side}_url": c["url"], f"{side}_crawl": c["crawl"], f"{side}_file": c.get("fn", ""), f"{side}_offset": c.get("off", ""), f"{side}_length": c.get("len", ""), f"{side}_digest": c["digest"]}
        rows.append(row)
    # A fixed date in the terms beats the day an archive passed by.
    for r in rows:
        r["when"] = r["effective"] if r["effective"] and r["effective"] <= TODAY else r["seen_new"]
    return sorted(rows, key=lambda r: (r["when"], r["id"]), reverse=True)


def updates(apps):
    rows = []
    for who, a in apps.items():
        before = ""
        for date, version, note in sorted(a["versions"]):
            flat = re.sub(r"\s+", " ", note)
            repeat = flat == before
            before = flat
            rows.append({"who": who, "date": date, "version": version, "names_something": int(bool(NEW_WORDS.search(flat))), "repeated": int(repeat), "words": len(flat.split())})
    return rows


def rates(log):
    """Best advertised and base savings rates. `source` says which entry or note proves the step."""
    when = {r["id"]: r["when"] for r in log}
    seen = {r["id"]: r["seen_new"] for r in log}
    steps = [
        ("gxbank", "Base", "2024-01-01", 3.00, "Every balance", "GX-01"), ("gxbank", "Base", when["GX-01"], 2.00, "Every balance", "GX-01"),
        ("gxbank", "Best", "2024-01-01", 3.00, "Every balance", "GX-01"), ("gxbank", "Best", when["GX-01"], 2.00, "Every balance", "GX-01"),
        ("gxbank", "Best", "2025-09-11", 3.18, "Leave it 3 months", "GX-10"), ("gxbank", "Best", seen["GX-10"], 4.00, "Leave it 3 months", "GX-10"),
        ("gxbank", "Best", "2026-03-27", 3.55, "Leave it 6 months", "GX-12"), ("gxbank", "Best", "2026-08-07", 3.70, "Leave it 6 months", "GX-13"),
        ("gxbank", "Best", seen["GX-13"], 3.80, "Leave it 6 months", "GX-13"), ("gxbank", "Best", "2026-11-18", 4.00, "Fixed for 12 months", "GX-14"),
        ("ryt", "Base", "2025-04-17", 3.00, "Every balance", "RY-01"), ("ryt", "Base", when["RY-01"], 2.05, "Every balance", "RY-01"),
        ("ryt", "Best", "2025-04-17", 3.00, "Every balance", "RY-01"), ("ryt", "Best", "2025-09-07", 4.00, "Monthly tasks, first RM20,000", "RY-01"),
        ("aeon", "Best", "2024-06-12", 3.88, "Launch offer", "AE-01"), ("aeon", "Best", seen["AE-01"], 3.00, "Money in a Savings Pot", "AE-01"),
        ("aeon", "Base", "2024-09-18", 0.88, "Everyday account", "AE-03"), ("aeon", "Base", seen["AE-03"], 0.25, "Everyday account", "AE-03"),
        ("boost", "Best", "2025-11-17", 4.00, "Spend RM500 a month", "BO-04"), ("boost", "Best", when["BO-01"], 6.00, "New money, 3 months", "BO-01"),
    ]
    return [dict(zip(("who", "kind", "date", "rate", "condition", "source"), s, strict=True)) for s in steps]


def campaigns():
    rows = []
    for i, r in enumerate(sorted(R, key=lambda r: (r["start"], r["who"], r["name"])), 1):
        end = r["end"]
        days = (dt.date.fromisoformat(end) - dt.date.fromisoformat(r["start"])).days + 1 if end else ""
        rows.append({"id": f"C{i:03d}", **r, "days": days, "live": int(r["start"] <= TODAY and (not end or end >= TODAY))})
    return rows


def end_dates(captures):
    """The end date printed next to the 3.00% of AEON Bank, each time it moved."""
    months = {"JANUARY": 1, "FEBRUARY": 2, "MARCH": 3, "APRIL": 4, "MAY": 5, "MEI": 5, "JUNE": 6, "JULY": 7, "AUGUST": 8, "SEPTEMBER": 9, "OCTOBER": 10, "NOVEMBER": 11, "DECEMBER": 12}
    rows = []
    for c in sorted((c for c in captures if "aeonbank.com.my/promotions/awareness" in c["url"]), key=lambda c: c["ts"]):
        path = CACHE / "html" / f"{c['digest']}.txt"
        found = re.search(r"3\.00% p\.a\. across all Savings Pots.{0,140}?ENDS (\d+) (\w+) (\d{4})", re.sub(r"\s+", " ", path.read_text())) if path.exists() else None
        if found:
            end = f"{found[3]}-{months[found[2].upper()]:02d}-{int(found[1]):02d}"
            if not rows or rows[-1]["ends"] != end:
                rows.append({"seen": day(c["ts"]), "ends": end, "crawl": c["crawl"], "digest": c["digest"]})
    return rows


def vendors():
    ranks = {m: d for m, _, d in read("tranco.json")}
    best = {}
    for x in read("vendor_text.json"):
        if x["words"] >= 150:
            best[(x["site"], x["crawl"])] = x
    rows = []
    for (site, crawl), x in sorted(best.items(), key=lambda kv: (kv[0][0], kv[1]["ts"])):
        month = day(x["ts"])[:7] + "-01"
        rows.append({"vendor": VENDORS[site][0], "month": month, "seen": day(x["ts"]), "words": x["words"], "ai_mentions": x["ai"], "agent_mentions": x["agent"],
                     "whatsapp": int(x["wa"] > 0), "rcs": int(x["rcs"] > 0), "ai_in_headline": int(bool(re.search(r"\bAI\b|[Aa]gentic", x["title"] + " " + x["h1"]))),
                     "rank": ranks.get(month, {}).get(VENDORS[site][2], ""), "crawl": crawl, "digest": x["digest"]})
    return rows


def vendor_summary(rows):
    ranks = {m: d for m, _, d in read("tranco.json")}
    out = []
    for key, (name, _, domain) in VENDORS.items():
        mine = [r for r in rows if r["vendor"] == name]
        agent = next((r["seen"] for r in mine if r["agent_mentions"]), "")
        out.append({"vendor": name, "ads_90_days": VENDOR_ADS[key], "rank_dec_2025": ranks["2025-12-01"].get(domain, ""), "rank_dec_2026": ranks["2026-12-01"].get(domain, ""),
                    "first_agent_claim": agent, "ai_per_1000_words": round(1000 * mine[-1]["ai_mentions"] / mine[-1]["words"], 1), "last_seen": mine[-1]["seen"]})
    return out


def payments():
    rows = []
    names = {"emoney": "E-money", "debit_f2f": "Debit card in shops", "credit_f2f": "Credit card in shops"}
    for r in csv.DictReader((CACHE / "pay_instruments.csv").open()):
        if r["instrument"] in names and r["volume"] and r["value"]:
            rows.append({"month": r["date"], "series": names[r["instrument"]], "transactions": int(float(r["volume"])), "ringgit": round(float(r["value"]))})
    for r in csv.DictReader((CACHE / "pay_systems.csv").open()):
        if r["system"] == "rpp" and r["volume"] and r["value"]:
            rows.append({"month": r["date"], "series": "DuitNow", "transactions": int(float(r["volume"])), "ringgit": round(float(r["value"]))})
    return rows


def tng_pages():
    rows = []
    for x in read("tng_promos.json"):
        text = (x["title"] + " " + x["slug"].replace("-", " ")).lower()
        if x["title"].strip().lower() in ("test listing",):
            continue
        rows.append({"title": x["title"], "theme": next(n for n, p in TNG if re.search(p, text)), "first_seen": day(x["first"]), "last_seen": day(x["last"]), "page": "tngdigital.com.my/promotions/" + x["slug"]})
    return rows


def half(date):
    return f"{date[:4]} H{1 if int(date[5:7]) < 7 else 2}"


def facts(log, camp, upd, vend, summary, pay, tng, apps):
    window = [c for c in camp if WINDOW[0] <= c["start"] <= WINDOW[1]]
    goals = {w: collections.Counter(c["goal"] for c in window if c["who"] == w) for w in BANKS}
    gx = collections.defaultdict(collections.Counter)
    for c in camp:
        if c["who"] == "gxbank" and c["start"] >= "2024-01-01":
            gx[half(c["start"])][c["goal"]] += 1
    notices = re.sub(r"\s+", " ", (CACHE / "gx_notices.txt").read_text())
    twelve = lambda s, a, b: sum(p["transactions"] for p in pay if p["series"] == s and a <= p["month"] <= b)  # noqa: E731
    money = lambda s, a, b: sum(p["ringgit"] for p in pay if p["series"] == s and a <= p["month"] <= b)  # noqa: E731
    last = max(p["month"] for p in pay)
    share = {}
    for who in PLAYERS:
        mine = [u for u in upd if u["who"] == who]
        share[who] = {"notes": len(mine), "useful": sum(u["names_something"] and not u["repeated"] for u in mine), "since": min(u["date"] for u in mine), "rating": round(apps[who]["avg"], 1), "ratings": apps[who]["count"]}
    ai = {}
    for v in vend:
        ai.setdefault(v["crawl"], []).append(v)
    first, final = min(ai), max(ai)
    # The latest copy of each front page: one vendor is missing from the last crawl, not from the market.
    now = list({v["vendor"]: v for v in vend}.values())
    saver = lambda balance, tasks, base, bonus: round(min(balance, 20000) * (base + (bonus if tasks else 0)) / 100 + max(balance - 20000, 0) * base / 100)  # noqa: E731
    return {
        "today": TODAY,
        "changes": len(log), "platforms_web": len({r["who"] for r in log}), "platforms_all": len(PLAYERS),
        "by_dim": dict(collections.Counter(r["dim"] for r in log)), "by_who": dict(collections.Counter(r["who"] for r in log)), "by_side": dict(collections.Counter(r["side"] for r in log)),
        "terms_side": dict(collections.Counter(r["side"] for r in log if r["dim"] == "Terms")),
        "campaigns": len(camp), "live_campaigns": sum(c["live"] for c in camp), "window_campaigns": len(window),
        "goals": {w: {g: goals[w][g] for g in GOALS} for w in BANKS}, "kinds": {w: dict(collections.Counter(c["kind"] for c in window if c["who"] == w)) for w in BANKS},
        "gx_goals": {h: dict(gx[h]) for h in sorted(gx)},
        "extended": len(re.findall(r"has (?:also )?been extended", notices)), "shortened": len(re.findall(r"brought forward", notices)),
        "archived_pages": sum(1 for c in read("sel.json") if c["crawl"] != "LIVE"), "crawls": len({c["crawl"] for c in read("sel.json") if c["crawl"] != "LIVE"}),
        "release_notes": len(upd), "apps": share,
        "ryt": {"lazy_before": saver(30000, False, 3.0, 1.0), "lazy_after": saver(30000, False, 2.05, 1.95), "busy_before": saver(30000, True, 3.0, 1.0), "busy_after": saver(30000, True, 2.05, 1.95)},
        "vendors": summary, "vendor_ai": {c: {"n": len(v), "agent": sum(x["agent_mentions"] > 0 for x in v), "ai": sum(x["ai_mentions"] > 0 for x in v), "headline": sum(x["ai_in_headline"] for x in v), "rcs": sum(x["rcs"] for x in v), "whatsapp": sum(x["whatsapp"] for x in v)} for c, v in sorted(ai.items())},
        "vendor_now": {"n": len(now), "agent": sum(x["agent_mentions"] > 0 for x in now), "headline": sum(x["ai_in_headline"] for x in now), "rcs": sum(x["rcs"] for x in now), "whatsapp": sum(x["whatsapp"] for x in now)},
        "vendor_first": first, "vendor_last": final,
        "tng": dict(collections.Counter(t["theme"] for t in tng).most_common()), "tng_total": len(tng),
        "pay_last": last,
        "emoney": {"tx_2019": twelve("E-money", "2019-01-01", "2019-12-01"), "tx_2025": twelve("E-money", "2025-01-01", "2025-12-01"), "rm_2019": money("E-money", "2019-01-01", "2019-12-01"), "rm_2025": money("E-money", "2025-01-01", "2025-12-01"),
                   "h1_2025": twelve("E-money", "2025-01-01", "2025-06-01"), "h1_2026": twelve("E-money", "2026-01-01", "2026-06-01")},
        "duitnow": {"h1_2025": twelve("DuitNow", "2025-01-01", "2025-06-01"), "h1_2026": twelve("DuitNow", "2026-01-01", "2026-06-01")},
        "player_ads": PLAYER_ADS,
    }


def main():
    captures, apps = read("sel.json"), read("apps.json")
    log, camp, upd, vend, pay, tng = changes(captures), campaigns(), updates(apps), vendors(), payments(), tng_pages()
    summary = vendor_summary(vend)
    rate = rates(log)
    write("changes.csv", log)
    write("campaigns.csv", camp)
    write("app_updates.csv", upd)
    write("rates.csv", rate)
    write("end_dates.csv", end_dates(captures))
    write("vendors_monthly.csv", vend)
    write("vendors.csv", summary)
    write("payments.csv", pay)
    write("tng_promotion_pages.csv", tng)
    write("policy_rate.csv", [{"date": d, "rate": r} for d, r in read("opr.json")])
    f = facts(log, camp, upd, vend, summary, pay, tng, apps)
    year = [{"name": o["name"], "banner": o["banner"], "pays": round(pays(o, 30000, 12)), "real": round(real_rate(o, 30000, 12), 2)} for o in OFFERS]
    (DATA / "offers.json").write_text(json.dumps({"read": TODAY, "offers": OFFERS, "year": sorted(year, key=lambda o: -o["pays"])}, indent=1) + "\n")
    (DATA / "facts.json").write_text(json.dumps(f, indent=1, ensure_ascii=False) + "\n")
    print(len(log), "changes,", len(camp), "campaigns,", len(upd), "release notes,", len(vend), "vendor pages,", len(tng), "wallet pages")
    return f


if __name__ == "__main__":
    main()
