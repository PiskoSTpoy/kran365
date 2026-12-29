"""Выбор компактных вышек 15/16 м и возврат в каталог. Без сети и отправок."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


CATALOG = '/avtovyshki/'
COMPACT = CATALOG + '16-metrov/'
EIGHTEEN = CATALOG + '18-metrov/'
PRIVATE = 'GATE-16-TEST'


def check(browser, width):
    mobile = width < 700
    context = browser.new_context(viewport={'width': width, 'height': 844}, is_mobile=mobile,
                                  has_touch=mobile, reduced_motion='reduce',
                                  offline=True, service_workers='block')
    context.route('**/*', cat.offline)
    errors = []
    context.on('request', lambda r: errors.append(r.url) if r.method != 'GET' or
               PRIVATE in unquote_plus(r.url) else None)
    page = context.new_page()
    page.set_default_timeout(6000)
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async msg => window.draft = msg}});
        addEventListener('pageshow', () => setTimeout(() => window.ready16 = true, 0));
    """)
    q = page.locator
    place, address, shifts, cls, compact, gate = (
        q('#f-platform-' + key) for key in ('place', 'address', 'shifts', 'class', 'compact', 'gate'))

    def ready():
        page.wait_for_function('window.ready16 === true')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, page.url)
        assert not errors, errors

    def click(link):
        link.tap() if mobile else link.click()

    def verify(spec):
        mode, metres = spec.split('-')
        expected = ('Именно ' if mode == 'exact' else 'От ') + metres + ' м по ТЗ, ставка по запросу'
        assert cls.input_value() == expected, (page.url, cls.input_value(), expected)
        assert place.input_value() == 'Химки' and shifts.input_value() == '2' and compact.is_checked()
        assert not q('#f-platform-estimate').input_value() and '₽' not in q('#platform-total').inner_text()
        details = {'f-yard-turn': PRIVATE + ' поворот направо', 'f-basket-size': 'Поворот к стене'}
        yard = urlsplit(page.url).path in (COMPACT, EIGHTEEN)
        if yard:
            for key, sample in details.items():
                q('#' + key).fill(sample)
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('el => el.checked = true')
        page.evaluate("window.draft = ''; document.getElementById('orderForm').requestSubmit()")
        page.wait_for_function('Boolean(window.draft)')
        text = page.evaluate('window.draft')
        if yard:
            assert all(text.count(v) == 1 for v in details.values()), text
        else:
            assert PRIVATE not in text, text
        assert text == q('#order-copy-text').input_value()
        assert all(x in text for x in (expected, 'Химки', 'Число смен: 2', 'Компактная автовышка')), text
        assert not any(x in text for x in ('₽', 'Расчёт смен:', '18 м')), text

    def follow(path, spec):
        link = q(f'a[href^="{path}#"]:visible').first
        href = link.evaluate('a => a.href')
        url = urlsplit(href)
        assert url.path == path and not url.query, href
        assert parse_qs(url.fragment, keep_blank_values=True) == {
            'place': ['Химки'], 'shifts': ['2'], 'compact': ['1'], 'spec': [spec]}, href
        assert all(PRIVATE not in unquote_plus(a) for a in
                   q('a[href]').evaluate_all('links => links.map(a => a.href)'))
        click(link)
        page.wait_for_url(href)
        ready()
        assert not address.input_value() and not gate.input_value()
        verify(spec)

    try:
        for fragment in ('', '#spec=exact-20', '#spec=min-15&spec=exact-16',
                         '#spec=exact-15&height=18', '#spec=min-15&need=point-20'):
            page.goto('about:blank')
            page.goto(cat.HOST + COMPACT + fragment)
            ready()
            assert cls.input_value().startswith('Именно 16 м по ТЗ'), page.url
        for source in (CATALOG, EIGHTEEN):
            for spec in ('exact-15', 'min-15', 'exact-16', 'min-16'):
                page.goto(cat.HOST + source)
                ready()
                place.fill('Химки')
                shifts.fill('2')
                if source == EIGHTEEN:
                    assert cls.input_value() == '18 м' and '₽' in q('#platform-total').inner_text()
                    mode, metres = spec.split('-')
                    option = cls.locator(f'option[data-metres="{metres}"][data-spec="{mode}"]')
                    cls.select_option(value=option.get_attribute('value'))
                else:
                    click(q(f'[data-lift-need="{spec}"]:visible').first)
                click(q('[data-lift-need="compact"]:visible').first)
                verify(spec)
                address.fill(PRIVATE)
                gate.fill(PRIVATE)
                follow(COMPACT, spec)
                follow(CATALOG, spec)
        assert not errors, errors
        print(width, 'OK: catalog/18 -> 16 -> catalog, 15/16 exact/min, compact, two shifts, no price')
    finally:
        context.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    if not (cat.ROOT / COMPACT.strip('/') / 'index.html').is_file():
        parser.error('Сначала соберите страницу ' + COMPACT)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
