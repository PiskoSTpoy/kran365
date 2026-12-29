"""Check the five local examples and their order links without contacting production."""
import json

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

from check_catalog_order import HOST, ROOT, offline
from city_jobs import TOWNS
from confirmed_shifts import CRANE, LIFT, LOCAL, PRICES, offer


def check(page, slug, width):
    town, heading, task = TOWNS[slug]
    url = f"/geo/{slug}/"
    doc = BeautifulSoup((ROOT / url.strip("/") / "index.html").read_text("utf8"), "html.parser")
    ld = {data["@type"]: data for data in (json.loads(tag.text) for tag in doc.select('script[type="application/ld+json"]'))}
    assert ld["Service"]["offers"] == [offer(CRANE), offer(LIFT)]
    assert ld["FAQPage"]["mainEntity"]
    assert len(doc.select("#tehnika-i-tseny")) == 1
    assert doc.select_one("#tehnika-i-tseny").text == heading
    assert sorted(int(opt["data-price"]) for opt in doc.select('[data-shift-hours="8"]')) == sorted(PRICES.values())
    for link in doc.select('a[href^="/"]'):
        path = link["href"].split("#")[0].split("?")[0].lstrip("/")
        assert (ROOT / path).exists(), path
    page.goto(HOST + url)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), slug
    crane = slug in ("odincovo", "lyubercy")
    target = CRANE if crane else LIFT
    page.get_by_role("link", name="Рассчитать " + task, exact=True).click()
    assert page.url.split("#")[0] == HOST + target
    field = page.locator("#f-order-area" if crane else "#f-platform-place")
    field.wait_for(state="visible")
    assert town in field.input_value(), (field.input_value(), town)
    print(width, slug, target, town, "OK", flush=True)


if __name__ == "__main__":
    assert LOCAL == set(TOWNS)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 840}, reduced_motion="reduce")
            page.set_default_timeout(4500)
            page.route("**/*", offline)
            for slug in TOWNS:
                check(page, slug, width)
            page.close()
        browser.close()
