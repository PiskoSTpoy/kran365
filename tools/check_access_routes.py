"""Compare the four service links and the resulting draft on mobile and desktop."""
from playwright.sync_api import sync_playwright, expect

from check_catalog_order import HOST, offline
from access_routes import CRANE, LIFT
from confirmed_shifts import REQUEST_URL


def run(browser, width):
    ctx = browser.new_context(offline=True, service_workers="block", reduced_motion="reduce",
                              viewport={"width": width, "height": 880})
    ctx.route("**/*", offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.msg=t}})")
    page = ctx.new_page()
    errors = []
    page.set_default_timeout(4500)
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("request", lambda req: errors.append(req.method) if req.method != "GET" else None)
    q = page.locator

    def visit(path, target, block):
        page.goto(HOST + "/uslugi/" + path + "/")
        link = q(f'main a[href^="{target}#{block}"]')
        expect(link).to_have_count(1)
        link.click()
        page.wait_for_url(HOST + target + "#" + block + "**")
        expect(q("#" + block)).to_be_visible()
        expect(q(f'.order-fallback > a[href="{REQUEST_URL}"]')).to_have_count(1)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url

    def draft():
        q("#f-phone").fill("70000000000")
        q("#f-consent").check()
        q("#orderForm").evaluate("f=>{window.msg='';f.requestSubmit()}")
        text = page.evaluate("window.msg")
        assert text and text == q("#order-copy-text").input_value()
        expect(q(f'[data-order-next] a[href="{REQUEST_URL}"]')).to_be_visible()
        return text

    visit("montazh-angara", LIFT, "sravnit-40-45")
    visit("montazh-metallokonstrukciy", CRANE, "liebherr-1070-4-2-na-vylete-20-m")
    visit("podem-na-kryshu", LIFT, "lyulka-40")
    assert "Размеры люльки:" not in draft()
    q('a[href="#f-basket-size"]').first.click()
    q("#f-basket-size").fill("ширина от 3 метров")
    text = draft()
    assert text.count("Размеры люльки: ширина от 3 метров") == 1 and "40 м" in text, text
    assert "70000000000" not in page.url
    visit("razgruzka-fur", CRANE, "ballast-70")
    q('a[href="#f-ballast-delivery"]').first.click()
    q("#f-ballast-delivery").select_option(label="Выделить доставку и вывоз в смете")
    q("#f-unloading").fill("Западный въезд, 07:40")
    text = draft()
    assert all(v in text for v in ["70 т", "Западный въезд, 07:40", "Выделить доставку и вывоз в смете"]), text
    assert "70000000000" not in page.url
    assert not errors, errors
    ctx.close()
    print(width, "OK")


if __name__ == "__main__":
    with sync_playwright() as pw:
        chrome = pw.chromium.launch()
        for width in (320, 390, 1280):
            run(chrome, width)
        chrome.close()
