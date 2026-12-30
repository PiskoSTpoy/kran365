"""Проверка коммерческих переходов и заявок без внешних запросов."""
from playwright.sync_api import sync_playwright

from check_catalog_order import HOST, offline
from site_hire import ROOF_TASK


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 810}, reduced_motion='reduce')
    page.route('**/*', offline)
    page.set_default_timeout(4300)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    q = page.locator

    def screen():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url

    def visit(path):
        page.goto(HOST + path)
        screen()
        assert q('a[href*="widget/request/company/70687106645"]:visible').count() == 1

    def copy(*parts):
        q('#f-phone').fill('70000000000')
        q('#f-consent').check(force=True)
        q('form button[type=submit]').click()
        page.wait_for_function("typeof window.draft === 'string'")
        draft = page.evaluate('window.draft')
        for s in parts:
            assert s in draft, (s, draft)
        screen()

    visit('/blog/skolko-stoit-arenda-krana/')
    assert '5 970 ₽' in q('.prose').inner_text()
    q('a[href="/avtokrany/25-tonn/#short-order"]').first.click()
    q('#short-order').wait_for(state='visible')
    visit('/uslugi/podem-na-kryshu/')
    q('a[data-roof-task="'+ROOF_TASK+'"]').click()
    assert q('#f-roof-operation').input_value() == ROOF_TASK
    assert q('#roof-work').input_value() == ROOF_TASK
    q('#f-lift-reach').fill('21')
    q('#f-comment').fill('Шесть пачек утеплителя')
    copy(ROOF_TASK, 'Шесть пачек утеплителя', '21', '/uslugi/podem-na-kryshu/')
    visit('/avtovyshki/32-metrov/')
    q('a[href="#f-platform-gate"]').first.click()
    q('#f-platform-gate').fill('3,1 × 3,8')
    q('#f-platform-pads').fill('Слева 1,5 м, справа 3,5 м')
    q('#f-platform-place').fill('Москва')
    copy('Проезд (м): 3,1 × 3,8', 'Место под опоры (м): Слева 1,5 м, справа 3,5 м', '/avtovyshki/32-metrov/')
    for path in ('/blog/montazh-metallokonstrukciy-avtokranom/', '/uslugi/montazh-metallokonstrukciy/', '/avtokrany/60-tonn/'):
        visit(path)
    q('a[href="#f-lift-pickup"]').first.click()
    q('#f-lift-pickup').wait_for(state='visible')
    assert not errors, errors
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
