"""The log, the offers and the weekly run."""

import csv
import datetime as dt
import json
import re
from pathlib import Path

import pytest

from watch import weekly
from watch.campaigns import GOALS, R
from watch.log import E
from watch.offers import OFFERS, pays, real_rate
from watch.partners import PARTNERS
from watch.sources import PLAYERS, VENDORS

ROOT = Path(__file__).resolve().parent.parent
FACTS = json.loads((ROOT / "data" / "facts.json").read_text())


def rows(name):
    with (ROOT / "data" / f"{name}.csv").open(encoding="utf-8") as h:
        return list(csv.DictReader(h))


LOG = rows("changes")
OFFER = {o["id"]: o for o in OFFERS}


def test_every_entry_is_complete():
    assert len({e["id"] for e in E}) == len(E) == len(LOG) == FACTS["changes"]
    for e in E:
        assert e["who"] in PLAYERS and 1 <= e["impact"] <= 5 and e["before"] != e["after"]
        assert e["why"].endswith(".") and e["act"].endswith("."), e["id"]


def test_every_entry_has_an_old_and_a_new_copy_in_order():
    for r in LOG:
        assert r["seen_old"] < r["seen_new"] <= FACTS["today"], r["id"]
        assert r["old_crawl"] != "LIVE" and r["old_file"], r["id"]
        assert r["new_crawl"] == "LIVE" or r["new_file"], r["id"]
        assert r["when"] <= FACTS["today"]


def test_counts_add_up():
    assert sum(FACTS["by_dim"].values()) == sum(FACTS["by_side"].values()) == sum(FACTS["by_who"].values()) == len(LOG)
    assert sum(FACTS["terms_side"].values()) == FACTS["by_dim"]["Terms"]
    assert len(R) == FACTS["campaigns"] and all(c["goal"] in GOALS and (not c["end"] or c["end"] >= c["start"]) for c in R)
    assert set(PARTNERS) == set(VENDORS)


def test_no_copied_passages():
    """Entries hold facts in own words: no field is long enough to be a passage from a page."""
    for e in E:
        assert len(e["before"].split()) <= 14 and len(e["after"].split()) <= 14, e["id"]


@pytest.mark.parametrize(("offer", "balance", "months", "tasks", "new", "expected"), [
    ("ryt", 30000, 12, True, True, 1005), ("ryt", 30000, 12, False, True, 615), ("ryt", 20000, 12, True, False, 800),
    ("boost", 30000, 3, True, True, 450), ("boost", 30000, 12, True, True, 900), ("boost", 30000, 12, True, False, 600),
    ("gx-fixed", 30000, 12, True, True, 1500), ("gx-fixed", 60000, 12, True, True, 2800), ("gx-fixed", 30000, 6, True, True, 0), ("gx-fixed", 10000, 12, True, True, 400),
    ("gx-pocket-6", 10000, 12, True, True, 380), ("gx-pocket-6", 10000, 3, True, True, 50), ("gx-pocket-3", 10000, 3, True, True, 79.5), ("aeon", 10000, 12, True, True, 300),
])  # fmt: skip
def test_offers_by_hand(offer, balance, months, tasks, new, expected):
    assert pays(OFFER[offer], balance, months, tasks, new) == pytest.approx(expected)


def test_real_rate_is_the_banner_when_nothing_is_in_the_way():
    assert real_rate(OFFER["gx-save"], 5000, 6) == pytest.approx(2.0)
    assert real_rate(OFFER["boost"], 5000, 3) == pytest.approx(6.0)


def test_weekly_run_finds_numbers_and_dates():
    text = "Earn up to 3.80% p.a. on RM 100,000 until 31 december 2026. Wait 6 Months. Pay RM1.50."
    assert weekly.facts(text) == ["3.80%", "31 December 2026", "6 months", "RM1.50", "RM100,000"]
    a, b = weekly.snapshot(text), weekly.snapshot(text.replace("3.80%", "3.55%"))
    assert weekly.compare(a, a) is None
    assert weekly.compare(a, b) == {"new": ["3.55%"], "gone": ["3.80%"], "words": 0, "first": False}
    assert weekly.compare(None, a)["first"]


def test_weekly_draft_lists_what_ends_soon():
    name, text = weekly.draft(dt.date(2026, 12, 28), [("ryt", "https://www.rytbank.my/referral", {"new": ["RM75"], "gone": ["RM50"], "words": 3, "first": False})], ["https://x.my/"], [])
    assert name == "2026-W53"
    assert "new: RM75; gone: RM50" in text and "Fixed deposit 12.12" in text and "Pages that did not answer" in text


def test_the_tracker_agrees_with_the_code():
    openpyxl = pytest.importorskip("openpyxl")
    book = openpyxl.load_workbook(ROOT / "site" / "public" / "files" / "market-tracker.xlsx", data_only=True)
    sheet = book["Rate check"]
    got = {sheet[f"A{r}"].value: sheet[f"C{r}"].value for r in range(10, 10 + len(OFFERS))}
    for o in OFFERS:
        assert got[o["name"]] == pytest.approx(pays(o, 30000, 12)), o["name"]
    month = book["Monthly report"]
    assert month["B9"].value == sum(r["when"] >= "2026-12-01" for r in LOG)
    assert month["B12"].value == sum(c["start"] >= "2026-12-01" for c in R)
    for ws in book:
        for line in ws.iter_rows(values_only=True):
            assert not any(isinstance(v, str) and re.match(r"#(REF|NAME|VALUE|DIV|N/A)", v) for v in line), ws.title
