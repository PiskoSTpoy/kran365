"""Проверка заказов и переходов в Chromium без выхода в сеть."""
from playwright.sync_api import sync_playwright

from check_catalog_order import HOST, offline
from cabin_move import URL


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 820}, reduced_motion='reduce')
    page.route('**/*', offline)
    page.set_default_timeout(4000)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    q = page.locator

    def screen():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url

    def visit(path):
        page.goto(HOST + path)
        screen()

    visit('/avtokrany/25-tonn/')
    q(f'a[href="{URL}#dva-vyleta"]').click()
    assert page.url.endswith(URL+'#dva-vyleta')
    screen()
    q('#cabin-task').select_option(index=1)
    values = {'cabin-size': '6 × 2,4 × 2,6', 'cabin-route': 'Пушкино, один участок',
              'f-lift-pickup': '7', 'f-lift-reach': '12', 'f-lift-mass': '2,8',
              'f-lift-window': 'с 8 до 16', 'f-crane-access': 'Проём 4 м'}
    for field, value in values.items():
        q('#'+field).fill(value)
    q('#f-phone').fill('70000000000')
    q('#f-consent').check(force=True)
    q('form button[type=submit]').click()
    page.wait_for_function("typeof window.draft === 'string'")
    draft = page.evaluate('window.draft')
    for s in ('Переставить на одном участке', 'Вылет при заборе (м): 7', 'Вылет при установке (м): 12',
              HOST+URL, *values.values()):
        assert s in draft, (s, draft)
    screen()

    visit('/geo/pushkino/')
    q('a[href*="avtovyshka-dlya-montazha-vyvesok/#order"]').first.click()
    assert q('#f-platform-place').input_value() == 'Пушкино'
    visit('/geo/balashiha/')
    q('a[href$="kondicionerov/#dve-steny"]').click()
    assert page.url.endswith('#dve-steny')
    visit('/geo/podolsk/')
    q('a[href$="avtovyshki/#kvarts"]').click()
    assert page.url.endswith('/geo/podolsk/avtovyshki/#kvarts')
    for height in (18, 28):
        visit('/geo/podolsk/avtovyshki/')
        q('#kvarts ~ p a[href^="/avtovyshki/'+str(height)+'-metrov/#order"]').first.click()
        assert q('#f-platform-place').input_value() == 'Подольск'
        assert q('#f-platform-shifts').input_value() == '1'
    assert not errors, errors
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
