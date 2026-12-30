"""Offline tests for transferring a requested platform dimension without quoting standard equipment."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline


def check(browser, width, slug):
    ctx = browser.new_context(offline=True, service_workers='block', reduced_motion='reduce',
                              viewport={'width': width, 'height': 870})
    ctx.route("**/*", offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.msg=t}})")
    page = ctx.new_page()
    errors = []
    page.set_default_timeout(4500)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: errors.append(r.method) if r.method != 'GET' else None)
    page.goto(HOST + '/avtovyshki/' + slug + '/')
    page.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
    q = page.locator
    side, use, size = q('#basket-side'), q('#basket-width button'), q('#f-basket-size')
    for value in ('', '0', '-2', '3,1234', '1e2'):
        side.fill(value)
        assert use.is_disabled()
    side.fill('3,5')
    assert 'не хватает 0,3 м' in q('[data-side-mm="3200"]').inner_text()
    if slug == 's-lyulkoy':
        assert 'больше на 0,32 м' in q('[data-side-mm="3820"]').inner_text()
    else:
        assert 'короче' in q('#basket-width output').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    side.fill('3.2')
    assert 'ровно по размеру' in q('[data-side-mm="3200"]').inner_text()
    use.click()
    assert size.is_visible() and size.input_value().endswith('3,2 м')
    side.fill('3')
    side.press('Enter')
    assert size.input_value().endswith('от 3 м')
    q('#f-platform-class').select_option(label='40 м')
    q('#f-platform-shifts').fill('2')
    assert '₽' not in q('#platform-total').inner_text()
    assert not q('#f-platform-estimate').input_value()
    if slug == '40-metrov':
        assert '₽' not in q('#lift-fast-output').inner_text()
    q('#f-phone').fill('70000000000')
    q('#f-consent').check()
    q('#orderForm').evaluate('f=>f.requestSubmit()')
    page.wait_for_function('Boolean(window.msg)')
    msg = page.evaluate('window.msg')
    assert '40 м' in msg and '₽' not in msg and msg.count('Сторона люльки вдоль фасада от 3 м') == 1, msg
    size.fill('Проверить внутренний размер')
    use.click()
    assert size.input_value() == 'Проверить внутренний размер'
    assert 'Сохранили' in q('#basket-requirement').inner_text()
    size.fill('')
    if slug == '40-metrov':
        assert '65600' in ''.join(q('#platform-total').inner_text().split())
    assert '70000000000' not in page.url and not errors, errors
    ctx.close()
    print(slug, width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for width in (320, 390, 1280):
            for slug in ('40-metrov', 's-lyulkoy'):
                check(chromium, width, slug)
        chromium.close()
