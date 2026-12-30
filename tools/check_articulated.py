"""Проверка заявки на коленчатую автовышку в Chromium без доступа к сети."""
from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def check(browser, width):
    ctx = browser.new_context(viewport={'width': width, 'height': 860}, offline=True,
                              reduced_motion='reduce', service_workers='block')
    ctx.route('**/*', cat.offline)
    errors = []
    p = ctx.new_page()
    p.on('pageerror', lambda error: errors.append(str(error)))
    p.set_default_timeout(4800)
    p.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => window.draft = text}})""")
    q = p.locator
    for path in ('21-metrov/', '22-metra/', 'teleskopicheskaya/'):
        p.goto(cat.HOST + '/avtovyshki/' + path)
        q('#f-platform-place').fill('Химки')
        q('#f-platform-shifts').fill('2')
        q('#f-platform-address').fill('TEST175')
        if path == '22-metra/':
            q('[data-lift-need="articulated"]').click()
            assert q('#f-platform-boom').input_value() == 'Коленчатая'
            assert q('#f-platform-class').input_value().startswith('Именно 22 м')
        link = q('a[href^="/avtovyshki/#kolenchataya"]').first
        url = link.get_attribute('href')
        assert 'TEST175' not in url and 'shifts=2' in url, url
        link.click()
        p.wait_for_url('**/avtovyshki/#kolenchataya*')
        assert q('#f-platform-place').input_value() == 'Химки'
        assert q('#f-platform-shifts').input_value() == '2'
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        q('[data-lift-need="articulated"]').click()
        assert q('#f-platform-boom').input_value() == 'Коленчатая'
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        draft = p.evaluate("""() => {
          document.getElementById('orderForm').requestSubmit()
          return window.draft
        }""")
        assert draft and 'Обязательный тип стрелы: Коленчатая' in draft, draft
        assert 'Телескопическая' not in draft and '₽' not in draft, draft
        assert not q('#f-platform-estimate').input_value()
        q('[data-lift-need="scope"]').first.click()
        assert q('#f-platform-boom').input_value() == 'Телескопическая'
    assert not errors, errors
    ctx.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
