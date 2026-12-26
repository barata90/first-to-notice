"""Every filter of the dashboard, used on a desk and on a phone with the mouse alone. Needs Chrome, and the site after `npm run build`."""

import functools
import http.server
import json
import os
import shutil
import threading
from pathlib import Path

import pytest

sync = pytest.importorskip("playwright.sync_api")
PUBLIC = Path(__file__).resolve().parent.parent / "site" / "public"
REPORT = json.loads((PUBLIC / "report" / "data" / "watch.nusabi.json").read_text())["report"]
FILTERS = [(p["name"], v["id"]) for p in REPORT["pages"] for v in p["visuals"] if v["type"] == "slicer"]
WHOLE = """(id) => [...document.querySelectorAll(`[data-visual-id="${id}"] :is([role=option], [aria-haspopup=listbox])`)].filter((e) => {
    const r = e.getBoundingClientRect();
    return [r.top + 3, r.top + r.height / 2, r.bottom - 3].every((y) => e.contains(document.elementFromPoint(r.left + r.width / 2, y)));
}).map((e) => e.role ?? "button")"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@pytest.fixture(scope="module")
def base():
    """SITE=https://… tests a public address instead of the local files."""
    if os.environ.get("SITE"):
        yield os.environ["SITE"].rstrip("/")
        return
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(PUBLIC)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(scope="module")
def browser():
    chrome = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        pytest.skip("Chrome is needed")
    with sync.sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        yield b
        b.close()


@pytest.fixture(params=[(1400, 900), (390, 844)], ids=["desk", "phone"])
def tab(request, browser):
    page = browser.new_page(viewport=dict(zip(("width", "height"), request.param, strict=True)))
    page.problems = []
    page.on("pageerror", lambda e: page.problems.append(str(e)))
    page.on("console", lambda m: page.problems.append(m.text) if m.type == "error" else None)
    yield page
    page.close()


def press(page, target):
    """A press at its place on the screen. A click from a script would also reach what is cut off from view."""
    r = target.bounding_box()
    page.mouse.click(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)


@pytest.mark.parametrize("name, id", FILTERS)
def test_a_filter_can_be_used_with_the_mouse_alone(tab, base, name, id):
    tab.goto(f"{base}/report/")
    tab.get_by_role("tab", name=name).click(timeout=60000)
    button, options = (tab.locator(f"[data-visual-id={id}] {x}") for x in ("[aria-haspopup=listbox]", "[role=option]"))
    button.wait_for(timeout=60000)
    button.evaluate("(b) => b.scrollIntoView({ block: 'center' })")
    before, place = button.inner_text(), button.bounding_box()
    press(tab, button)
    options.first.wait_for(timeout=10000)
    assert tab.evaluate(WHOLE, id).count("option") >= min(options.count(), 8), "options are cut off or covered"

    free = tab.locator(f"[data-visual-id={id}] [role=option][aria-selected=false]").first
    choice = free.inner_text().strip()
    press(tab, free)
    tab.locator(f"[data-visual-id={id}] [role=option][aria-selected=true]", has_text=choice).wait_for(timeout=10000)
    assert button.inner_text() != before
    assert button.bounding_box() == place and "button" in tab.evaluate(WHOLE, id), "the button moved, or the list covers it"

    tab.keyboard.press("Escape")
    press(tab, tab.locator(f"[data-visual-id={id}]").get_by_role("button", name="Clear selection"))
    tab.locator(f"[data-visual-id={id}] [aria-haspopup=listbox]", has_text="All").wait_for(timeout=10000)
    assert not tab.problems


def test_a_card_says_0_when_nothing_is_left(tab, base):
    """ShopeePay has no change and no campaign in the log. Both pages share the filter on the platform."""
    tab.goto(f"{base}/report/")
    tab.locator("[data-visual-id=a_p] [aria-haspopup=listbox]").click(timeout=60000)
    tab.locator("[data-visual-id=a_p] input[type=search]").fill("Shopee")
    press(tab, tab.locator("[data-visual-id=a_p] [role=option]", has_text="ShopeePay"))
    for name, cards in (("What changed", 3), ("Campaign calendar", 2)):
        tab.get_by_role("tab", name=name).click()
        for i in range(cards):
            number = tab.locator("[data-testid=visual-card]").nth(i).locator(".truncate, .line-clamp-2").first
            sync.expect(number).to_have_text("0", timeout=20000)
    assert not tab.problems
