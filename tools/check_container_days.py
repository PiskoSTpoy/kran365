"""Два выезда для погрузки контейнеров. Офлайн-проверка без отправки заявок."""
import argparse
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
import container_days
import container_unloading

URL = cat.HOST + "/uslugi/razgruzka-konteynerov/"


def test(browser, width, preview):
    ctx = browser.new_context(offline=True, service_workers="block", reduced_motion="reduce",
                              viewport={"width": width, "height": 844})
    ctx.route("**/*", cat.offline)
    if preview:
        source = (cat.ROOT / container_unloading.FILE).read_text("utf8")
        html = container_days.enhance(source, 23880)
        ctx.route(URL, lambda r: r.fulfill(body=html, content_type="text/html; charset=utf-8"))
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText: async s=>window.draft=s}})")
    page = ctx.new_page()
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda r: errors.append(r.url) if r.method != "GET" or
            urlsplit(r.url).query.find("PRIVATE") >= 0 else None)
    page.goto(URL + "#order?place=Раменское&shifts=3")
    q = page.locator
    period, result, attach = q("#f-lift-window"), q("#cd-result"), q("#cd-attach")

    def copy():
        return page.evaluate("""() => {
          window.draft = '';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""")

    def layout():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width
        assert page.evaluate("""() => [...document.querySelectorAll('#cd-calculator input, #cd-remove')]
          .every(el => el.getBoundingClientRect().right <= innerWidth+1)"""), width

    assert q("#f-order-area").input_value() == "Раменское"
    assert period.input_value() == "3 смены"
    assert "47 760 ₽" in result.inner_text() and "уточнить" in result.inner_text()
    assert "с указанными расходами" not in result.inner_text()
    layout()
    q("#f-phone").fill("79000000000")
    q("#f-consent").evaluate("el=>el.checked=true")
    q("#f-comment").fill("PRIVATE 40 футов")
    q("#f-lift-mass").fill("10")
    for wrong in ["0", "-10", "1e4", "2.5", "10 1", "1000000000"]:
        q("#cd-short").fill(wrong)
        assert not attach.is_visible() and "укажите" in result.inner_text()
    q("#cd-short").fill("")
    q("#cd-delivery").fill("8 000")
    q("#cd-crew").fill("3000")
    assert "с указанными расходами" not in result.inner_text()
    q("#cd-other").fill("0")
    assert "58 760 ₽" in result.inner_text() and "цена выезда" in result.inner_text()
    q("#cd-short").fill("12000")
    assert "46 880 ₽" in result.inner_text()
    attach.click()
    assert period.get_attribute("readonly") is not None
    layout()
    draft = copy()
    for text in ("День 1", "Раменское", "PRIVATE 40 футов", "46 880 ₽", "58 760 ₽", "Масса с оснасткой (т): 10"):
        assert text in draft, draft
    assert "3 смены" not in draft and draft.count("Продолжительность работы крана") == 1
    assert q("#order-copy-text").input_value() == draft
    q("#cd-other").fill("")
    assert period.input_value() == "3 смены" and period.is_editable()
    assert q("#order-copy-text").input_value() == "" and not q("#cd-attached").is_visible()
    assert "46 880 ₽" not in copy()
    period.fill("Мой срок")
    attach.click()
    attach.click()
    draft = copy()
    assert "Мой срок" not in draft and "уточнить расходы" in draft and "46 880 ₽" not in draft
    q("#cd-remove").click()
    assert period.input_value() == "Мой срок" and period.is_editable()
    assert q("#order-copy-text").input_value() == "" and "сравнить два графика" not in copy()
    assert not errors, errors
    ctx.close()
    print("OK", width)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    parser.add_argument("--preview", action="store_true", help="Вставить модуль в HTML до сборки в памяти")
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            test(browser, width, args.preview)
        browser.close()
