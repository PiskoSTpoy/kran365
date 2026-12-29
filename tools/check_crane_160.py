"""Проверка подбора и сравнения смет на 160 т в Chromium без сети и системного буфера."""
import re

from playwright.sync_api import sync_playwright

from check_catalog_order import HOST, offline

URL = HOST + "/avtokrany/160-tonn/"
MODEL = "Tadano AC 5.160-1"
TASKS = ("В проекте указан автокран 160 т", "Масса самого груза 160 т, подобрать кран",
         "По проекту нужен кран не менее 160 т, можно рассмотреть более мощный")


def check_order(page):
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {
            value: {writeText: async text => { window.draft = text; }}
        });
    """)
    page.goto(URL)
    q = page.locator

    def check_width():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.viewport_size

    check_width()
    assert q("#break-costs").is_visible()
    for stay, trip, result in (("4 500", "5000", "Стоянка дешевле на 500 ₽."),
                               ("600", "0", "Второй выезд дешевле на 600 ₽."),
                               ("0", "0", "Расходы одинаковы."),
                               ("", "0", "Введите обе суммы"),
                               ("-1", "0", "Укажите суммы целыми")):
        q("#stay-cost").fill(stay)
        q("#trip-cost").fill(trip)
        assert result in q("#break-costs output").inner_text()
        check_width()
    q("#stay-cost").fill("12745")
    q("#trip-cost").fill("9355")
    for choice, index in (("return", 3), ("roundtrip", 2)):
        q(f'a[data-delivery-choice="{choice}"]').click()
        assert q("#f-ballast-delivery").evaluate("e => e.selectedIndex") == index
    assert "по запросу" in q(".price-badge").inner_text().lower()
    task = q("select#f-160-task")
    assert task.is_visible() and task.input_value() == ""
    assert task.evaluate("e => e.selectedIndex") == 0
    assert [s.strip() for s in task.locator("option").all_text_contents()][1:] == list(TASKS)
    model = q("#f-crane-model")
    link = q("[data-request-model]")
    assert link.count() == 1 and link.is_visible()
    assert link.get_attribute("data-request-model") == MODEL
    link.click()
    assert model.input_value() == MODEL
    q("#f-phone").fill("70000000000")
    q("#f-consent").check()
    q("#f-order-area").fill("Подольск")
    q("#f-ballast-delivery").select_option(index=2)
    q("#f-unloading").fill("Ворота 3, с 09:00")

    def draft():
        page.evaluate("window.draft = null")
        q("#orderForm button[type=submit]").evaluate("button => button.click()")
        text = page.evaluate("window.draft")
        assert text and text == q("#order-copy-text").input_value(), text
        assert not re.search(r"₽|\d\s*(?:руб|р\.)", text, re.I), text
        for value in (URL, "Подольск", "Выделить доставку и вывоз в смете", "Ворота 3, с 09:00"):
            assert value in text, text
        check_width()
        assert "12745" not in text and "9355" not in text
        return text

    text = draft()
    assert MODEL in text and all(value not in text for value in TASKS), text
    q("#kk-shifts").fill("2")
    q("#kk-request").click()
    task.select_option(index=1)
    text = draft()
    assert "смен: 2" in text, text
    assert MODEL in text and TASKS[0] in text and TASKS[1] not in text, text

    task.select_option(index=3)
    text = draft()
    assert TASKS[2] in text and TASKS[0] not in text, text

    # При подборе под массу самого груза конкретную машину не задаём.
    task.select_option(index=2)
    text = draft()
    assert "Техника и смены: Подбор автокрана по массе груза" in text, text
    assert "Техника и смены: Автокран 160 т" not in text, text
    assert model.is_disabled() and not model.input_value()
    assert "смен: 2" in text, text
    assert MODEL not in text and TASKS[1] in text and TASKS[0] not in text, text


    assert not link.is_visible()
    task.select_option(label="Нужно уточнить по проекту")
    assert model.is_enabled() and task.evaluate("e => e.selectedIndex") == 0
    link.click()
    assert model.is_enabled() and model.input_value() == MODEL
    assert task.input_value() == "" and TASKS[1] not in draft()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 900},
                                    reduced_motion="reduce", service_workers="block", offline=True)
            page.context.route("**/*", offline)
            page.set_default_timeout(5000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            check_order(page)
            assert not errors, errors
            page.close()
            print(f"{width}px OK")
        browser.close()
