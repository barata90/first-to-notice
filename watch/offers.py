"""Savings offers on 25 December 2026, and what each one really pays.

One set of rules feeds the calculator on the site, the Excel tracker and the tests. Interest is simple, by the month.
Read on the banks' own pages. Not financial advice.
"""

AFTER = 2.00  # a plain savings rate in this market, used once an offer has ended and the page names no later rate

OFFERS = [
    {"id": "gx-save", "who": "gxbank", "name": "GXBank savings", "banner": 2.00, "rule": "Nothing to do.", "page": "gxbank.my/savings-account"},
    {"id": "gx-pocket-3", "who": "gxbank", "name": "GXBank Bonus Pocket, 3 months", "banner": 3.18, "term": 3, "after": 2.00, "early": 2.00, "rule": "Leave the money for 3 months. Leave early and the bonus is lost.", "page": "gxbank.my/bonus-pocket"},
    {"id": "gx-pocket-6", "who": "gxbank", "name": "GXBank Bonus Pocket, 6 months", "banner": 3.80, "term": 6, "after": 2.00, "early": 2.00, "rule": "Leave the money for 6 months. Leave early and the bonus is lost.", "page": "gxbank.my/bonus-pocket"},
    {"id": "gx-fixed", "who": "gxbank", "name": "GXBank fixed deposit", "banner": 4.00, "term": 12, "after": 2.00, "early": 0.00, "back": 0.01, "back_max": 400, "back_min": 20000,
     "rule": "Lock it for 12 months. Leave early and all interest is lost. New money of RM20,000 or more gets 1% back, up to RM400, until 31 December.", "page": "gxbank.my/fixed-deposit"},
    {"id": "ryt", "who": "ryt", "name": "Ryt Bank Save Pocket", "banner": 4.00, "base": 2.05, "cap": 20000, "needs": "tasks", "rule": "Pay with the card or a bill to fill a stamp card every 30 days. Only the first RM20,000 earns 4%.", "page": "rytbank.my/savings-account"},
    {"id": "aeon", "who": "aeon", "name": "AEON Bank Savings Pot", "banner": 3.00, "rule": "Move money into a Savings Pot. The promotion ends on 28 February 2027, and the normal rate is 0.25%. The sum assumes one more renewal.", "page": "aeonbank.com.my/deposit"},
    {"id": "boost", "who": "boost", "name": "Boost Bank TimeJar", "banner": 6.00, "term": 3, "once": True, "after": AFTER, "early": AFTER, "needs": "new", "rule": "New money only, once, for 3 months. The page does not name a later rate, so later months count at 2%.", "page": "myboost.co/boost-bank"},
]


def pays(offer, balance, months, tasks=True, new=True):
    """Ringgit earned on `balance` after `months`."""
    per = balance / 100 / 12
    if offer.get("needs") == "tasks":
        top = min(balance, offer["cap"])
        rate = offer["banner"] if tasks else offer["base"]
        return (top * rate + (balance - top) * offer["base"]) / 100 / 12 * months
    if offer.get("needs") == "new" and not new:
        return per * offer["after"] * months
    term = offer.get("term")
    if not term:
        return per * offer["banner"] * months
    if months < term:
        return per * offer["early"] * months
    full = term if offer.get("once") else months // term * term
    earned = per * (offer["banner"] * full + offer["after"] * (months - full))
    if offer.get("back") and new and balance >= offer["back_min"]:
        earned += min(balance * offer["back"], offer["back_max"])
    return earned


def real_rate(offer, balance, months, tasks=True, new=True):
    """The same money as a rate per year."""
    return pays(offer, balance, months, tasks, new) / balance / months * 1200
