"""Every figure in the text of the site against the data, and the pages against the generator."""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "site" / "public"
F = json.loads((ROOT / "data" / "facts.json").read_text())
OFFERS = json.loads((ROOT / "data" / "offers.json").read_text())


def text(name):
    source = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", (PUBLIC / f"{name}.html").read_text())
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", source)))


HOME, CHANGES, CAMPAIGNS, PARTNERS, REPORTS, LIBRARY, METHOD = (text(n) for n in ("index", "changes", "campaigns", "partners", "reports", "library", "method"))


def test_home():
    r = F["ryt"]
    assert f"a year now pays RM{r['lazy_after']} instead of RM{r['lazy_before']}" in HOME
    g = F["gx_goals"]
    assert "Borrow" not in g["2024 H1"]
    assert f"none of {sum(g['2024 H1'].values())} was about loans. In the last six months it was {g['2026 H2']['Borrow']} of {sum(g['2026 H2'].values())}" in HOME
    assert f"published {F['extended']} notices that extend a campaign, and {F['shortened']} that shorten one" in HOME
    assert f"Now {F['vendor_now']['agent']} do, and two have dropped it" in HOME
    rank = sorted(OFFERS["year"], key=lambda o: -o["pays"])
    assert next(o for o in OFFERS["year"] if o["banner"] == 6)["pays"] < next(o for o in OFFERS["year"] if o["name"] == "GXBank fixed deposit")["pays"] == rank[0]["pays"]
    ends = (ROOT / "data" / "end_dates.csv").read_text().strip().split("\n")[1:]
    assert len(ends) == 7 and "has had seven end dates" in HOME


def test_nine_of_eleven_used_the_word():
    lines = [x.split(",") for x in (ROOT / "data" / "vendors_monthly.csv").read_text().strip().split("\n")]
    col = lines[0].index("agent_mentions")
    ever = {x[0] for x in lines[1:] if int(x[col]) > 0}
    assert len(ever) == 9 and F["vendor_now"]["agent"] == 7 and "Nine of eleven solution partners" in HOME


def test_changes():
    t = F["terms_side"]
    assert f"{F['changes']} changes at {F['platforms_web']} platforms" in CHANGES
    assert f"Of the {F['by_dim']['Terms']} changes of rates, fees and limits, {t['platform']} favour the platform and {t['customer']} favour the customer" in CHANGES
    assert len(re.findall(r'<li id="[A-Z]{2}-\d\d"', (PUBLIC / "changes.html").read_text())) == F["changes"]


def test_campaigns():
    g, k = F["goals"], F["kinds"]
    assert f"{F['campaigns']} campaigns of four digital banks" in CAMPAIGNS and f"{F['live_campaigns']} were running" in CAMPAIGNS
    assert (g["gxbank"]["Borrow"], sum(g["gxbank"].values())) == (9, 26) and "Nine of its 26 campaigns are about loans" in CAMPAIGNS
    assert (k["boost"]["chance"], sum(g["boost"].values())) == (12, 26) and "likes draws, 12 of 26" in CAMPAIGNS
    assert abs(F["tng"]["Travel and paying abroad"] / F["tng_total"] - 1 / 3) < 0.02 and f"all {F['tng_total']} that were archived. A third" in CAMPAIGNS


def test_partners():
    v = {x["vendor"]: x for x in F["vendors"]}
    t = v["Talon.One"]
    assert f"from place {int(t['rank_dec_2025']):,} to {int(t['rank_dec_2026']):,}, with {t['ads_90_days']} ads" in PARTNERS
    b = v["Braze"]
    assert f"about {b['ads_90_days']} and gained {int(b['rank_dec_2025']) / int(b['rank_dec_2026']) - 1:.0%}" in PARTNERS
    assert F["player_ads"]["boost"] == [300, 0] and max(a[0] for a in F["player_ads"].values()) == 300


def test_library_and_method():
    e = F["emoney"]
    assert f"was RM{e['rm_2019'] / e['tx_2019']:.0f} in 2019 and RM{e['rm_2025'] / e['tx_2025']:.0f} in 2025" in LIBRARY
    assert 2.9 < e["tx_2025"] / e["tx_2019"] < 3.2 and "tripled" in LIBRARY
    assert f"compares {F['archived_pages']:,} archived pages from {F['crawls']} crawls" in METHOD
    assert "20 offers end on the same day" in REPORTS


def test_the_links_to_nusabi_open_without_an_account():
    """nusabi.vercel.app asks for a Vercel sign-in, so the README and the site link to the code on GitHub."""
    for file in (ROOT / "README.md", *PUBLIC.glob("*.html")):
        assert "nusabi.vercel.app" not in file.read_text(), file.name
    assert 'href="https://github.com/barata90/NusaBI"' in (PUBLIC / "method.html").read_text()


def test_plain_style():
    """The house rules for text: no dashes as commas, no arrows, no middle dots, no filler."""
    for page in (HOME, CHANGES, CAMPAIGNS, PARTNERS, REPORTS, LIBRARY, METHOD):
        assert not re.search("[\u2014\u2013\u2192\u00b7]", page)
        assert not re.search(r"\b(delve|leverage|seamless|robust|holistic|unlock|cutting-edge|game.changer|moreover|furthermore)\b", page, re.I)
