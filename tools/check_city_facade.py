"""Переходы от города к заявке для фасада без сетевых запросов."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from city_facade import KOR, REU, SH, GATE, MINI, AC, SIGN


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 800}, reduced_motion='reduce')
    page.route('**/*', offline)
    errors = []
    page.on('pageerror', lambda x: errors.append(str(x)))
    page.set_default_timeout(4700)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    q = page.locator

    def screen():
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url

    def visit(file):
        page.goto(HOST + '/' + file.removesuffix('index.html'))
        screen()

    def follow(file, selector=''):
        q(selector or 'a[href^="/'+file.removesuffix('index.html')+'"]').first.click()
        page.wait_for_url('**/' + file.removesuffix('index.html') + '**')
        screen()

    def draft(*values):
        q('#f-phone').fill('70000000000')
        q('#f-consent').check(force=True)
        page.evaluate("window.draft='';document.getElementById('orderForm').requestSubmit()")
        page.wait_for_function("!!window.draft")
        content = page.evaluate('window.draft').replace(chr(160), ' ')
        assert all(v in content for v in values), (values, content)
        screen()
        return content

    visit(KOR)
    for n in ('1', '2'):
        q('.local-rates a[data-class="22"][data-term="'+n+'"]').click()
        assert q('#local-lift-class').input_value() == '22'
        assert q('#local-lift-shifts').input_value() == n
    draft('22 м', 'Королёв', 'по запросу')
    follow(GATE)
    assert q('#f-platform-place').input_value() == 'Королёв'
    assert q('#f-platform-shifts').input_value() == '2'
    for size in ('15', '16'):
        visit(REU)
        follow(MINI, '[data-mini-size="'+size+'"]')
        assert q('#f-platform-place').input_value() == 'Реутов'
        assert size in q('#f-platform-class').input_value()
        assert q('#f-platform-compact').is_checked()
        draft('Реутов', size + ' м')
    visit(REU)
    q('[data-class="15"][data-local-mode="lift"]').first.click()
    follow(AC)
    assert q('#ac-address').input_value() == 'Реутов', page.url
    assert q('#ac-mini').input_value().startswith('15'), page.url
    q('#ac-address').fill('Реутов, со двора')
    draft('Реутов, со двора', '15 м по заданию')
    q('#ac-equipment').select_option(index=1)
    assert '15 м по заданию' not in draft('Автокран для блока')
    visit(REU)
    q('#f-order-area').fill('Химки')
    follow(MINI, '[data-mini-size="16"]')
    assert q('#f-platform-place').input_value() == 'Химки' and '16 м' in q('#f-platform-class').input_value()
    visit(REU)
    q('[data-class="16"][data-local-mode="lift"]').first.click()
    q('#local-lift-class').select_option('21')
    q('#local-lift-shifts').select_option('2')
    q('#f-order-address').fill('Ворота 36')
    follow(AC)
    assert q('#ac-days').input_value() == '2' and q('#ac-mini').input_value().startswith('21')
    assert 'Ворота 36' not in draft('Реутов', '21 м по заданию', 'Число смен: 2')
    visit(SH)
    follow(SIGN, '#vyveska-v-shchelkovo ~ p a[href^="/uslugi/avtovyshka-dlya-montazha-vyvesok/"]')
    assert q('#f-platform-place').input_value() == 'Щёлково'
    assert q('a[href*="widget/request/company/70687106645"]:visible').count() == 1
    q('#sign-add').click()
    q('#sign-stops input').first.fill('Вход со стороны площади')
    draft('Щёлково', 'Вход со стороны площади')
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
