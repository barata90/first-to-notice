"""The register as a NusaBI report.

NusaBI is the business intelligence tool I built. It runs in the browser on DuckDB, with a data model, a measure
language close to DAX, and cross-filtering. This file writes the report the way NusaBI would save it: seven tables
that share one list of platforms, the measures, the pages and the data.

    python -m nusabi.report
"""

import base64
import gzip
import io
import json
from pathlib import Path

import pandas as pd
import pyarrow as pa

from watch.build import BANKS, TODAY, half
from watch.sources import PLAYERS

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "site" / "public" / "report"
TYPES = {"int64": ("BIGINT", "integer"), "double": ("DOUBLE", "decimal"), "string": ("VARCHAR", "text"), "date32[day]": ("DATE", "date")}
INT, ONE, PCT = {"kind": "number", "decimals": 0}, {"kind": "number", "decimals": 1}, {"kind": "percent", "decimals": 0}
RATE = {"kind": "number", "decimals": 2}
NAME = {k: v["name"] for k, v in PLAYERS.items()}
FOCUS = {"Borrow": "Borrow", "Save": "Save and invest", "Invest": "Save and invest", "Spend": "Spend", "Refer": "Join and refer", "Join": "Join and refer"}
ORDER = {n: i for i, n in enumerate([NAME[k] for k in PLAYERS] + ["Policy rate"], 1)}
FOCUS_ORDER = {"Borrow": 1, "Save and invest": 2, "Spend": 3, "Join and refer": 4, "Other": 5}
KIND = {"sure": "Sure reward", "chance": "Draw or contest", "rate": "Better rate"}


def col(table, column, part=None):
    return {"kind": "column", "tableId": table, "column": column} | ({"datePart": part} if part else {})


def m(id_):
    return {"kind": "measure", "measureId": id_}


def visual(id_, kind, at, title=None, options=None, filters=None, selection=None, **fields):
    x, y, w, h = at
    out = {"id": id_, "type": kind, "layout": {"x": x, "y": y, "w": w, "h": h}, "options": options or {}}
    out["fields"] = {k: v if isinstance(v, list) else [v] for k, v in fields.items()}
    if title:
        out["title"] = title
    if filters:
        out["filters"] = filters
    if selection:
        out["selection"] = {"kind": "in", "values": selection}
    return out


def text(id_, at, heading, body=""):
    return visual(id_, "text", at, options={"text": {"heading": heading, "body": body}})


def only(id_, table, column, *values):
    return {"id": id_, "field": {"tableId": table, "column": column}, "filter": {"kind": "basic", "mode": "include", "values": list(values)}, "locked": True, "hidden": True}


def date(series):
    return pd.to_datetime(series).dt.date


