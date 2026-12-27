"""Сверка номинала крана с массой одного места на кровле. Без отправки заявки."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from roof_access import FILE


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 850},
                            reduced_motion="reduce", service_workers="block")
    page.route("**/*", catalog.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(catalog.HOST + "/" + FILE.removesuffix("index.html"))
    q = page.locator
    q("#f-phone").fill("70000000000")
    q("#f-consent").check()
    budget = q("#steel-budget")
    stages = budget.locator("[data-stage]")
    result = budget.locator("[data-budget-result]")
    mass = q("#f-lift-mass")
    copied = q("#order-copy-text")
    operation = q("#f-roof-operation")
    rows = q("#steel-list [data-rows] fieldset")

    def stage(i, model):
        stages.nth(i).locator("select").select_option(label=model)
        stages.nth(i).locator("input").fill("1")

    def confirm(warning=None):
        assert not copied.input_value()
        page.evaluate("window.draft=null")
        q("#orderForm").evaluate("f=>f.requestSubmit()")
        draft = page.evaluate("window.draft")
        assert draft and draft == copied.input_value(), draft
        for text in (draft, result.inner_text()):
            if warning:
                assert warning in text and "₽" not in text, text
            else:
                assert "₽" in text, text
        return draft

    operation.select_option(label="Спуск оборудования")
    stage(0, "25 т")
    q("#f-lift-height").fill("26")
    confirm()
    mass.fill("26000")
    assert "26000" in confirm("номинала")
    mass.fill("25 000 кг")
    confirm()
    mass.fill("25000,01")
    confirm("номинала")
    mass.fill("25–26")
    confirm("Уточните массу")
    mass.fill("")
    confirm()
    q("#steel-list [data-add]").click()
    fields = rows.nth(1).locator("input")
    fields.first.fill("Чиллер")
    fields.nth(1).fill("24 500")
    fields.nth(7).evaluate("el=>el.closest('details').open=true")
    fields.nth(4).fill("3")
    fields.nth(7).fill("500")
    confirm()
    fields.nth(7).fill("501")
    confirm("Позиция 2")
    rows.nth(1).locator("button").click()
    confirm()
    q("#steel-list [data-undo]").click()
    confirm("Позиция 2")
    q("#roof-work").select_option(label="Замена оборудования")
    stage(0, "25 т")
    stage(1, "32 т")
    confirm("к какому этапу")
    fields.first.fill("Подъём нового")
    confirm()
    fields.first.fill("Спуск старого")
    confirm("номинала")
    fields.first.fill("Подъём нового")
    budget.locator("[data-joint-shift]").check()
    common = budget.locator("[data-joint-panel] select")
    common.select_option(label="25 т")
    confirm("Позиция 2")
    common.select_option(label="32 т")
    confirm()
    mass.fill("33000")
    confirm("номинала")
    mass.fill("")
    confirm()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()
    print(width, "roof single, manifest, stages, joint, removal and undo OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 1280):
            check(browser, size)
        browser.close()
