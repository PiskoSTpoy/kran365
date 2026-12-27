"""Проверка заявок на вышки 15 и 20 м и примера MX 210. Все запросы только к локальной копии."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
from build_pages import VYSHKI


def check(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 840},
                            reduced_motion='reduce', service_workers='block')
    page.set_default_timeout(4500)
    page.route('**/*', cat.offline)
    errors, methods = [], set()
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda request: methods.add(request.method))
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => window.draft = text}});
        window.print = () => { window.sheet = document.getElementById('platform-sheet').textContent; };
    """)
    q = page.locator
    cls = q('#f-platform-class')
    point = q('#f-platform-height')
    floor = q('#f-platform-floor')
    warning = q('#platform-check')
    estimate = q('#f-platform-estimate')
    total = q('#platform-total')
    two_shifts = f'{2 * dict(VYSHKI)[21]:,} ₽'.replace(',', ' ')

    def visit(path):
        page.goto(cat.HOST + path)
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('e=>e.checked=true')
        q('#f-platform-shifts').fill('2')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')

    def choose(key):
        q(f'[data-lift-need="{key}"]').first.click()
        assert not q('#order-copy-text').input_value(), key

    def draft():
        text = page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""").replace(chr(160), ' ')
        assert 'Число смен: 2' in text, text
        return text

    def unpriced(phrase):
        assert not estimate.input_value(), estimate.input_value()
        assert '₽' not in total.inner_text(), total.inner_text()
        text = draft()
        assert phrase in text and '₽' not in text and 'Расчёт смен:' not in text, text
        page.evaluate('window.sheet = ""')
        q('#platform-print').evaluate('el=>el.click()')
        assert page.evaluate('window.sheet').replace(chr(160), ' ').endswith(text)
        return text

    def priced():
        assert warning.is_hidden()
        assert two_shifts in total.inner_text().replace(chr(160), ' ')
        assert two_shifts in draft()

    visit('/avtovyshki/')
    cls.select_option(label='21 м')
    priced()
    for size in (15, 20):
        for mode, word in [('exact', 'Именно'), ('min', 'От')]:
            choose(f'{mode}-{size}')
            assert cls.input_value().startswith(f'{word} {size} м по ТЗ')
            unpriced(f'{word} {size} м по ТЗ')
    choose('point-20')
    assert point.input_value() == '20' and not floor.input_value()
    unpriced('Высота точки работы (м): 20')
    choose('floor-20')
    assert floor.input_value() == '20' and not point.input_value()
    unpriced('Высота пола люльки (м): 20')
    choose('exact-20')
    assert not floor.input_value() and not point.input_value()
    unpriced('Именно 20 м по ТЗ')

    visit('/avtovyshki/21-metrov/')
    priced()
    choose('exact-20')
    unpriced('Именно 20 м по ТЗ')
    choose('floor-20')
    assert floor.input_value() == '20' and not point.input_value()
    unpriced('Высота пола люльки (м): 20')
    cls.select_option(label='21 м')
    assert warning.is_visible() and 'MX 210' in warning.inner_text(), warning.inner_text()
    assert floor.input_value() == '20'
    text = unpriced('Высота пола люльки (м): 20')
    assert 'цена по запросу' in text.lower() and 'Именно 20 м' not in text, text
    if shots:
        warning.evaluate('el=>window.scrollBy(0,el.getBoundingClientRect().top-135)')
        page.screenshot(path=str(shots / f'lift-twenty-{width}.png'))
    floor.fill('19,3 м')
    unpriced('19,3 м')
    floor.fill('19,2')
    priced()
    floor.fill('')
    point.fill('20')
    assert 'Высота точки работы (м): 20' in draft()
    priced()
    point.fill('')
    priced()
    assert methods == {'GET'} and not errors, (methods, errors)
    print(width, '15/20 m, point vs basket floor, MX 210 threshold, draft and print OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width, args.shots)
        browser.close()
