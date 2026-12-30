"""Автокран 80 т. Выбор модели Grove и перенос срока без подстановки чужой ставки."""
import re
from urllib.parse import unquote_plus

from playwright.sync_api import expect, sync_playwright

from check_catalog_order import HOST, offline


PATH = "/avtokrany/80-tonn/"
MODELS = ("Grove GMK4080-3", "Grove GMK4080L", "SANY STC800", "SANY STC800T5")
ADDRESS = "Склад 1729, ворота 3"
WINDOW = "В четверг к 09:30"


def check_order(page):
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => { window.draft = text; }}
    })""")
    page.goto(HOST + PATH)
    q = page.locator
    expect(q('link[rel="canonical"]')).to_have_attribute("href", HOST + PATH)
    expect(q(".price-badge")).to_contain_text(re.compile("по запросу", re.I))
    expect(q("#kk-type")).to_have_value(PATH)
    assert not q("#kk-type option:checked").get_attribute("data-rate")

    q("#f-phone").fill("70000000000")
    q("#f-consent").check()
    q("#f-order-area").fill("Подольск")
    q("#f-order-address").fill(ADDRESS)
    q("#f-order-window").fill(WINDOW)
    for shifts, model in enumerate(MODELS, start=2):
        boom = {2:"От 50 м без гуська",3:"От 60 м без гуська",4:"От 50 м без гуська"}.get(shifts, "")
        q("#f-80-boom").select_option(label=boom or "Подобрать по схеме подъёма")
        q("#f-ballast-delivery").select_option(label="Сравнить полную стоимость выезда двух моделей")
        q("#f-unloading").fill("У ворот Б")
        # Переходим по ссылке в таблице, а не подставляем значение в форму.
        q(f'[data-request-model="{model}"]').first.click()
        expect(q("#f-crane-model")).to_have_value(model)
        expect(q("#order-copy-text")).to_have_value("")
        q("#kk-shifts").fill(str(shifts))
        expect(q("#kk-price")).to_have_text("По запросу")
        q("#kk-request").click()
        q("#orderForm").evaluate("form => { window.draft = null; form.requestSubmit(); }")
        text = page.evaluate("window.draft")
        assert text and text == q("#order-copy-text").input_value(), text
        for item in (HOST + PATH, "Подольск", ADDRESS, WINDOW, "Автокран 80 т", model):
            assert item in text, (item, text)
        assert re.findall(r"смен:\s*(\d+)", text) == [str(shifts)], text
        assert not any(other in text.replace(model, "") for other in MODELS if other != model), text
        assert "Сравнить полную стоимость" in text and "У ворот Б" in text, text
        assert (boom in text if boom else "без гуська" not in text), text
        assert not re.search(r"₽|\d\s*(?:руб|р\.)", text, re.I), text
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.viewport_size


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
            print(width, "Автокран 80 т, четыре модели SANY и Grove, адрес и смены без цены OK")
        browser.close()


if __name__ == "__main__":
    test()
