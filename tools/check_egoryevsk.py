"""Offline checks for the district selector and the Yegoryevsk lift request."""
from playwright.sync_api import sync_playwright, expect
from check_catalog_order import HOST, offline
from egoryevsk import URL


def check(browser, width):
    ctx = browser.new_context(offline=True, service_workers='block', reduced_motion='reduce',
                              viewport={'width': width, 'height': 875})
    ctx.route("**/*", offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.msg=t}})")
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: errors.append(r.method) if r.method != 'GET' else None)
    page.set_default_timeout(5500)
    q = page.locator

    def visible():
        page.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, page.url)

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        q('#orderForm').evaluate('f=>{window.msg=null; f.requestSubmit()}')
        page.wait_for_function('Boolean(window.msg)')
        message = page.evaluate('window.msg')
        assert message == q('#order-copy-text').input_value()
        assert '70000000000' not in page.url and 'KPP456' not in page.url
        return ' '.join(message.split())

    page.goto(HOST + '/geo/moskovskaya-oblast/')
    visible()
    q('#mo-query').fill('Егорьевск')
    q('#mo-46522000 [data-mo-pick]').click()
    q('#mo-both').click()
    q('#mo-metres').select_option('28')
    q('#mo-period').fill('2')
    link = q('#mo-egoryevsk')
    expect(link).to_be_visible()
    target = link.evaluate('a=>a.href')
    assert q('#mo-46522000 a[href^="/geo/egoryevsk/"]').evaluate('a=>a.href') == target
    link.click()
    page.wait_for_url(target)
    visible()
    expect(q('#f-platform-place')).to_have_value('Егорьевск')
    expect(q('#f-platform-class')).to_have_value('28 м')
    expect(q('#f-platform-shifts')).to_have_value('2')
    q('#eg-entry').fill('KPP456 с 8 до 11, с 14 до 17')
    q('#eg-plan').select_option(index=1)
    msg = draft()
    assert all(s in msg for s in ('Егорьевск', '28 м', '42 600', 'KPP456', 'Сравнить продление')), msg
    page.goto(HOST + '/avtovyshki/moskovskaya-oblast/')
    visible()
    q('a[href="/geo/egoryevsk/#okna"]').click()
    page.wait_for_url(HOST + URL + '#okna')
    visible()
    for count, price in [('1','21 300'), ('2','42 600'), ('1','21 300')]:
        q(f'[data-eg-shifts="{count}"]').click()
        expect(q('#f-platform-shifts')).to_have_value(count)
        msg = draft()
        assert all(s in msg for s in ('Егорьевск','28 м',price)) and 'KPP456' not in msg, msg
        visible()
    assert not errors, errors
    ctx.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(chromium, width)
        chromium.close()
