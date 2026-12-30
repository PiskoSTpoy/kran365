"""Offline end-to-end checks for visitor quotes and tree crew enquiries."""
from playwright.sync_api import sync_playwright, expect
from check_catalog_order import HOST, offline
from trees_routes import ACCESS, TREES


def run(browser, width):
    ctx = browser.new_context(offline=True, service_workers="block", reduced_motion="reduce",
                              viewport={"width": width, "height": 900})
    ctx.route("**/*", offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.copy=t}})")
    p = ctx.new_page()
    p.set_default_timeout(4200)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda req: errors.append(req.method) if req.method != "GET" else None)
    q = p.locator

    def visit(ref, link):
        p.goto(HOST + ref)
        if ref.startswith("/geo/"):
            q('a[data-allwheel="lift"]').click()
            q('#local-lift-shifts').select_option('2')
        q(f'a[href^="{link}"]').first.click()
        p.wait_for_url(HOST + link + "**")
        expect(q("#" + link.split('#')[1])).to_be_visible()

    def fits():
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, p.url)

    visit("/avtovyshki/moskovskaya-oblast/", ACCESS)
    visit("/geo/solnechnogorsk/", ACCESS)
    assert q("#f-platform-place").input_value() == "Солнечногорск", p.url
    assert q("#f-platform-shifts").input_value() == "2", p.url
    assert "Сравнить" in q("#f-platform-terrain").input_value(), p.url
    assert "₽" not in q("#platform-total").inner_text()
    assert q("#smeta-vezdehod").bounding_box()["y"] < 500
    res = q("#oq-result")
    for side, cells in (("a", ("20 000", "7", "8", "2000")), ("b", ("26 000", "8", "8", "0"))):
        for field, value in zip(("rate", "included", "hours", "delivery"), cells):
            q(f"#oq-{field}-{side}").fill(value)
    expect(res).to_contain_text("цену дополнительного часа")
    q("#oq-extra-a").fill("3000")
    for amount in ("25 000 ₽", "26 000 ₽", "дешевле на 1 000 ₽"):
        expect(res).to_contain_text(amount)
    q("#oq-rate-b").fill("25000,01")
    expect(res).to_contain_text("0,01 ₽")
    q("#oq-rate-b").fill("25000")
    expect(res).to_contain_text("Итоги равны")
    q("#oq-delivery-b").fill("")
    assert "дешевле" not in res.inner_text() and "равны" not in res.inner_text()
    q("#oq-delivery-b").fill("-1")
    expect(res).to_contain_text("Проверьте")
    fits()
    q("#oq-reset").click()
    assert not any(q("#oq-form input").evaluate_all("els=>els.map(e=>e.value)"))

    visit("/avtovyshki/18-metrov/", TREES)
    visit("/avtovyshki/na-chas/", TREES)
    q("#tree-min-1").fill("180")
    expect(q("#tree-result")).to_contain_text("запас 300 мин")
    q("#tree-count").select_option("2")
    expect(q("#tree-apply")).to_be_disabled()
    for field, value in (("address", "СНТ, въезд 34"), ("load", "175"), ("height-1", "14,5"),
                         ("reach-1", "6"), ("min-1", "240"), ("min-2", "240"), ("move", "0")):
        q("#tree-" + field).fill(value)
    expect(q("#tree-result")).to_contain_text("ровно 8 часов")
    q("#tree-move").fill("30")
    expect(q("#tree-result")).to_contain_text("510 мин")
    q("#tree-apply").click()
    q("#f-phone").fill("70000000000")
    q("#f-consent").check()
    q("#orderForm").evaluate("e=>e.requestSubmit()")
    text = p.evaluate("window.copy")
    assert text and text.count(q("#f-tree-plan").input_value()) == 1, text
    assert all(x in text for x in ["въезд 34", "175 кг", "14,5 м", "6 м", "сверх 8 часов на 30 мин"])
    assert p.url.split("?")[0] in (HOST+TREES, HOST+TREES.split('#')[0]+'#order')
    fits()
    q("#tree-min-2").fill("30")
    assert not q("#f-tree-plan").input_value() and not q("#order-copy-text").input_value()
    q("#tree-count").select_option("1")
    q("#tree-apply").click()
    assert "Стоянка 2" not in q("#f-tree-plan").input_value()
    q("#tree-remove").click()
    expect(q("#f-tree-plan")).to_have_value("")
    q(f'a[href="{ACCESS}"]').first.click()
    p.wait_for_url(HOST + ACCESS)
    expect(q("#oq-form")).to_be_visible()
    assert not errors, errors
    ctx.close()
    print(width, "OK")


if __name__ == "__main__":
    with sync_playwright() as pw:
        chrome = pw.chromium.launch()
        for width in (320, 390, 1280):
            run(chrome, width)
        chrome.close()
