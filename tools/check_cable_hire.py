"""Проверка ведомости барабанов и заявки офлайн. Отправка отключена."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import cable_hire as hire
import check_catalog_order as cat


URL = cat.HOST + "/blog/" + hire.SLUG + "/"


def test(browser, width):
    ctx = browser.new_context(offline=True, service_workers="block", reduced_motion="reduce",
                              viewport={"width": width, "height": 880})
    ctx.route("**/*", cat.offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText: async s=>window.draft=s}})")
    page = ctx.new_page()
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(URL + "#" + hire.PRICE_ID)
    q = page.locator

    def copy():
        return page.evaluate("""() => {
          window.draft = '';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""")

    def layout():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width
        assert page.evaluate("""() => [...document.querySelectorAll('#cable-sheet input, #order input.input')]
          .every(el => el.getBoundingClientRect().right <= innerWidth+1)"""), width

    assert q("#cable-sheet").is_visible()
    assert "23 880 ₽ за 8 часов" in " ".join(q(".prose").first.inner_text().split())
    attach, result = q("#cable-attach"), q("#cable-result")
    assert not attach.is_visible()
    layout()
    qty, mass = q("#cable-qty-1"), q("#cable-mass-1")
    for n, kg in (("0", "10"), ("1.3", "20"), ("2", ""), ("3", "-1"), ("3", "1e3"), ("2", "0,0001")):
        qty.fill(n)
        mass.fill(kg)
        assert not attach.is_visible() and "Укажите" in result.inner_text()
    qty.fill("2")
    mass.fill("1800")
    q("#cable-add").click()
    q("#cable-qty-2").fill("1")
    q("#cable-mass-2").fill("3200")
    expected = "2 шт. по 1 800 кг + 1 шт. по 3 200 кг. Всего 3 шт. Масса партии — 6 800 кг. Самый тяжёлый барабан — 3 200 кг."
    assert result.inner_text() == expected
    attach.click()
    assert q("#cable-summary").inner_text() == expected
    layout()
    q("#f-phone").fill("79000000000")
    q("#f-consent").evaluate("el=>el.checked=true")
    values = {"order-address": "Москва, КПП 2", "order-window": "15 мая, 08:00", "cable-size": "1800 × 1200 мм",
              "cable-reach": "6 и 9 м", "cable-target": "На склад", "cable-gear": "От заказчика", "comment": "Две фуры"}
    for name, value in values.items():
        q("#f-" + name).fill(value)
    draft = copy()
    assert expected in draft and all(v in draft for v in values.values()), draft
    assert q("#order-copy-text").input_value() == draft
    mass.fill("4000,125")
    assert q("#order-copy-text").input_value() == ""
    assert not q("#cable-attached").is_visible() and "Ведомость барабанов" not in copy()
    attach.click()
    draft = copy()
    assert "11 200,25 кг" in draft and "Самый тяжёлый барабан — 4 000,125 кг" in draft
    q("#cable-remove").click()
    assert q("#order-copy-text").input_value() == ""
    assert "Ведомость барабанов" not in copy() and "На склад" in copy()
    attach.click()
    q("#cable-skip").click()
    assert "Ведомость барабанов" not in copy()
    layout()
    assert not errors, errors
    ctx.close()
    print("OK", width)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    rss = hire.prices({25: 23880}, "01.01.2026", article_url=URL)
    assert URL + "#" + hire.PRICE_ID in rss and 'href="/' not in rss
    assert all(tag not in rss for tag in ("<script", "<input", "<button", "<form"))
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            test(browser, width)
        browser.close()
