"""Расчёт отметки окна, перенос и изменение данных в форме. Только офлайн."""
from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def test(browser, width):
    ctx = browser.new_context(viewport={'width': width, 'height': 850},
                              reduced_motion='reduce', offline=True, service_workers='block')
    ctx.route('**/*', cat.offline)
    p = ctx.new_page()
    p.set_default_timeout(4000)
    p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>window.draft=t}})")
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('request', lambda r: errors.append(r.url) if r.method != 'GET' else None)
    p.goto(cat.HOST + '/avtovyshki/28-metrov/')
    q = p.locator
    apply, point, result = q('#win-apply'), q('#f-platform-height'), q('#win-result')
    floor, first, step = [q('#win-' + x) for x in ('floor', 'first', 'step')]
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('el => el.checked = true')
    q('#f-platform-shifts').fill('2')
    q('#f-platform-place').fill('Химки')
    assert apply.is_hidden()
    for n, base, pitch in (('9,5', '3', '3'), ('0', '3', '3'), ('9', '-2', '3'),
                           ('9', '3.125', '3'), ('9', '3', '0'), ('1', '0', '3')):
        floor.fill(n)
        first.fill(base)
        step.fill(pitch)
        assert apply.is_hidden(), (n, base, pitch)
    floor.fill('9')
    first.fill('3')
    assert '27 м' in result.inner_text()
    apply.click()
    assert point.input_value() == '27' and point.is_visible()
    assert not q('#f-platform-floor').input_value()
    first.fill('5')
    assert not point.input_value()
    assert '29 м' in result.inner_text() and 'недостаточно' in result.inner_text()
    apply.click()
    assert point.input_value() == '29'
    assert not q('#f-platform-estimate').input_value()
    assert '₽' not in q('#platform-total').inner_text()
    text = p.evaluate("() => {document.getElementById('orderForm').requestSubmit(); return window.draft}")
    assert text and all(t in text for t in ('Высота точки работы (м): 29','Химки','Число смен: 2')), text
    assert '₽' not in text, text
    first.fill('3,15')
    assert not point.input_value() and not q('#order-copy-text').input_value()
    point.fill('24')
    step.fill('3.1')
    assert point.input_value() == '24' and 'Заменить' in apply.inner_text()
    assert '27,95 м' in result.inner_text()
    apply.click()
    assert point.input_value() == '27,95'
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors, errors
    ctx.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            test(browser, width)
        browser.close()
