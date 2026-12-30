"""Заявка на автокран 120 т. Рабочие часы и явно выбранные смены без ставки."""
import re
from urllib.parse import unquote_plus

from playwright.sync_api import expect, sync_playwright

from check_catalog_order import HOST, offline


PATH = "/avtokrany/120-tonn/"
MODELS = ("SANY STC1200T5", "Liebherr LTM 1120-4.1")
ADDRESS = "Склад 1729, ворота 3"
WINDOW = "В четверг к 09:30"


def check_order(page):
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => { window.draft = text; }}
    })""")
    page.goto(HOST + PATH)
    q = page.locator
    expect(q('link[rel="canonical"]')).to_have_attribute("href", HOST + PATH)
    for anchor in ("stc1200t5", "ltm1120", "smeta-120", "order"):
        expect(q("#" + anchor)).to_have_count(1)
    expect(q(".price-badge")).to_contain_text(re.compile("по запросу", re.I))
    expect(q("#kk-type")).to_have_value(PATH)
    assert q("#kk-type option:checked").get_attribute("data-rate") == ""
    time = q("#orderForm select#f-120-time[data-lift-detail]")
    expect(time).to_have_value("")
    label = time.get_attribute("data-lift-detail")
    assert label and label.strip()
    options = time.locator("option").evaluate_all("rows => rows.map(o => o.value)")
    assert len(options) == 3 and options[0] == "", options
    for hours, option in zip((8, 10), options[1:]):
        assert re.search(rf"\b{hours}\s*(?:рабоч\w*\s+)?ч", option, re.I), options

    q("#f-phone").fill("70000000000")
    q("#f-consent").check()
    q("#f-order-area").fill("Подольск")
    q("#f-order-address").fill(ADDRESS)
    q("#f-order-window").fill(WINDOW)

    q('#f-unloading').fill('Площадка у третьих ворот')
    q('#f-ballast-delivery').select_option(index=2)
    delivery = q('#f-ballast-delivery').input_value()
    assert delivery

    def check_copy(model, duration="", shifts=None):
        expect(q("#kk-price")).to_have_text("По запросу")
        expect(q("#order-copy-text")).to_have_value("")
        q("#orderForm").evaluate("form => { window.draft = null; form.requestSubmit(); }")
        text = page.evaluate("window.draft")
        assert text and text == q("#order-copy-text").input_value(), text
        for item in (HOST + PATH, "Подольск", ADDRESS, WINDOW, delivery, 'Площадка у третьих ворот', model):
            assert item in text, (item, text)
        assert not any(other in text for other in MODELS if other != model), text
        times = [line for line in text.splitlines() if line.startswith(label + ":")]
        assert times == ([f"{label}: {duration}"] if duration else []), text
        assert not any(other in text for other in options[1:] if other != duration), text
        plan = "Техника и смены: Автокран 120 т" + (f", смен: {shifts}" if shifts else "")
        assert [line for line in text.splitlines() if line.startswith("Техника и смены:")] == [plan], text
        assert not re.search(r"₽|\d\s*(?:руб|р\.)", text, re.I), text
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.viewport_size

    # Выбор часов сам по себе не переносит срок из калькулятора смен.
    for model, duration in zip(MODELS, options[1:]):
        q(f'[data-request-model="{model}"]').first.click()
        expect(q("#f-crane-model")).to_have_value(model)
        time.select_option(value=duration)
        check_copy(model, duration)
    time.select_option(value="")
    check_copy(MODELS[1])
    q("#kk-shifts").fill("3")
    q("#kk-request").click()
    check_copy(MODELS[1], shifts="3")


def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 900},
                                    reduced_motion="reduce", service_workers="block", offline=True)
            page.context.route("**/*", offline)
            page.set_default_timeout(5000)
            errors, requests = [], []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("request", lambda req: requests.append((req.method, unquote_plus(req.url))))
            check_order(page)
            assert not errors, errors
            assert all(method == "GET" and "70000000000" not in url and ADDRESS not in url
                       for method, url in requests), requests
            page.close()
            print(width, "Автокран 120 т, SANY и Liebherr, 8 и 10 ч, смены только по выбору, без цены OK")
        browser.close()


if __name__ == "__main__":
    test()
