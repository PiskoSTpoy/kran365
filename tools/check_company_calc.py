"""Расчёт для организаций и перенос сроков в заявку. Только локальный Chromium."""
import argparse
from pathlib import Path
from urllib.parse import unquote_plus

from playwright.sync_api import expect, sync_playwright

import check_catalog_order as cat


def check(browser, width):
    page = browser.new_page(
        viewport={"width": width, "height": 840}, reduced_motion="reduce",
        is_mobile=width < 700, has_touch=width < 700, service_workers="block",
    )
    page.context.route("**/*", cat.offline)
    page.set_default_timeout(5000)
    errors, requests = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: requests.append((req.method, unquote_plus(req.url))))
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => { window.localDraft = text; }}
    })""")
    page.goto(cat.HOST + "/dlya-organizaciy/")
    q = page.locator
    mode = q("#company-mode")
    result = q("#company-result")
    transfer = q("#company-apply")
    plan = q("#orderForm #f-company-plan")
    lift = q("#company-lift-shifts")
    crane = q("#company-crane-shifts")
    lift_extra = q("#company-lift-extra")
    crane_extra = q("#company-crane-extra")
    expect(q("#company-calc")).to_be_visible()
    assert plan.evaluate("field => field.readOnly")

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        assert q("#company-calc").evaluate("el => el.scrollWidth <= el.clientWidth + 1"), width

    def totals(base, full=None):
        text = "".join(result.inner_text().split())
        assert f"Стоимостьсмен—{base}₽" in text, text
        if full is None:
            assert "Неуказаны" in text and "Итогоповашимданным" not in text, text
        else:
            assert f"Итогоповашимданным—{full}₽" in text, text
        expect(transfer).to_be_enabled()
        fits()

    def apply(expected):
        transfer.click()
        expect(plan).to_have_value(expected)
        fits()

    def invalid(target, value, hint):
        target.fill(value)
        expect(transfer).to_be_disabled()
        expect(plan).to_have_value("")
        expect(result).to_contain_text(hint)
        assert "Итого по вашим данным" not in result.inner_text()
        fits()

    def initial():
        expect(mode).to_have_value("lift")
        expect(lift).to_have_value("1")
        expect(lift_extra).to_have_value("")
        expect(plan).to_have_value("")
        totals(21300)

    initial()
    apply("Автовышка 28 м — 1 смена по 8 ч")
    lift.fill("31")
    expect(plan).to_have_value("")
    lift_extra.fill("0")
    totals(660300, 660300)
    apply("Автовышка 28 м — 31 смена по 8 ч")
    for bad in ("32", "", "0", "-1", "1.5", "1,5"):
        invalid(lift, bad, "от 1 до 31")
    lift.fill("2")
    for bad in ("-1", "0.5", "1,5", "10000000"):
        invalid(lift_extra, bad, "целые рубли")
    lift_extra.fill("7164")
    totals(42600, 49764)
    mode.select_option("crane")
    crane.fill("2")
    crane_extra.fill("12 000")
    totals(47760, 59760)
    apply("Автокран 25 т — 2 смены по 8 ч")

    mode.select_option("both")
    expect(plan).to_have_value("")
    lift.fill("2")
    crane.fill("3")
    lift_extra.fill("7164")
    crane_extra.fill("")
    totals(114240)
    crane_extra.fill("8275")
    totals(114240, 129679)
    both = "Автовышка 28 м — 2 смены по 8 ч. Автокран 25 т — 3 смены по 8 ч"
    apply(both)

    # Проверяем текст для локального копирования, не открывая мессенджер.
    q("#f-phone").fill("70000000000")
    q("#f-company-date").fill("Завтра к 11")
    q("#f-company-terms").select_option(index=1)
    q("#f-quote-documents").fill("ЭДО по согласованию")
    q("#f-comment").fill("Объект 4434, монтаж")
    q("#f-consent").check()
    page.evaluate("document.getElementById('orderForm').requestSubmit()")
    draft = page.evaluate("window.localDraft")
    assert all(k in draft for k in ("Объект 4434", "Завтра к 11", "счёт с НДС", "ЭДО по согласованию")), draft
    assert draft and draft.count(both) == 1 and "₽" not in draft, draft
    assert all(value not in "".join(draft.split()) for value in ("7164", "8275", "129679"))
    crane.fill("4")
    expect(plan).to_have_value("")
    expect(q("#order-copy-text")).to_have_value("")
    totals(138120, 153559)
    invalid(crane, "32", "от 1 до 31")
    crane.fill("3")
    apply(both)
    invalid(crane_extra, "-1", "целые рубли")
    crane_extra.fill("8275")
    apply(both)
    q("#company-reset").click()
    initial()
    expect(crane_extra).to_have_value("")
    assert not errors, errors
    assert all(method == "GET" and "7164" not in url and "8275" not in url
               for method, url in requests), requests
    print(width, "Организации — сроки, расходы, перенос плана и сброс OK")
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(browser, size)
        browser.close()
