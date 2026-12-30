"""Проверка полной смены и 7+1 без отправки заявки."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 815}, reduced_motion='reduce')
    page.route('**/*', offline)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.set_default_timeout(4700)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    q = page.locator
    for slug, city in [('korolev', 'Королёв'), ('shchelkovo', 'Щёлково')]:
        page.goto(HOST + '/geo/' + slug + '/')
        q('a[href^="/avtovyshki/28-metrov/#smena-28"]').first.click()
        q('#compare28').wait_for()
        assert q('#f-platform-place').input_value() == city, page.url
    page.goto(HOST + '/avtovyshki/28-metrov/#smena-28?place=Щёлково&shifts=2')
    assert q('#c28-days').input_value() == '2'

    def fill(name, value):
        q('#c28-' + name).fill(value)

    def expect(name, text):
        value = q('#c28-' + name).inner_text().replace(chr(160), ' ')
        assert text in value, value
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')

    expect('base', '42 600 ₽ без подачи')
    q('#c28-other summary').click()
    fill('price', '20 100')
    fill('hour', '3000')
    fill('extra', '0')
    expect('diff', '46 200 ₽')
    expect('diff', 'нужна сумма подачи')
    fill('trip', '3 600')
    expect('diff', 'суммы равны')
    fill('trip', '3700,55')
    expect('diff', '7+1 дешевле на 100,55 ₽')
    fill('trip', '-1')
    assert q('#c28-apply').is_disabled()
    fill('days', '1')
    assert not q('#c28-trip').input_value() and not q('#c28-extra').input_value()
    fill('trip', '3000')
    expect('base', '24 300 ₽')
    fill('days', '2')
    assert not q('#c28-trip').input_value()
    expect('base', '42 600 ₽ без подачи')
    fill('days', '0')
    expect('base', '9999')
    fill('days', '3')
    fill('extra', '0')
    fill('trip', '1 200')
    expect('base', '65 100 ₽')
    expect('diff', 'КРАН365 дешевле на 4 200 ₽')
    q('#c28-apply').click()
    assert q('#f-platform-shifts').input_value() == '3'
    q('#f-platform-address').fill('Ворота 4')
    q('#f-platform-time').fill('с 9 до 17')
    q('#f-phone').fill('70000000000')
    q('#f-consent').check(force=True)
    q('#orderForm button[type=submit]').click()
    page.wait_for_function("!!window.draft")
    draft = page.evaluate('window.draft').replace(chr(160), ' ')
    assert all(s in draft for s in ['Ворота 4','Щёлково','65 100 ₽','1 200 ₽','с 9 до 17']), draft
    assert all(s not in draft for s in ['20 100','20100','69 300','69300','4200','3 000']), draft
    q('#f-platform-place').fill('Королёв')
    assert not q('#c28-request').input_value() and not q('#c28-trip').input_value()
    assert not q('[data-copy-draft]').is_visible()
    q('#f-platform-class').select_option(label='32 м')
    q('#c28-apply').click()
    expect('note','другие условия')
    assert not q('#c28-request').input_value()
    assert not errors, errors
    print(width, 'OK')
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
