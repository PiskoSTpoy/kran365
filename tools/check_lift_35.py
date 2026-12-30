"""Офлайн. Аренда 35 м без чужого тарифа и перенос из каталога."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
import check_catalog_order as catalog

URL = "/avtovyshki/35-metrov/"


def check(browser, width):
    ctx = browser.new_context(offline=True, service_workers="block", locale="ru-RU",
                              viewport={"width": width, "height": 850}, reduced_motion="reduce")
    errors = []
    ctx.route("**/*", catalog.offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    page = ctx.new_page()
    page.set_default_timeout(4000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: errors.append(r.method) if r.method != "GET" else None)
    q = page.locator
    height = q("#f-platform-class")

    def fit():
        assert not errors, errors
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")

    def draft():
        msg = page.evaluate("""() => {
          window.draft='';
          document.querySelector('#orderForm').requestSubmit();
          return window.draft;
        }""")
        assert msg and "₽" not in msg and not q("#f-platform-estimate").input_value(), msg
        fit()
        return " ".join(msg.split())

    page.goto(catalog.HOST + URL)
    assert "Именно 35 м" in height.input_value()
    assert q('a[href="https://yandex.ru/business/widget/request/company/70687106645"]:visible').count() == 1
    q("#f-phone").fill("70000000000")
    q("#f-consent").evaluate("e=>e.checked=true")
    q("#lift35-time").select_option(index=1)
    q("#f-platform-shifts").fill("2")
    msg = draft()
    assert all(x in msg for x in ("7+1", "Именно 35 м", "Число смен: 2")), msg
    for need, key in [("floor", "Высота пола люльки"), ("point", "Высота точки работы"),
                      ("min", "От 35 м по ТЗ"), ("exact", "Именно 35 м по ТЗ")]:
        q(f'[data-lift-need="{need}-35"]').first.click()
        msg = draft()
        assert key in msg and "35" in msg, msg
        if need in ("floor", "point"):
            assert "Именно 35 м" not in msg and q("#f-platform-" + ("height" if need == "point" else "floor")).input_value() == "35"
        if need == "min":
            assert not q("#f-platform-height").input_value() and not q("#f-platform-floor").input_value()
    q("#lift35-time").select_option(index=2)
    msg = draft()
    assert "минимальную оплату" in msg and "7+1" not in msg
    for path in ("/avtovyshki/", "/avtovyshki/32-metrov/", "/avtovyshki/40-metrov/"):
        page.goto(catalog.HOST + path)
        q("#f-platform-place").fill("Химки")
        q("#f-platform-shifts").fill("3")
        height.select_option(label="От 35 м по ТЗ")
        link = q(f'a[href^="{URL}"]').first
        href = link.get_attribute('href')
        assert "spec=min-35" in href and "shifts=3" in href, href
        link.click()
        assert "От 35 м по ТЗ" in height.input_value(), page.url
        assert q("#f-platform-shifts").input_value() == "3" and q("#f-platform-place").input_value() == "Химки"
        fit()
    ctx.close()
    print(width, "OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(browser, size)
        browser.close()
