"""Сравниваем предложения без обращения к диспетчеру."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from brand_quotes import URL


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 812}, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda x: errors.append(str(x)))
    page.route('**/*', offline)
    page.set_default_timeout(5000)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    q = page.locator
    page.goto(HOST + '/avtokrany/marki/sany/')
    q('a[href="' + URL + '"]').first.click()
    page.wait_for_url(HOST + URL)
    assert q('a[href*="widget/request/company/70687106645"]:visible').count() == 1

    q('a[href="#brand-budget"]').first.click()
    assert q('[data-tons]:visible').count() == 3
    for i in (0, 1):
        q('[data-tons]:visible input[type="checkbox"]').nth(i).check()

    def fill(key, value):
        q('#bq-' + key).fill(value)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')

    def compare(expected):
        diff = q('#bq-diff').inner_text().replace(chr(160), ' ')
        assert expected in diff if expected else not diff, diff

    fill('days', '2')
    fill('25-sany-rate', '23123')
    fill('25-sany-trip', '5000')
    fill('25-xcmg-rate', '25123')
    compare('')
    fill('25-xcmg-trip', '0')
    compare('1 000 ₽')
    assert '51 246' in q('output:visible').first.inner_text().replace(chr(160), ' ')
    fill('days', '3')
    compare('1 000 ₽')
    fill('days', '0')
    compare('целых смен')
    fill('days', '3')
    fill('25-sany-rate', '0')
    compare('')
    q('#bq-class').select_option('50')
    compare('')
    assert 'STC250' not in q('#bq-request').input_value()
    q('[data-tons]:visible input[type="checkbox"]').last.check()
    assert 'ZTC500A562-3' in q('#bq-request').input_value()
    q('#bq-class').select_option('25')
    fill('25-sany-rate', '23123')
    q('#f-phone').fill('70000000000')
    q('#f-consent').check(force=True)
    fill('days', '0')
    q('#orderForm button[type="submit"]').click()
    assert not page.evaluate('!!window.draft')
    fill('days', '3')
    q('#orderForm button[type="submit"]').click()
    page.wait_for_function("!!window.draft")
    s = page.evaluate('window.draft').replace(chr(160), ' ')
    for part in ('STC250T5-8', 'XCT25L5_S1', 'смен по 8 ч — 3', URL):
        assert part in s, (part, s)
    for part in ('23123', '25123', '23 123', '25 123', 'ZTC500', '5000'):
        assert part not in s, (part, s)
    q('#bq-class').select_option('50')
    assert not q('[data-copy-draft]').is_visible()
    assert not errors, errors
    assert page.url == HOST + URL + '#brand-budget'
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
