"""Reutov crane prices, basket load and draft tests without sending a request."""
from playwright.sync_api import sync_playwright, expect
from check_catalog_order import HOST, offline
from reutov_cranes import URL


def check(browser, width):
    ctx = browser.new_context(offline=True, service_workers="block", reduced_motion="reduce",
                              viewport={"width": width, "height": 895})
    ctx.route("**/*", offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.msg=t}})")
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: errors.append(r.method) if r.method != "GET" else None)
    page.set_default_timeout(5000)
    q = page.locator

    def check_page():
        page.add_style_tag(content="html,*{scroll-behavior:auto!important;transition:none!important}")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, page.url)

    def draft():
        q("#f-phone").fill("70000000000")
        q("#f-consent").check()
        q("#orderForm").evaluate("f=>{window.msg=null; f.requestSubmit()}")
        page.wait_for_function("Boolean(window.msg)")
        msg = page.evaluate("window.msg")
        assert msg == q("#order-copy-text").input_value()
        assert "70000000000" not in page.url and "KPP718" not in page.url
        return " ".join(msg.split())

    page.goto(HOST + "/geo/reutov/")
    check_page()
    page.get_by_text("Указать нагрузку для подбора вышки", exact=True).click()
    expect(q("#local-mode")).to_have_value("lift")
    q("#f-local-load").evaluate("el=>{for(let p=el.closest('details');p;p=p.parentElement.closest('details'))p.open=true}")
    q("#f-local-load").fill("320")
    msg = draft()
    assert "320" in msg and "21 300" not in msg and "подбор" in msg.lower(), msg
    q(f'a[href="{URL}"]').first.click()
    page.wait_for_url(HOST + URL)
    check_page()
    expect(q("#f-order-area")).to_have_value("Реутов")
    q("#f-order-address").fill("KPP718")
    for tonnes in (25, 32, 50):
        for days in (1, 2):
            q(f'[data-rc-class="{tonnes}"][data-rc-days="{days}"]').click()
            term = "1 смена" if days == 1 else "2 смены"
            msg = draft()
            assert all(k in msg for k in ("Реутов", f"{tonnes} т", term, "KPP718")), msg
            assert "₽" not in msg, msg
            check_page()
    q("[data-rc-bid]").click()
    assert "7+1" in draft()
    q("#rc-class").select_option(label="25 т, вездеход 6×6")
    msg = draft()
    assert "вездеход 6×6" in msg and "дорожный" not in msg
    page.goto(HOST + "/avtokrany/25-tonn/")
    q(f'a[href="{URL}#smeta"]').first.click()
    page.wait_for_url(HOST + URL + "#smeta")
    assert "KPP718" not in draft()
    assert not errors, errors
    ctx.close()
    print(width, "OK")


if __name__ == "__main__":
    with sync_playwright() as pw:
        chrome = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(chrome, width)
        chrome.close()
