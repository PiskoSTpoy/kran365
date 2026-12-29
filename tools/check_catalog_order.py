"""Регрессия заказа с /avtokrany/. Требуются Playwright и Chromium. Сеть отключена."""
import csv
import re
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
    choose("SR-250R PREMIUM X-PJ")
    q("#kk-shifts").fill("2")
    assert q("#kk-price").inner_text() == "По запросу" and q("#kk-delivery").is_hidden()
    assert "KATO SR-250R PREMIUM X-PJ" in draft() and "₽" not in draft()
    q("#kk-print").click()
    sheet = page.evaluate("window.sheet")
    assert "X-PJ" in sheet and "₽" not in sheet and "6×6" not in sheet, sheet
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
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


def test_delivery(page):
    """Подача не переносится в ставку другой машины. Неполную смету не печатаем."""
    page.goto(HOST + "/geo/moskovskaya-oblast/")
    q = page.locator
    q("#kk-type").select_option("/avtokrany/25-tonn/")
    rate = int(q("#kk-type option:checked").get_attribute("data-rate"))
    q("#kk-shifts").fill("2")
    q("#kk-mode").select_option("km")
    assert q("#kk-print").is_disabled()
    for field, value in (("out", "18"), ("back", "22"), ("trips", "2"), ("rate", "100")):
        q("#kk-" + field).fill(value)
    assert re.sub(r"\D", "", q("#kk-total").inner_text()) == str(2 * rate + 8000)
    q("#kk-request").click()
    assert str(2 * rate + 8000) in re.sub(r"\D", "", q("#f-delivery").input_value())
    q("#kk-type").select_option("/avtokrany/16-tonn/")
    assert not q("#f-delivery").input_value() and not q("#kk-mode").input_value()
    assert q("#kk-delivery").is_hidden()


def test_quote_hours(page):
    """При одинаковом времени работы учитываем число дней с часом на подачу."""
    page.goto(HOST + "/blog/skolko-stoit-arenda-krana/#sravnit-smety")
    q = page.locator

    def totals():
        text = q("#qc-result").inner_text()
        return [int(n) for n in re.findall(r"(\d+)₽", re.sub(r"\s", "", text))]

    q("[data-road-example]").click()
    assert totals() == [31500, 30000, 1500]
    q("#qc-days").fill("2")
    assert totals() == [63000, 60000, 3000]
    q("#qa-road-days").fill("1")
    assert totals() == [59500, 60000, 500]
    q("#qa-road").fill("9")
    assert not totals() and q("#qa-road").get_attribute("aria-invalid") == "true"
    q("[data-example]").click()
    assert totals() == [36000, 34750, 1250]
    q("#qa-mode").select_option("hour")
    assert not q("#qa-base").input_value() and not q("#qa-hours").input_value()
    assert not totals()


def test_short_order(page):
    page.goto(HOST + "/avtokrany/25-tonn/#short-order")
    q = page.locator
    q("#short-order").wait_for(state="visible")
    if page.viewport_size["width"] <= 760:
        original = page.viewport_size
        page.set_viewport_size(dict(original, height=645))
        page.add_style_tag(content="html {scroll-behavior:auto!important}")
        q("#short-hours").focus()
        for field in ("hours", "min", "road", "rate", "delivery", "shift"):
            assert q("#short-" + field).evaluate("""e => document.activeElement === e &&
                e.getBoundingClientRect().bottom <= document.querySelector('.fab').getBoundingClientRect().top""")
            page.keyboard.press("Tab")
        page.set_viewport_size(original)


    def set_value(field, value):
        q("#short-" + field).fill(str(value))

    def result():
        return " ".join(q("#short-result").inner_text().split())

    set_value("min", 8)
    set_value("rate", 3500)
    set_value("delivery", 0)
    set_value("shift", 30000)
    set_value("hours", 8)
    set_value("road", 0)
    assert "К оплате 8 ч." in result() and "дешевле на 2 000 ₽" in result()
    set_value("road", 1)
    assert "К оплате 9 ч." in result() and "Смена дешевле на 1 500 ₽" in result()
    set_value("hours", 7)
    assert "К оплате 8 ч." in result() and "28 000 ₽" in result()
    set_value("delivery", 2000)
    assert "Суммы совпадают." in result()
    for invalid in ("", 9, -1, 0.5):
        set_value("road", invalid)
        assert "Укажите часы подачи" in result() and "₽" not in result()
    set_value("road", 5)
    set_value("min", 4)
    assert "от 0 до 4" in result()
    set_value("road", 0)
    set_value("hours", 2)
    assert "К оплате 4 ч." in result() and "16 000 ₽" in result()
    set_value("hours", 5)
    assert "К оплате 5 ч." in result() and "19 500 ₽" in result()
    set_value("delivery", "")
    assert "Укажите доплату" in result() and "дешевле" not in result()
    set_value("hours", 2.5)
    assert "в целых часах" in result() and "дешевле" not in result()


def test_boom_quotes(page):
    with (ROOT / "kran365-avtokrany.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=";")
        next(reader)
        rates = {int(row[1].split()[1]): int(row[2]) for row in reader if row[2]}

    models = {
        30: {25: ["55713-1В-4", "Графит"], 32: ["55729-5В"]},
        50: {70: ["1070-4.2"], 80: ["4080-3"]},
        60: {80: ["4080L"], 90: ["1090-4.2"], 100: ["4100L-2", "1100-4.2"],
             150: ["5150L"], 250: ["1250-5.1"]},
        70: {120: ["1200T5"], 200: ["1200-5.1"], 230: ["1230-5.1"], 250: ["5250L-1"]},
    }
    q = page.locator
    for length, classes in models.items():
        page.goto(f"{HOST}/avtokrany/strela-{length}-metrov/")
        rows = q("#stoimost + p + .ptable-wrap tbody tr")
        assert len(classes) == rows.count()
        for row, (tonnes, names) in zip(rows.all(), classes.items(), strict=True):
            label, first, second = row.locator("td").all_text_contents()
            assert label.startswith(f"{tonnes} т") and all(name in label for name in names)
            if tonnes in rates:
                for count, value in enumerate([first, second], 1):
                    assert int(re.sub(r"[^0-9]", "", value)) == count * rates[tonnes]
            else:
                assert first == second == "По запросу"
        q("#f-phone").fill("70000000000")
        q("#f-consent").evaluate("e => e.checked=true")
        for link in q("[data-request-model]").all():
            assert link.is_visible()
            page.evaluate("window.draft = null")
            link.evaluate("e => e.click()")
            q("#orderForm button[type=submit]").evaluate("e => e.click()")
            assert link.get_attribute("data-request-model") in page.evaluate("window.draft")
        assert "НДС" in page.evaluate("window.draft")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width in (320, 1280):
            tab = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
            tab.set_default_timeout(5000)
            test_order(tab)
            test_delivery(tab)
            test_quote_hours(tab)
            test_boom_quotes(tab)
            test_short_order(tab)
            tab.close()
            print(f"{width}px OK")
        browser.close()
