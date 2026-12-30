"""Проверка выбора модели без подключения к сайту и передачи заявки."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from chassis_hire import SLUG, LIGHT


def verify(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 825}, reduced_motion='reduce',
                            service_workers='block', is_mobile=width < 700)
    page.context.route('**/*', offline)
    errors, methods = [], set()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda req: methods.add(req.method))
    page.set_default_timeout(3500)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    page.goto(f'{HOST}/{SLUG}/')
    q = page.locator
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert q('#do-45').count() == q('#ballast-90').count() == 1
    assert q('#do-45 ~ div table').count() > 0
    q('#f-phone').fill('70000000000')
    q('#f-order-address').fill('Объект 3322')
    q('#f-consent').evaluate("el=>el.checked=true")
    q('#f-replacement').select_option(index=1)
    q('#f-lift-pickup').fill('5')
    q('#f-lift-reach').fill('10')
    models = [m[0] for m in LIGHT] + ['Liebherr LTM 1090-4.2']
    for name in models:
        q(f'[data-request-model="{name}"]').click()
        assert q('#f-crane-model').input_value() == name
        msg = page.evaluate("""()=>{window.draft='';
            document.getElementById('orderForm').requestSubmit();return window.draft}""")
        assert all(t in msg for t in (name, 'Объект 3322', 'Только модель по проекту', 'заборе (м): 5', 'установке (м): 10')), msg
        assert not any(x in msg for x in models if name != x), msg
        assert '3322' not in page.url and page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors and methods == {'GET'}, (errors, methods)
    page.close()
    print(width, 'Кран на спецшасси, четыре модели, два вылета и запрет замены OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in [320, 390, 1280]:
            verify(browser, width)
        browser.close()
