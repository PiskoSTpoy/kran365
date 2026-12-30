"""Офлайн-проверка двух смет, срока и отдельного сценария для двух машин."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from lift_options import PAGES


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 780}, reduced_motion='reduce')
    page.route('**/*', offline)
    page.set_default_timeout(4000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard',
        {value: {writeText: async msg => window.draft = msg}});""")
    q = page.locator
    for path, height in PAGES.items():
        page.goto(HOST + '/' + path.removesuffix('index.html'))
        pair = '21-28' if height == 21 else '30-32'
        label = pair.replace('-', ' и ') + ' м'
        assert q('p.order-fallback a[href*="widget/request/company/70687106645"]:visible').count() == 1
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        link = q(f'a[data-pair-request="{pair}"]')
        link.click()
        f = q('#f-platform-class')
        assert label in f.input_value(), (height, f.input_value())
        for key, val in [('address','Ворота 7'),('shifts','2'),('height','15'),('offset','6'),('load','170')]:
            target = q('#f-platform-'+key)
            if not target.is_visible():
                target.locator('xpath=ancestor::details').locator('summary').click()
            target.fill(val)
        total = ' '.join(q('#platform-total').inner_text().split())
        if height == 21:
            assert all(x in total for x in ('39 800', '42 600', '2 800')), total
        else:
            assert 'две отдельные' in total and '50 м' not in total and '₽' not in total, total
            assert not q('#f-platform-estimate').input_value()
        q('#f-phone').fill('70000000000')
        q('#f-consent').check(force=True)
        q('#orderForm button[type=submit]').click()
        page.wait_for_function('!!window.draft')
        result = page.evaluate('window.draft')
        for piece in [label, 'одна вышка на выбор', 'две сметы', 'Ворота 7', '170', 'Число смен']:
            assert piece in result, (height, piece, result[:550])
        two = q('#f-platform-two')
        two.check(force=True)
        assert 'двух машин' in f.input_value() and 'одна вышка' not in f.input_value()
        two.uncheck(force=True)
        assert 'одна вышка' in f.input_value()
        if height in (30, 32):
            q('#f-platform-load').fill('280')
            q('#f-platform-offset').fill('15')
            assert 'MZ 300' in q('#platform-total').inner_text()
            assert not q('#f-platform-estimate').input_value()
            q('#f-platform-offset').fill('6')
            q('#f-platform-load').fill('170')
        if height == 32:
            q('[data-pair-request="28-32"]').click()
            assert '28 и 32' in f.input_value()
            assert '47 760' in ' '.join(q('#platform-total').inner_text().split())
            assert q('#f-platform-address').input_value() == 'Ворота 7'
        assert not errors, errors
        print(width, height, 'OK')
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
