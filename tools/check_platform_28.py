"""Заявка на 28 или 32 м. Примеры моделей, ограничения и сравнение без отправки."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
from build_pages import VYSHKI


def check(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 840}, reduced_motion='reduce')
    page.set_default_timeout(4500)
    page.route('**/*', cat.offline)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async msg => window.draft = msg}});
        window.print = () => {window.sheet = document.getElementById('platform-sheet').textContent};
    """)
    q = page.locator
    rates = dict(VYSHKI)

    def money(n):
        return f'{n:,} ₽'.replace(',', ' ')

    def visit(path):
        page.goto(cat.HOST + path)
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('e=>e.checked=true')
        q('#f-platform-shifts').fill('2')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')

    def draft():
        return page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""").replace(chr(160), ' ')

    def unpriced(phrase):
        assert not q('#f-platform-estimate').input_value()
        assert '₽' not in q('#platform-total').inner_text()
        text = draft()
        assert '₽' not in text and 'цена по запросу' in text and phrase in text, text
        q('#platform-print').evaluate('el=>el.click()')
        assert page.evaluate('window.sheet').replace(chr(160), ' ').endswith(text)

    cls = q('#f-platform-class')
    point = q('#f-platform-height')
    floor = q('#f-platform-floor')
    load = q('#f-platform-load')
    distance = q('#f-platform-offset')
    visit('/avtovyshki/28-metrov/')
    block = q('#vysota-28-ili-32')
    assert block.locator('nav.toc').count() == 0 and q('main nav.toc').count() == 1
    assert money(rates[32]-rates[28]) in block.inner_text().replace(chr(160), ' ')
    assert block.locator('a[href*="palfinger.com"]').count() == 1
    assert block.locator('a[href*="multitelgroup.com"]').count() == 1
    if shots:
        block.evaluate('el=>window.scrollBy(0,el.getBoundingClientRect().top-75)')
        page.screenshot(path=str(shots / f'platform-28-{width}.png'))
    q('[data-lift-need="floor-28"]').click()
    assert floor.input_value() == '28' and not point.input_value()
    unpriced('Высота пола люльки (м): 28')
    q('[data-lift-need="point-28"]').click()
    assert point.input_value() == '28' and not floor.input_value()
    assert money(2*rates[28]) in draft()
    q('[data-lift-need="floor-28"]').click()
    assert not point.input_value()
    q('[data-lift-need="exact-30"]').click()
    assert not floor.input_value()
    floor.fill('25,5')
    q('[data-lift-need="point-28"]').click()
    assert floor.input_value() == '25,5'
    floor.fill('')
    point.fill('')
    for field, value in [(floor, '27'), (floor, '26,1 м'), (distance, '20'), (distance, '18.81 м'),
                         (load, '350'), (load, '301 кг'), (load, '200–260')]:
        field.fill(value)
        assert 'P 280 CK' in q('#platform-check').inner_text() or field == load
        unpriced(value)
        field.fill('')
        assert money(2*rates[28]) in draft()
    for size in (28, 32):
        visit(f'/avtovyshki/{size}-metrov/')
        q('[data-pair-request="28-32"]').click()
        text = draft()
        assert '28 м — 42 600 ₽' in text and '32 м — от 47 760 ₽' in text, text
        assert all(money(2*n) in text for n in (rates[28], rates[32], rates[32]-rates[28])), text
        floor.evaluate("e=>e.closest('details').open=true")
        floor.fill('27')
        unpriced('Сравнить 28 и 32 м')
        cls.select_option(label='32 м')
        assert money(2*rates[32]) in draft()
        floor.fill('30,3')
        unpriced('30,3')
        floor.fill('')
        distance.fill('24')
        load.fill('280')
        unpriced('280')
        distance.fill('')
        load.fill('301')
        unpriced('301')
        load.fill('')
        assert money(2*rates[32]) in draft()
    assert not errors, errors
    page.close()
    print(width, '28/32 m, comparison, example limits, draft and print OK')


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
