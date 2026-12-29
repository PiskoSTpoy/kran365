"""Смена модели, стоимость противовеса, копирование заявки и печать без внешних запросов."""
from playwright.sync_api import sync_playwright

from check_catalog_order import HOST, offline


def check(page, tonnes):
    page.goto(f"{HOST}/avtokrany/{tonnes}-tonn/")
    q = page.locator
    model = q("#f-crane-model")
    mode = q("#kk-mode")
    amount = q("#f-delivery")
    links = q("[data-request-model]")
    rate = int(q("#kk-type option").get_attribute("data-rate"))
    heavy = tonnes in (60, 90, 150, 250)
    assert q("#kk-ballast").count() == int(heavy)

    def read_copy():
        page.evaluate("window.draft = ''")
        q("#orderForm button[type=submit]").evaluate("e => e.click()")
        return page.evaluate("window.draft")

    def print_sheet():
        q("#kk-print").evaluate("e => e.click()")
        text = page.evaluate("window.sheet")
        page.evaluate("window.dispatchEvent(new Event('afterprint'))")
        return text

    q("#f-phone").fill("70000000000")
    q("#f-comment").fill("Разгрузить фуру")
    q("#f-order-address").fill("Проверка КПП")
    q("#f-consent").evaluate("e => e.checked = true")
    links.first.evaluate("e => e.click()")
    first = model.input_value()
    q("#kk-shifts").fill("2")
    mode.select_option("km")
    for field, number in (("out", 18), ("back", 22), ("rate", 100), ("trips", 1)):
        q("#kk-" + field).fill(str(number))
    between = q("#kk-overnight")
    between.select_option("stay")
    once = str(rate * 2 + 4000)
    assert once in "".join(amount.input_value().split())
    between.select_option("return")
    assert q("#kk-print").is_disabled() and q("#kk-total").is_hidden(), tonnes
    assert "выезд" in q("#kk-travel").inner_text()
    q("#kk-request").evaluate("e => e.click()")
    assert not amount.input_value() and once not in "".join(read_copy().split())
    q("#kk-shifts").fill("1")
    assert not q("#kk-print").is_disabled()
    q("#kk-shifts").fill("2")
    between.select_option("return")
    assert q("#kk-print").is_disabled()
    q("#kk-trips").fill("2")
    q("#kk-request").evaluate("e => e.click()")
    for output in (amount.input_value(), read_copy(), print_sheet()):
        assert str(rate * 2 + 8000) in "".join(output.split()), (tonnes, output)
    q("#kk-trips").fill("1")
    assert not amount.input_value()
    mode.select_option("flat")
    q("#kk-flat").fill("19999")
    if heavy:
        assert "не учтена" in amount.input_value()
        q("#kk-ballast").fill("-2")
        assert not amount.input_value() and q("#kk-print").is_disabled()
        q("#kk-ballast").fill("0")
        assert "за весь заказ — 0 ₽" in amount.input_value()
        q("#kk-ballast").fill("30000,50")
    q("#kk-request").evaluate("e => e.click()")
    total = str(rate * 2 + 19999 + (30000 if heavy else 0)) + (",50" if heavy else "")
    for output in (amount.input_value(), read_copy(), print_sheet()):
        assert total in "".join(output.split()), (tonnes, output)
    links.first.evaluate("e => e.click()")
    assert mode.input_value() == "flat" and amount.input_value()
    links.last.evaluate("e => e.click()")
    assert first != model.input_value() and not mode.input_value()
    assert not amount.input_value() and not q("#kk-flat").input_value()
    if heavy:
        assert not q("#kk-ballast").input_value() and not q("#kk-ballast").is_visible()
    for output in (read_copy(), print_sheet()):
        assert total not in "".join(output.split()) and model.input_value() in output
    assert "Проверка КПП" in read_copy() and "Разгрузить фуру" in read_copy()
    if tonnes == 25:
        # Последняя строка теперь запрашивает вездеход. Обычный тариф к нему не применяется.
        assert mode.is_hidden() and "6×6" in read_copy() and "₽" not in print_sheet()
        model.select_option(index=2)
    mode.select_option("km")
    for field, number in (("out", 15), ("back", 5), ("rate", 600), ("trips", 2)):
        q("#kk-" + field).fill(str(number))
    assert str(rate * 2 + 24000) in "".join(amount.input_value().split())
    model.select_option(first)
    assert not mode.input_value() and not amount.input_value()
    assert q("#kk-shifts").input_value() == "2" and not q("#kk-trips").input_value()
    mode.select_option("flat")
    q("#kk-flat").fill("500")
    q("#f-rental-plan").fill("Мой график с 10 до 18")
    model.select_option("")
    assert not mode.input_value() and "Мой график" in read_copy()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), tonnes


def run():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (360, 1280):
            page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
            page.set_default_timeout(4000)
            page.route("**/*", offline)
            page.add_init_script("""
              Object.defineProperty(navigator, 'clipboard', {value: {writeText: async msg => window.draft = msg}});
              window.print = () => { window.sheet = document.getElementById('shift-sheet').textContent; };
            """)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            for tonnes in (90, 150, 250, 25, 32, 40, 50, 60, 70, 100):
                check(page, tonnes)
                assert not errors, errors
            print(f"{width}px OK")
            page.close()
        browser.close()


if __name__ == "__main__":
    run()
