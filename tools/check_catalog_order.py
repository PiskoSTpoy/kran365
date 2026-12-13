"""Регрессия заказа с /avtokrany/. Требуются Playwright и Chromium. Сеть отключена."""
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://kran365.ru"
FORMATS = {".js": "application/javascript", ".css": "text/css", ".html": "text/html"}


def offline(route):
    url = urlsplit(route.request.url)
    name = url.path.lstrip("/") + ("index.html" if url.path.endswith("/") else "")
    path = (ROOT / name).resolve()
    if (route.request.method != "GET" or url.hostname != "kran365.ru" or
            ROOT not in path.parents or path.suffix not in FORMATS):
        return route.abort()
    route.fulfill(path=path, content_type=FORMATS[path.suffix] + "; charset=utf-8")


def test_order(page):
    page.route("**/*", offline)
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async msg => window.draft = msg}});
        window.print = () => { window.sheet = document.getElementById('shift-sheet').textContent; };
    """)
    page.goto(HOST + "/avtokrany/")
    q = page.locator
    q("#f-phone").fill("70000000000")
    q("#f-consent").check()

    def draft():
        page.evaluate("window.draft = null")
        q("form button[type=submit]").evaluate("e => e.click()")
        text = page.evaluate("window.draft")
        assert text and text == q("#order-copy-text").input_value()
        return text

    def choose(model):
        q("#brand-query").fill(model)
        q(".brand-tile [data-order-crane]:visible").click()

    def change_class(number):
        q("#kk-type").select_option(f"/avtokrany/{number}-tonn/")

    assert q("#kk-print").is_disabled()
    choose("STC700T")
    q("#kk-shifts").fill("3")
    q("#kk-overnight").select_option("return")
    q("#kk-mode").select_option("km")
    for key, value in [("out", "17,5"), ("back", "12.5"), ("rate", "100"), ("trips", "3")]:
        q("#kk-" + key).fill(value)
    q("#kk-request").click()
    text = draft()
    assert "SANY STC700T" in text and "смен: 3" in text and "возвращается" in text
    assert "9000" in "".join(text.split())
    q("#kk-print").click()
    assert "SANY STC700T" in page.evaluate("window.sheet")
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")

    change_class(200)
    assert "SANY" not in draft() and "₽" not in draft()
    assert q("#kk-delivery").is_hidden()
    change_class(25)
    assert q("#kk-mode").input_value() == ""
    q("#kk-mode").select_option("flat")
    q("#kk-flat").fill("6000")
    q("#kk-request").click()
    choose("STC250T5-8")
    text = draft()
    assert "STC250T5-8" in text and "смен: 3" in text and "6000" in "".join(text.split())
    q("#kk-flat").fill("-1")
    assert q("#kk-print").is_disabled() and "₽" not in draft()
    q("#f-rental-plan").fill("Согласовать отдельно")
    q("#kk-shifts").fill("2")
    assert "Согласовать отдельно" in draft()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width in (320, 1280):
            tab = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
            tab.set_default_timeout(5000)
            test_order(tab)
            tab.close()
            print(f"{width}px OK")
        browser.close()
