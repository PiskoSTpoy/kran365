"""Проверяем сроки и расходы без обращения к диспетчеру."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from two_machines import URL


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 812}, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda x: errors.append(str(x)))
    page.route('**/*', offline)
    page.set_default_timeout(5000)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    q = page.locator
    page.goto(HOST + '/uslugi/')
    q('a[href="' + URL + '"]').first.click()
    page.wait_for_url(HOST + URL)
    assert q('a[href*="widget/request/company/70687106645"]:visible').count() == 1

    def total(*expected):
        result = q('#pair-total').inner_text().replace(chr(160), ' ')
        assert all(value in result for value in expected), result
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')

    def fill(key, value):
        q('#' + key).fill(value)

    total('45 180 ₽', 'Уточнить подачу крана и вышки')
    q('a[href="#pair-budget"]').first.click()
    fill('lift-days', '2')
    total('66 480 ₽')
    fill('crane-days', '2')
    total('90 360 ₽')
    fill('lift-days', '1')
    total('69 060 ₽')
    fill('crane-trip', '3000')
    total('72 060 ₽', 'Уточнить подачу вышки')
    fill('lift-trip', '2000')
    total('74 060 ₽')
    fill('lift-trip', '-20')
    total('целых смен')
    assert not q('#pair-result').input_value()
    fill('lift-trip', '0')
    total('72 060 ₽')
    fill('crane-days', '0')
    assert not q('#pair-result').input_value()
    fill('crane-days', '2')
    fill('pair-place', 'Москва, ворота 12')
    fill('crane-time', 'Пн, Вт в 9')
    fill('lift-time', 'Ср в 10')
    fill('f-phone', '70000000000')
    q('#f-consent').check(force=True)
    q('#orderForm button[type="submit"]').click()
    page.wait_for_function("!!window.draft")
    s = page.evaluate('window.draft').replace(chr(160), ' ')
    for part in ('Москва, ворота 12', 'Пн, Вт в 9', 'Ср в 10', '72 060 ₽', '25 т, смен: 2', '28 м, смен: 1', URL):
        assert part in s, (part, s)
    fill('crane-trip', '')
    total('Уточнить подачу крана')
    assert not q('[data-copy-draft]').is_visible()
    assert not errors, errors
    assert page.url == HOST + URL + '#pair-budget'
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
