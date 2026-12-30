"""Проверка трёх заявок в изолированном браузере. Отправка в сеть отключена."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 830}, reduced_motion='reduce')
    page.route('**/*', offline)
    page.set_default_timeout(4200)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    q = page.locator

    def go(path):
        page.goto(HOST + path)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert q('a[href*="widget/request/company/70687106645"]:visible').count() == 1
        assert q('.order-fallback a[href*="widget/request/company/70687106645"]').count() == 1

    def order(*parts):
        q('#f-phone').fill('70000000000')
        q('#f-consent').check(force=True)
        q('form button[type=submit]').click()
        page.wait_for_function("typeof window.draft === 'string'")
        draft = page.evaluate('window.draft')
        for s in parts:
            assert s in draft, (s, draft)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

    go('/manipulyatory/')
    q('a[href="#f-install-plan"]').click()
    q('#f-install-plan').select_option(index=1)
    q('#f-install-basket').fill('Высота 14 м, вылет 6 м, два человека, 205 кг')
    q('#f-lift-mass').fill('180')
    order('Работа у фасада: Удерживать груз', 'Люлька: Высота 14 м', '205 кг', '180', HOST+'/manipulyatory/')

    go('/geo/korolev/')
    for n in ('25', '32'):
        q('a[href="#order"][data-class="'+n+',28"][data-local-mode="both"]').last.click()
        assert q('#local-mode').input_value() == 'both'
        assert q('#local-lift-class').input_value() == '28'
        assert q('#local-crane-class').input_value() == n
    order('32 т', '28 м', 'Королёв', HOST+'/geo/korolev/')
    go('/geo/korolev/')
    q('a[data-local-mode="lift"][data-class="18"]').last.click()
    assert q('#local-lift-class').input_value() == '18'

    go('/geo/klin/')
    q('#klin-use').click()
    for n in ('18', '22'):
        q('#klin-task').select_option(label='Автовышка '+n+' м, проверить '+('вылет' if n == '18' else 'проезд'))
        assert '7 ч 30 мин' in q('#klin-summary').input_value()
    q('#klin-points').fill('Ворота 1, высота 12 м, вылет 5 м')
    order('Автовышка 22 м', '7 ч 30 мин', 'Рабочие точки: Ворота 1', HOST+'/geo/klin/')
    for n in ('18-metrov', '22-metra'):
        go('/geo/klin/')
        q('a[href^="/avtovyshki/'+n+'/#order"]').click()
        assert q('#f-platform-place').input_value() == 'Клин'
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
