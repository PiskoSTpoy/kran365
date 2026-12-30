"""Проверка выбора вышки и переноса расписания в локальную копию заявки."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 830}, reduced_motion="reduce")
    page.route("**/*", cat.offline)
    page.set_default_timeout(3500)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    page.goto(cat.HOST + "/geo/shchelkovo/#fonari-22")
    q = page.locator
    assert q('.order-fallback a[href="https://yandex.ru/business/widget/request/company/70687106645"]').is_visible()
    for size in (15, 16, 20, 22, 24, 25, 30):
        q(f'#vysota-pod-zakaz + p + p [data-class="{size}"]').click()
        assert q("#local-lift-class").input_value() == str(size)
        assert "по запросу" in q("#local-total").inner_text().lower()
    q("#f-phone").fill("70000000000")
    q("#f-consent").evaluate("e=>e.checked=true")
    q("#f-order-address").fill("КПП 1717")
    q("#local-lift-boom").select_option(label="Коленчатая")
    q("#sh-poles").fill("6")
    q("#sh-lamps").fill("9")
    q("#sh-access").fill("у въезда 09:00–12:00, дальние 14:00–16:00")
    q('#fonari-22 + p + p + p [data-class="22"]').click()
    assert q("#local-lift-shifts").input_value() == "short"
    q("#local-time-compare").check()

    def draft():
        return page.evaluate("""()=>{window.draft='';document.getElementById('orderForm').requestSubmit();return window.draft}""")

    message = draft().replace(chr(160), ' ')
    for term in ("Щёлково", "КПП 1717", "Автовышка 22 м", "Коленчатая", "Опор освещения: 6",
                 "Светильников к замене: 9", "у въезда 09:00–12:00, дальние 14:00–16:00", "два отдельных расчёта"):
        assert term in message, (term, message)
    assert "₽" not in message
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    q("#local-mode").select_option("crane")
    crane = draft()
    assert crane and not any(x in crane for x in ("дальние", "Опор освещения", "Коленчатая", "два отдельных расчёта"))
    assert not errors, errors
    page.close()
    print(width, "OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w in (320, 390, 1280):
            check(browser, w)
        browser.close()
