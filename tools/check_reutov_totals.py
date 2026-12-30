"""Сравнение двух смет на вышки в Реутове, без сети и отправки заявок."""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

import check_catalog_order as cat


def check(browser, width):
    page = browser.new_page(
        viewport={"width": width, "height": 830}, reduced_motion="reduce",
        is_mobile=width < 700, has_touch=width < 700, service_workers="block",
    )
    page.context.route("**/*", cat.offline)
    page.set_default_timeout(4500)
    errors, methods = [], set()
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: methods.add(req.method))
    page.goto(cat.HOST + "/geo/reutov/#kozyrek-21-28")
    q = page.locator
    panel = q("#rt-totals")
    q("#rt-totals > summary").click()
    result = q("#rt-total-result")
    expect(result).to_be_visible()

    def compact():
        return "".join(result.inner_text().split())

    def check_width():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        assert panel.evaluate("el => el.scrollWidth <= el.clientWidth + 1"), width

    def check_blank():
        assert panel.evaluate("el => el.open")
        for height in (21, 28):
            expect(q(f"#rt-count-{height}")).to_have_value("1")
            for field in ("rate", "extra"):
                expect(q(f"#rt-{field}-{height}")).to_have_value("")
        expect(result).to_contain_text("Введите обе ставки")
        assert "₽" not in compact()
        check_width()

    def check_totals(low, high, conclusion):
        text = compact()
        for item in (f"21 м — {low} ₽", f"28 м — {high} ₽", conclusion):
            assert "".join(item.split()) in text, (width, item, text)
        check_width()

    check_blank()
    q("#rt-rate-21").fill("19900")
    q("#rt-count-21").select_option("2")
    q("#rt-extra-21").fill("2800")
    q("#rt-rate-28").fill("21300")
    assert "₽" not in compact()  # Неизвестные расходы нельзя считать нулевыми.
    q("#rt-extra-28").fill("10700")
    check_totals(42600, 32000, "Вышка 28 м дешевле на 10 600 ₽")
    q("#rt-count-21").select_option("1")
    q("#rt-count-28").select_option("2")
    check_totals(22700, 53300, "Вышка 21 м дешевле на 30 600 ₽")
    q("#rt-count-21").select_option("2")
    q("#rt-extra-28").fill("0")
    check_totals(42600, 42600, "Итоги равны")

    q("#rt-rate-21").fill("19 900,10")
    q("#rt-extra-21").fill("2799.79")
    check_totals("42599,99", 42600, "Вышка 21 м дешевле на 0,01 ₽")
    q("#rt-extra-21").fill("2799.80")
    check_totals(42600, 42600, "Итоги равны")
    for field, bad in (("rate-21", ""), ("extra-21", ""), ("rate-28", "0"),
                       ("extra-28", "-1"), ("rate-21", "10000000"), ("rate-28", "1,234")):
        target = q("#rt-" + field)
        previous = target.input_value()
        target.fill(bad)
        expect(result).to_contain_text("Проверьте суммы" if bad else "Введите обе ставки")
        expect(target).to_have_attribute("aria-invalid", "true" if bad else "false")
        assert "42600₽" not in compact() and "Итогиравны" not in compact(), (field, bad, compact())
        target.fill(previous)
        check_totals(42600, 42600, "Итоги равны")

    q("#rt-total-reset").click()
    check_blank()
    assert not errors and methods == {"GET"}, (errors, methods)
    page.close()
    print(width, "Реутов, разные сроки, расходы, равенство, проверка сумм и сброс OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(browser, size)
        browser.close()
