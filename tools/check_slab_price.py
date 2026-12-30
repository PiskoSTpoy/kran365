"""Проверка доли аренды крана на плиту и переноса количества в заявку."""
from playwright.sync_api import sync_playwright

import check_catalog_order as cat
import slab_order as slab


def test(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 880}, reduced_motion="reduce")
    page.set_default_timeout(3500)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", cat.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText: async s=>window.draft=s}})")
    page.goto(cat.HOST + "/blog/" + slab.SLUG + "/#dolya-arendy")
    q = page.locator
    count, link = q("#slab-count"), q("#slab-transfer")
    assert count.is_visible() and not link.is_visible()
    for value in ("0", "-4", "1,3", "e", "1000000"):
        count.fill(value)
        assert "Введите" in q("#slab-result").inner_text() and not link.is_visible()
    for qty, first, second in (("12", "1 990,00", "3 980,00"), ("7", "3 411,43", "6 822,86")):
        count.fill(qty)
        result = " ".join(q("#slab-result").inner_text().split())
        assert first in result and second in result, result
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    link.click()
    q("#f-phone").fill("79000000000")
    q("#f-consent").evaluate("e=>e.checked=true")
    q("#f-slab-load").fill("ПБ 60-12")
    q("#f-slab-mode").select_option(index=2)

    def copy():
        return page.evaluate("()=>{window.draft='';document.getElementById('orderForm').requestSubmit();return window.draft}")

    assert "Всего плит в партии: 7" in copy()
    count.fill("12")
    assert not q("#slab-attached").is_visible() and "Всего плит в партии" not in copy()
    link.click()
    draft = copy()
    assert "Всего плит в партии: 12" in draft and "ПБ 60-12" in draft and "Сразу на монтаж" in draft
    q("#slab-remove").click()
    assert "Всего плит в партии" not in copy() and q("#f-slab-load").input_value() == "ПБ 60-12"
    assert not errors, errors
    print("OK", width)
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            test(browser, width)
        browser.close()
