"""Цены вышек в подборе МО. Chromium без сети, без отправки заявок."""
import argparse
import csv
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

REGION = '/geo/moskovskaya-oblast/'
CATALOG = '/avtovyshki/'
PRIVATE = 'SITE-77-PRIVATE'
TOWN = 'Коломна'


def check(browser, site, rates, width):
    mobile = width < 700
    page = browser.new_page(viewport={'width': width, 'height': 844}, is_mobile=mobile,
                            has_touch=mobile, reduced_motion='reduce', service_workers='block')
    page.context.route('**/*', site.offline)
    page.set_default_timeout(9000)
    page.add_init_script("""
        addEventListener('pageshow', () => setTimeout(() => window.ready77 = true, 0));
        addEventListener('submit', e => {
            e.preventDefault();
            e.stopImmediatePropagation();
            throw Error('unexpected submit');
        }, true);
    """)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.context.on('request', lambda req: errors.append(req.url) if req.method != 'GET' or
                    any(x in unquote_plus(req.url) for x in (PRIVATE, '22,75')) else None)
    q = page.locator

    def ready():
        page.wait_for_function('window.ready77 === true')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
        assert not errors, errors

    def visit(path):
        page.goto(site.HOST + path)
        ready()

    def click(selector):
        link = q(selector).first
        link.tap() if mobile else link.click()

    def follow(selector, path, **expected):
        url = q(selector).first.evaluate('a=>a.href')
        dest = urlsplit(url)
        params = parse_qs(dest.fragment.partition('?')[2], keep_blank_values=True)
        assert dest.path == path and not dest.query, url
        assert params == {k: [str(v)] for k, v in expected.items()}, url
        assert all(not any(key in unquote_plus(a) for key in (PRIVATE, '22,75'))
                   for a in q('a[href]').evaluate_all('links=>links.map(a=>a.href)'))
        click(selector)
        page.wait_for_url(url)
        ready()

    def money(n):
        return f'{n:,} ₽'.replace(',', ' ')

    def label():
        return ' '.join(q('#mo-height').inner_text().split())

    def verify(h, days, special=False):
        message = label()
        assert 'Пример' not in message and (h == 18 or '18 м' not in message), message
        if h:
            assert f'{h} м' in message, message
        if days:
            assert f'{days} смен' in message, message
        amount = 0 if special or not days else rates.get(h, 0) * days
        if amount:
            assert money(amount) in message and 'без подачи' in message, message
        else:
            assert '₽' not in message and 'по запросу' in message, message
        if q('#mo-pair-on').is_checked():
            for value in (q('#mo-pair-text').input_value(), q('#mo-sum').inner_text()):
                lines = [' '.join(line.split()) for line in value.splitlines() if line.startswith('Автовышка ')]
                if days:
                    assert len(lines) == 1, value
                    assert (money(amount) in lines[0] if amount else '₽' not in lines[0]), lines
        ready()

    visit(REGION)
    assert 'Пример' in label() and '18 м' in label() and money(rates[18]) in label(), label()
    q('#mo-query').fill('Истра')
    click('[data-town="Истра"] [data-mo-pick]')
    verify(None, 1)
    click('#mo-both')
    metres, period = q('#mo-metres'), q('#mo-period')
    for h in rates:
        metres.select_option(str(h))
        for days in (1, 2, 5, 21):
            period.fill(str(days))
            verify(h, days)
    metres.select_option('45')
    for bad in ('', '0', '1.5', '10000'):
        period.fill(bad)
        verify(45, None)
        assert 'shifts=' not in q('#mo-lift').get_attribute('href')
    period.fill('2')
    for h in (45, 50, None, 45, None):
        if h:
            metres.select_option(str(h))
        else:
            metres.select_option(label='Подобрать')
        verify(h, 2)
    q('#mo-access').fill(PRIVATE)
    follow('#mo-lift', CATALOG, place='Истра', shifts=2)
    assert not q('#f-platform-estimate').input_value()
    print(width, 'all prices, invalid terms and reset OK', flush=True)

    district = '[data-platform-district]:visible'
    for h in (18, 28, 45, 50):
        card = f'{CATALOG}{h}-metrov/'
        visit(card)
        q('#f-platform-place').fill(TOWN)
        q('#f-platform-address').fill(PRIVATE)
        q('#f-platform-shifts').fill('2')
        extra = {}
        if h == 28:
            q('#f-platform-terrain').select_option(index=1)
            q('#f-platform-compact').check()
            extra = dict(access='offroad', compact=1)
        follow(district, REGION, place=TOWN, shifts=2, **extra)
        verify(h, 2, bool(extra))
        click('#mo-both')
        verify(h, 2, bool(extra))
        q('#mo-when').fill(PRIVATE)
        follow('#mo-lift', card, place=TOWN, shifts=2, **extra)
        assert q('#f-platform-class').input_value() == f'{h} м'
        assert q('#f-platform-place').input_value() == TOWN
        assert q('#f-platform-shifts').input_value() == '2'
        estimate = ' '.join(q('#f-platform-estimate').input_value().split())
        assert (money(rates[h]*2) in estimate if rates[h] and not extra else "₽" not in estimate), estimate
    print(width, 'four cards, round trips and access OK', flush=True)

    click('[data-lift-need="floor-50"]')
    follow(district, REGION, place=TOWN, shifts=2, need='floor-50')
    verify(50, 2, True)
    assert 'Пол люльки' in label()
    click('#mo-both')
    q('#mo-hourly').check()
    q('#mo-hours').select_option('3')
    verify(50, None, True)
    assert '3 ч' in label()
    follow('#mo-lift', card, place=TOWN, hours=3, need='floor-50')
    assert q('#f-platform-floor').input_value() == '50'
    assert '₽' not in q('#f-platform-estimate').input_value()

    visit(CATALOG + '21-metrov/')
    q('#f-platform-place').fill(TOWN)
    q('#f-platform-shifts').fill('2')
    q('details:has(#f-platform-floor) > summary').last.click()
    q('#f-platform-floor').fill('22,75')
    follow(district, REGION, place=TOWN, shifts=2, review='height')
    verify(None, 2, True)
    click('#mo-both')
    metres.select_option('45')
    verify(45, 2, True)
    assert 'повторно' in label()
    follow('#mo-lift', CATALOG + '45-metrov/', place=TOWN, shifts=2, review='height')
    assert not q('#f-platform-estimate').input_value() and not q('#f-platform-floor').input_value()
    follow(district, REGION, place=TOWN, shifts=2, review='height')
    verify(None, 2, True)
    assert not errors, errors
    page.close()
    print(width, 'floor 50, hours, manual height and privacy OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    sys.path.insert(0, str(root / 'tools'))
    import check_catalog_order as site
    site.ROOT = root
    with (root / 'kran365-avtovyshki.csv').open(encoding='utf-8-sig') as f:
        prices = {int(row[1].split()[1]): int(row[2] or 0) for row in list(csv.reader(f, delimiter=';'))[1:]}
    assert set(prices) == {18, 21, 28, 32, 40, 45, 50} and prices[50] == 0
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        for size in (390, 1366):
            check(chromium, site, prices, size)
        chromium.close()
