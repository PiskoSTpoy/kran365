"""Срок с главной, из каталогов и из цены за две смены до копии заявки. Сеть отключена."""
import re
from urllib.parse import unquote_plus, urlsplit

from playwright.sync_api import expect, sync_playwright

from check_catalog_order import HOST, offline


CRANE = "/avtokrany/25-tonn/"
LIFT = "/avtovyshki/28-metrov/"
PHONE = "70000000000"


def draft(page, path):
    q = page.locator
    assert urlsplit(page.url).path == path, page.url
    expect(q('link[rel="canonical"]')).to_have_attribute("href", HOST + path)
    q("#f-phone").fill(PHONE)
    q("#f-consent").check()
    q("#orderForm").evaluate("form => {window.draft = null; form.requestSubmit()}")
    text = page.evaluate("window.draft")
    assert text and text == q("#order-copy-text").input_value(), text
    assert f"Страница: {HOST}{path}" in text.splitlines(), text
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.viewport_size
    return " ".join(text.split())


def crane_order(page, shifts):
    q = page.locator
    expect(q("#kk-type")).to_have_value(CRANE)
    expect(q("#kk-shifts")).to_have_value(str(shifts))
    expect(q("#kk-price")).to_have_text({1: "23 880 ₽", 2: "47 760 ₽", 3: "71 640 ₽"}[shifts])
    q("#kk-request").click()
    text = draft(page, CRANE)
    assert re.findall(r"Автокран 25 т, смен: (\d+)", text) == [str(shifts)], text
    assert "Автовышка" not in text, text


def lift_order(page, shifts):
    expect(page.locator("#f-platform-shifts")).to_have_value(str(shifts))
    text = draft(page, LIFT)
    assert "Класс автовышки: 28 м" in text and "Автокран" not in text, text
    assert re.findall(r"Число смен: (\d+)", text) == [str(shifts)], text
    total = {2: "42 600", 3: "63 900"}[shifts]
    assert f"21 300 ₽ × {shifts} = {total} ₽" in text, text


def check_routes(page):
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => { window.draft = text; }}
    })""")
    q = page.locator
    for source, path in (("/#calc", LIFT), ("/#calc", CRANE), ("/avtokrany/", CRANE)):
        page.goto(HOST + source)
        # Сначала другой класс и срок, чтобы выявить устаревшее значение в ссылке.
        other = "/avtokrany/50-tonn/" if source == "/avtokrany/" else (CRANE if path == LIFT else LIFT)
        q("#kk-type").select_option(value=other)
        q("#kk-shifts").fill("2")
        q("#kk-type").select_option(value=path)
        q("#kk-shifts").fill("3")
        expect(q("#kk-price")).to_have_text("63 900 ₽" if path == LIFT else "71 640 ₽")
        q("#kk-details").click()
        if path == LIFT:
            lift_order(page, 3)
        else:
            crane_order(page, 3)

    # На карточке после трёх смен выбрали готовое предложение на две.
    q("a").filter(has_text=re.compile(r"Две смены\s+47\s+760\s*₽")).first.click()
    expect(q("#order-copy-text")).to_have_value("")
    crane_order(page, 2)

    page.goto(HOST + "/avtovyshki/")
    q(f'a[href*="{LIFT}"][data-term="2"]').first.click()
    lift_order(page, 2)
    q("#f-platform-shifts").fill("3")
    expect(q("#order-copy-text")).to_have_value("")
    lift_order(page, 3)

    # При прямом входе в той же вкладке прошлый расчёт не подставляется.
    page.goto(HOST + CRANE)
    crane_order(page, 1)
    page.goto(HOST + LIFT)
    expect(q("#f-platform-shifts")).to_have_value("")
    text = draft(page, LIFT)
    assert "Число смен:" not in text and "21 300 ₽" in text and "×" not in text, text


def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 900},
                                    reduced_motion="reduce", offline=True, service_workers="block")
            page.context.route("**/*", offline)
            page.set_default_timeout(5000)
            errors, requests = [], []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("request", lambda req: requests.append((req.method, unquote_plus(req.url))))
            check_routes(page)
            assert not errors, errors
            assert all(method == "GET" and PHONE not in url for method, url in requests), requests
            page.close()
            print(width, "Автокран 25 т и автовышка 28 м, смены и копии заявок OK")
        browser.close()


if __name__ == "__main__":
    test()