def frames():
    read = lambda n: pd.read_csv(DATA / f"{n}.csv", keep_default_na=False)  # noqa: E731
    log, camp, upd = read("changes"), read("campaigns"), read("app_updates")
    rates, vend, shop, pay = pd.read_csv(DATA / "rates.csv"), pd.read_csv(DATA / "vendors_monthly.csv"), read("vendors"), read("payments")
    platforms = pd.DataFrame({"Platform": list(NAME.values()), "Type": [v["kind"] for v in PLAYERS.values()]})

    changes = pd.DataFrame({
        "Date": date(log["when"]), "Platform": log["who"].map(NAME), "Kind": log["dim"], "Change": log["title"], "Before": log["before"], "After": log["after"],
        "Impact": log["impact"].astype(int), "Favours": log["side"].str.capitalize(), "Why it matters": log["why"], "Next step": log["act"], "Page": log["page"],
    })
    campaigns = pd.DataFrame({
        "Campaign": camp["name"], "Start": date(camp["start"]), "End": [pd.to_datetime(e).date() if e else None for e in camp["end"]], "Platform": camp["who"].map(NAME),
        "Goal": camp["goal"], "Focus": camp["goal"].map(FOCUS).fillna("Other"), "Mechanic": camp["mechanic"], "Reward": camp["reward"], "Kind of reward": camp["kind"].map(KIND),
        "Half year": camp["start"].map(half), "Running": camp["live"].astype(int),
    })
    months = pd.date_range("2024-01-01", TODAY, freq="MS")
    steps = []
    for who in BANKS:
        for month in months:
            end = (month + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d")
            row = {"Month": month.date(), "Platform": NAME[who], "Best rate": None, "Base rate": None, "Condition": "", "If you do nothing": "Not on the page"}
            for kind in ("Best", "Base"):
                past = rates[(rates.who == who) & (rates.kind == kind) & (rates.date <= end)]
                if len(past):
                    row[f"{kind} rate"] = float(past.iloc[-1].rate)
                    if kind == "Best":
                        row["Condition"] = past.iloc[-1].condition
                    else:
                        row["If you do nothing"] = f"{past.iloc[-1].rate:.2f}"
            if row["Best rate"] is not None:
                steps.append(row)
    policy = pd.read_csv(DATA / "policy_rate.csv")
    for month in months:
        past = policy[policy.date <= (month + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d")]
        steps.append({"Month": month.date(), "Platform": "Policy rate", "Best rate": float(past.iloc[-1].rate), "Base rate": float(past.iloc[-1].rate), "Condition": "Set by the central bank", "If you do nothing": f"{past.iloc[-1].rate:.2f}"})
    # Each month counts the latest copy of every front page, so a month that the archive missed does not look like a change.
    grid = pd.MultiIndex.from_product([sorted(vend["vendor"].unique()), sorted(vend["month"].unique())], names=["vendor", "month"])
    vend = vend.set_index(["vendor", "month"])[["agent_mentions", "ai_in_headline", "rcs", "whatsapp"]].reindex(grid).groupby("vendor").ffill().dropna().reset_index()
    vendors = vend.groupby("month").agg(Homepages=("vendor", "count"), Agent=("agent_mentions", lambda s: int((s > 0).sum())), AI=("ai_in_headline", "sum"), RCS=("rcs", "sum"), WhatsApp=("whatsapp", "sum")).reset_index()
    words = pd.concat([pd.DataFrame({"Month": date(vendors["month"]), "Word": w, "Homepages": vendors[c].astype(int), "Read": vendors["Homepages"].astype(int)}) for w, c in (("AI agent", "Agent"), ("AI in the headline", "AI"), ("RCS messages", "RCS"), ("WhatsApp", "WhatsApp"))])
    partners = pd.DataFrame({
        "Vendor": shop["vendor"], "Ads": shop["ads_90_days"].astype(int), "Rank": pd.to_numeric(shop["rank_dec_2026"]).astype("Int64"), "Rank a year ago": pd.to_numeric(shop["rank_dec_2025"]).astype("Int64"),
        "First agent claim": shop["first_agent_claim"].str[:7].replace("", "Not yet"),
    })
    payments = pd.DataFrame({"Month": date(pay["month"]), "Way to pay": pay["series"], "Transactions": pay["transactions"].astype("int64"), "Ringgit": pay["ringgit"].astype("int64")})
    notes = pd.DataFrame({"Date": date(upd["date"]), "Platform": upd["who"].map(NAME), "Version": upd["version"].astype(str), "Says something new": ((upd["names_something"] == 1) & (upd["repeated"] == 0)).astype(int)})
    out = {"platforms": platforms, "changes": changes, "campaigns": campaigns, "rates": pd.DataFrame(steps), "words": words, "partners": partners, "payments": payments, "notes": notes}
    for f in out.values():
        if "Platform" in f:
            f["Platform order"] = f["Platform"].map(ORDER).astype(int)
    campaigns["Focus order"] = campaigns["Focus"].map(FOCUS_ORDER).astype(int)
    words["Word order"] = words["Word"].map({"AI agent": 1, "RCS messages": 2, "WhatsApp": 3, "AI in the headline": 4}).astype(int)
    return out


SORT = {"changes": {"Platform": "Platform order"}, "campaigns": {"Platform": "Platform order", "Focus": "Focus order"}, "rates": {"Platform": "Platform order"}, "notes": {"Platform": "Platform order"}, "platforms": {"Platform": "Platform order"}, "words": {"Word": "Word order"}}
TABLE = {"platforms": "Platforms", "changes": "Changes", "campaigns": "Campaigns", "rates": "Rates", "words": "Vendor words", "partners": "Vendors", "payments": "Payments", "notes": "Release notes"}


def pack(id_, frame):
    arrow = pa.Table.from_pandas(frame, preserve_index=False).replace_schema_metadata(None)
    kinds = {"large_string": pa.string(), "null": pa.string()}
    arrow = arrow.cast(pa.schema([(f.name, kinds.get(str(f.type), f.type)) for f in arrow.schema]))
    columns = [{"name": f.name, "sqlType": TYPES[str(f.type)][0], "dataType": TYPES[str(f.type)][1]} for f in arrow.schema]
    stream = io.BytesIO()
    with pa.ipc.new_stream(stream, arrow.schema) as writer:
        writer.write_table(arrow.combine_chunks())
    table = {"id": id_, "name": TABLE[id_], "sqlName": f"tbl_{id_}", "rowCount": 0, "source": {"format": "parquet", "fileName": f"{id_}.parquet"}, "columns": columns}
    if id_ in SORT:
        table |= {"sortBy": SORT[id_], "hiddenColumns": list(SORT[id_].values())}
    return table, {"encoding": "arrow-ipc-stream+gzip+base64", "rows": arrow.num_rows, "payload": base64.b64encode(gzip.compress(stream.getvalue(), 9, mtime=0)).decode()}


def measures():
    """+ 0 on what the cards count: an empty selection says 0 instead of (Blank)."""
    rows = [
        ("n_changes", "Changes", "changes", "COUNTROWS(Changes) + 0", INT, "Entries in the log."),
        ("n_big", "High impact", "changes", "CALCULATE([Changes], Changes[Impact] >= 4)", INT, "Impact 4 or 5."),
        ("n_worse", "Terms that got worse for customers", "changes", 'CALCULATE([Changes], Changes[Kind] = "Terms", Changes[Favours] = "Platform")', INT, "Changes of terms that favour the platform."),
        ("n_terms", "Changes of terms", "changes", 'CALCULATE([Changes], Changes[Kind] = "Terms")', INT, ""),
        ("n_camp", "Campaigns started", "campaigns", "COUNTROWS(Campaigns) + 0", INT, "By start date."),
        ("n_live", "Running now", "campaigns", "SUM(Campaigns[Running]) + 0", INT, f"On {TODAY}."),
        ("best", "Best advertised rate, %", "rates", "AVERAGE(Rates[Best rate])", RATE, "The number on the banner, with its condition."),
        ("base", "Rate without conditions, %", "rates", "AVERAGE(Rates[Base rate])", RATE, "What a balance earns when the customer does nothing."),
        ("pages", "Homepages", "words", "SUM('Vendor words'[Homepages])", INT, "Out of 11 vendors, latest archived copy."),
        ("ads", "Ads in 90 days", "partners", "SUM(Vendors[Ads])", INT, "Google ads, all regions, 26 September to 25 December 2026. Rounded by Google above 100."),
        ("rank", "Site rank", "partners", "MIN(Vendors[Rank])", INT, "Tranco list, December 2026. Lower is more popular."),
        ("rank_before", "Rank a year ago", "partners", "MIN(Vendors[Rank a year ago])", INT, "Tranco list, December 2025."),
        ("tx", "Transactions, million", "payments", "DIVIDE(SUM(Payments[Transactions]), 1000000)", ONE, "Bank Negara Malaysia, monthly."),
        ("rm", "Ringgit, billion", "payments", "DIVIDE(SUM(Payments[Ringgit]), 1000000000)", ONE, "Bank Negara Malaysia, monthly."),
        ("ticket", "Ringgit per transaction", "payments", "DIVIDE(SUM(Payments[Ringgit]), SUM(Payments[Transactions]))", RATE, ""),
        ("n_notes", "Release notes", "notes", "COUNTROWS('Release notes')", INT, "The last 25 of each app."),
        ("useful", "Say something new", "notes", "DIVIDE(SUM('Release notes'[Says something new]), [Release notes])", PCT, "Names a feature, a rate or an offer, and is not a copy of the note before."),
    ]
    return [{"id": i, "name": n, "tableId": t, "expression": e, "format": f, "description": d} for i, n, t, e, f, d in rows]


def pages():
    who = lambda i, at: visual(i, "slicer", at, "Platform", {"slicerMode": "dropdown", "syncGroup": "platform"}, field=col("platforms", "Platform"))  # noqa: E731
    return [
        {"id": "changes", "name": "What changed", "visuals": [
            text("a_text", (0, 0, 12, 4), "What moved, from what to what", "The latest entries of the log. Click one to filter the page, or pick a platform."),
            visual("a_n", "card", (12, 0, 4, 4), None, values=m("n_changes")), visual("a_b", "card", (16, 0, 4, 4), None, values=m("n_big")), visual("a_w", "card", (20, 0, 4, 4), None, values=m("n_worse")),
            who("a_p", (0, 4, 8, 3)), visual("a_k", "slicer", (8, 4, 8, 3), "Kind of change", {"slicerMode": "dropdown"}, field=col("changes", "Kind")), visual("a_f", "slicer", (16, 4, 8, 3), "Who it favours", {"slicerMode": "dropdown"}, field=col("changes", "Favours")),
            visual("a_list", "changes", (0, 7, 24, 19), "The log, newest first", {"subtitle": "The bars show impact from 1 to 5."}, when=col("changes", "Date"), details=col("changes", "Change"), before=col("changes", "Before"), after=col("changes", "After"), group=col("changes", "Platform"), size=col("changes", "Impact")),
            visual("a_heat", "heatmap", (0, 26, 24, 9), "Where each platform changes most", {"colorScale": "blue", "dataLabels": True}, rows=col("changes", "Platform"), columns=col("changes", "Kind"), values=m("n_changes")),
        ]},
        {"id": "rates", "name": "Savings rates", "visuals": [
            text("r_text", (0, 0, 24, 3), "The banner goes up, the basic rate goes down", "The policy rate moved once in this period, by a quarter of a point."),
            visual("r_best", "line", (0, 3, 24, 12), "Best rate on the banner, % a year", {"subtitle": "Each step up came with a condition: a wait, a task or new money. The table below names it.", "step": True, "endLabels": True, "sort": "axisAsc"}, axis=col("rates", "Month"), legend=col("rates", "Platform"), values=m("best")),
            visual("r_base", "line", (0, 15, 12, 10), "Rate for a customer who does nothing", {"subtitle": "% a year. Boost does not state one on its page.", "step": True, "endLabels": True, "sort": "axisAsc"}, axis=col("rates", "Month"), legend=col("rates", "Platform"), values=m("base"), filters=[only("f_b", "rates", "Platform", "GXBank", "Ryt Bank", "AEON Bank", "Policy rate")]),
            visual("r_tab", "table", (12, 15, 12, 10), "The condition behind each banner", {"totals": False, "subtitle": "December 2026"}, columns=[col("rates", "Platform"), col("rates", "Condition"), col("rates", "If you do nothing")], values=[m("best")], filters=[only("f_m", "rates", "Month", f"{TODAY[:7]}-01")]),
        ]},
        {"id": "campaigns", "name": "Campaign calendar", "visuals": [
            text("c_text", (0, 0, 16, 4), "Who is paying customers to do what", "Four digital banks. The colour is the habit that the campaign pays for. Early months are thin for Boost, because few copies of its page were archived."),
            visual("c_n", "card", (16, 0, 4, 4), None, values=m("n_camp")), visual("c_l", "card", (20, 0, 4, 4), None, values=m("n_live")),
            who("c_p", (0, 4, 8, 3)), visual("c_g", "slicer", (8, 4, 8, 3), "Goal", {"slicerMode": "dropdown"}, field=col("campaigns", "Goal")), visual("c_k", "slicer", (16, 4, 8, 3), "Kind of reward", {"slicerMode": "dropdown"}, field=col("campaigns", "Kind of reward")),
            visual("c_time", "timeline", (0, 7, 24, 24), "Campaigns that started since November 2025", {"today": TODAY}, details=col("campaigns", "Campaign"), start=col("campaigns", "Start"), end=col("campaigns", "End"), group=col("campaigns", "Platform"), legend=col("campaigns", "Focus"), tooltips=[col("campaigns", "Reward"), col("campaigns", "Goal"), col("campaigns", "Kind of reward")],
                   filters=[{"id": "f_t", "field": {"tableId": "campaigns", "column": "Start"}, "filter": {"kind": "range", "min": "2025-11-01"}, "locked": False, "hidden": False}]),
            visual("c_heat", "heatmap", (0, 31, 12, 11), "Campaigns by goal", {"colorScale": "blue", "dataLabels": True, "subtitle": "All years"}, rows=col("campaigns", "Goal"), columns=col("campaigns", "Platform"), values=m("n_camp")),
            visual("c_gx", "column", (12, 31, 12, 11), "GXBank, from saving to borrowing", {"subtitle": "Campaigns by the half-year in which they start", "stacking": "stacked", "sort": "axisAsc"}, axis=col("campaigns", "Half year"), legend=col("campaigns", "Focus"), values=m("n_camp"), filters=[only("f_x", "campaigns", "Platform", "GXBank"), {"id": "f_y", "field": {"tableId": "campaigns", "column": "Start"}, "filter": {"kind": "range", "min": "2024-01-01"}, "locked": True, "hidden": True}]),
        ]},
        {"id": "partners", "name": "Solution partners", "visuals": [
            text("p_text", (0, 0, 24, 4), "Seven of eleven vendors now say agent", "They sell the tools behind loyalty, referrals and notifications. In September 2023 none of them used the word on the front page."),
            visual("p_words", "line", (0, 4, 24, 11), "Front pages that use the word", {"subtitle": "Out of 11. Each month counts the latest archived copy of every front page.", "step": True, "endLabels": True, "sort": "axisAsc"}, axis=col("words", "Month"), legend=col("words", "Word"), values=m("pages")),
            visual("p_ads", "bar", (0, 15, 12, 14), "Who advertises", {"subtitle": "Google ads shown in the last 90 days, all regions", "dataLabels": True, "sort": "valueDesc"}, axis=col("partners", "Vendor"), values=m("ads")),
            visual("p_tab", "table", (12, 15, 12, 14), "Popularity of the website", {"totals": False, "subtitle": "Lower is better. Braze and OneSignal gain from code that runs inside other apps."}, columns=[col("partners", "Vendor"), col("partners", "First agent claim")], values=[m("rank"), m("rank_before")]),
        ]},
        {"id": "market", "name": "Market", "visuals": [
            text("m_text", (0, 0, 24, 3), "Why everyone is fighting for the wallet", "Monthly figures of Bank Negara Malaysia for the whole country, until June 2026."),
            visual("m_tx", "line", (0, 3, 24, 11), "Transactions a month, million", {"endLabels": True, "sort": "axisAsc"}, axis=col("payments", "Month"), legend=col("payments", "Way to pay"), values=m("tx")),
            visual("m_t", "line", (0, 14, 12, 11), "Average e-money payment, ringgit", {"subtitle": "Wallets moved from small change to real shopping.", "sort": "axisAsc", "showLegend": False}, axis=col("payments", "Month"), values=m("ticket"), filters=[only("f_e", "payments", "Way to pay", "E-money")]),
            visual("m_n", "bar", (12, 14, 12, 11), "Release notes that say something new", {"subtitle": "Last 25 versions of each iPhone app", "dataLabels": True, "sort": "valueDesc"}, axis=col("notes", "Platform"), values=m("useful")),
        ]},
    ]  # fmt: skip


def main():
    packed = {k: pack(k, f) for k, f in frames().items()}
    links = [("changes", "Platform"), ("campaigns", "Platform"), ("notes", "Platform")]
    report = {
        "format": "nusabi-report", "version": 12, "app": "NusaBI 0.1.0", "savedAt": f"{TODAY}T10:00:00.000Z", "name": "First to Notice",
        "model": {"tables": [t for t, _ in packed.values()], "relationships": [{"id": f"r_{i}", "fromTableId": t, "fromColumn": c, "toTableId": "platforms", "toColumn": "Platform", "active": True} for i, (t, c) in enumerate(links, 1)], "measures": measures()},
        "report": {"pages": pages(), "theme": {"mode": "light", "paletteId": "cetak"}, "bookmarks": [], "geo": [], "filters": []},
        "data": {k: d for k, (_, d) in packed.items()},
    }  # fmt: skip
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    (OUT / "data" / "watch.nusabi.json").write_text(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
    (OUT / "publish.json").write_text(json.dumps({"report": "data/watch.nusabi.json", "title": "First to Notice, live dashboard", "lang": "en", "home": {"label": "Back to the site", "href": "/"}}, indent=2) + "\n")
    print(len(pages()), "pages,", len(measures()), "measures,", len(packed), "tables")


if __name__ == "__main__":
    main()
