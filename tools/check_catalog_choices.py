"""Сравнение классов для двух машин и сохранение ограничений при переходе из каталога."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


CATALOG = '/avtovyshki/'
CARD = CATALOG + '21-metrov/'
MARKER = 'PRIVATE-CATALOG'


def check(browser, width):
    p = browser.new_page(viewport={'width': width, 'height': 844}, is_mobile=width < 700,
                         has_touch=width < 700, reduced_motion='reduce', service_workers='block')
    p.context.route('**/*', cat.offline)
    p.set_default_timeout(6500)
    p.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => window.draft = text}});
        addEventListener('pageshow', () => setTimeout(() => window.loaded = true, 0));
    """)
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    p.context.on('request', lambda req: errors.append(req.url) if req.method != 'GET' or
                 MARKER in unquote_plus(req.url) else None)
    q = p.locator
    two = q('#f-platform-two')
    floor = q('#f-platform-floor')
    height = q('#f-platform-class')
    shifts = q('#f-platform-shifts')

    def ready():
        p.wait_for_function('window.loaded === true')
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'), p.url

    def visit(path=CATALOG):
        p.goto('about:blank')
        p.goto(cat.HOST + path)
        ready()
        q('#f-platform-place').fill('Коломна')
        shifts.fill('2')

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        p.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').dispatchEvent(new Event('submit', {bubbles:true, cancelable:true}));
        }""")
        p.wait_for_function('!!window.draft')
        text = p.evaluate('window.draft')
        assert text == q('#order-copy-text').input_value()
        return ' '.join(text.split())

    def compare(pair):
        q(f'[data-pair-request="{pair}"]').first.click()

    def expect_two(pair):
        text = draft()
        assert two.is_checked() and pair.replace('-', ' и ') + ' м' in text
        assert 'Две вышки одновременно' in text and 'нужна одна' not in text.lower(), text
        assert '₽' not in text and not q('#f-platform-estimate').input_value()
        assert 'two=1' in q('[data-platform-district]').first.get_attribute('href')

    for first in ('two', 'pair'):
        visit()
        if first == 'pair':
            compare('40-45')
        q('[data-lift-need="two"]').first.click()
        if first == 'two':
            compare('40-45')
        expect_two('40-45')
        q('#lift-fast-period').select_option('h3')
        expect_two('40-45')
        q('#lift-fast-period').select_option('2')
        two.evaluate("e => { const d=e.closest('details'); if (d) d.open=true; }")
        two.uncheck()
        text = draft()
        assert 'Нужна одна машина' in text and 'Две вышки' not in text
        assert '65 600 ₽' in text and '74 840 ₽' in text, text
    for size, pair in [(28, '28-32'), (45, '45-50')]:
        visit(CATALOG + f'{size}-metrov/#two=1')
        compare(pair)
        expect_two(pair)

    for manual in (False, True):
        for fixed in (False, True):
            visit()
            q('#f-platform-address').fill(MARKER)
            q('[data-lift-need="floor-22"]').first.click()
            if manual:
                floor.fill('22,75')
            height.select_option(label='21 м')
            assert q('#platform-check').is_visible() and '₽' not in draft()
            selector = f'a[href^="{CARD}"]' + ('[data-term="3"]' if fixed else ':not([data-term])')
            link = q(selector + ':visible').first
            url = link.evaluate('a => a.href')
            terms = {'place': ['Коломна'], 'shifts': ['3' if fixed else '2']}
            terms.update({'review': ['height']} if manual else {'need': ['floor-22']})
            assert parse_qs(urlsplit(url).fragment.removeprefix('order?')) == terms, url
            urls = q('a[href]').evaluate_all('links => links.map(a => a.href)')
            assert all(not any(token in unquote_plus(u) for token in [MARKER, '22,75','70000000000']) for u in urls)
            link.click()
            p.wait_for_url(url)
            ready()
            assert height.input_value() == '21 м' and shifts.input_value() == terms['shifts'][0]
            assert not q('#f-platform-address').input_value()
            assert q('#platform-check').is_visible() and not q('#f-platform-estimate').input_value()
            assert '₽' not in draft() and '₽' not in q('#lift-fast-output').inner_text()
            if manual:
                assert not floor.input_value() and 'вручную' in q('#platform-check').inner_text()
                height.select_option(label='28 м')
                assert 'вручную' in q('#platform-check').inner_text() and '₽' not in draft()
                height.select_option(label='21 м')
                assert '₽' not in draft()
                floor.fill('18')
                assert '₽' in draft()
                floor.fill('')
                assert '₽' not in draft()
                floor.fill('22,75')
                assert '₽' not in draft()
            else:
                assert floor.input_value() == '22' and 'Высота пола люльки (м): 22' in draft()
            floor.fill('18')
            assert ('59 700 ₽' if fixed else '39 800 ₽') in draft()
    assert not errors, errors
    p.close()
    print(width, 'two lifts and all three pairs, preset and manual floor, class and tariff links OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (390, 1366):
            check(browser, width)
        browser.close()
