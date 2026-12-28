"""Офлайн-проверка заявок 45/50 м, различения рабочей точки и пола, ссылок и цен."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from check_district_need import CENTRES, REGION, district_links
from check_lift_links import SERVICES

LOW = '/avtovyshki/45-metrov/'
HIGH = '/avtovyshki/50-metrov/'
PLACE = 'д. Верея, Раменский округ'
TOWN = 'Ликино-Дулёво'
PRIVATE = 'ENTRY50TEST'
PHONE = '70000000000'


def check_url(url, path, expected, anchor=''):
    parts = urlsplit(url)
    assert (parts.scheme, parts.netloc, parts.path, parts.query) == ('https', 'kran365.ru', path, ''), url
    prefix = anchor + '?' if anchor else ''
    assert parts.fragment.startswith(prefix), url
    assert parse_qs(parts.fragment[len(prefix):], keep_blank_values=True) == expected, unquote_plus(url)


def run(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 855}, reduced_motion='reduce',
                            service_workers='block', is_mobile=width < 700, has_touch=width < 700)
    page.context.route('**/*', catalog.offline)
    page.add_init_script("""
        addEventListener('pageshow', () => setTimeout(() => window.loaded50 = true, 0));
        addEventListener('submit', e => { e.preventDefault(); e.stopImmediatePropagation(); throw Error('submit'); }, true);
    """)
    page.set_default_timeout(6000)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.context.on('request', lambda req: errors.append(req.url) if req.method != 'GET' or
                    any(x in unquote_plus(req.url) for x in (PRIVATE, PHONE)) else None)
    q = page.locator
    cls = q('#f-platform-class')
    point, floor = q('#f-platform-height'), q('#f-platform-floor')
    shifts, hourly = q('#f-platform-shifts'), q('#f-platform-short')
    place, address = q('#f-platform-place'), q('#f-platform-address')

    def ready():
        page.wait_for_function('window.loaded50 === true')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
        assert not q('#f-phone').input_value()

    def visit(path):
        page.goto('about:blank')
        page.goto(catalog.HOST + path)
        ready()

    def follow(selector, path, expected, anchor=''):
        link = q(selector + ':visible').first
        url = link.evaluate('a => a.href')
        check_url(url, path, expected, anchor)
        link.click()
        page.wait_for_url(url)
        ready()

    def cost():
        fast = q('#lift-fast-output')
        text = [q('#platform-total').inner_text(), q('#f-platform-estimate').input_value()]
        if fast.count():
            text.append(fast.inner_text())
        return ' '.join(' '.join(text).split())

    def check_form(mode, short):
        assert place.input_value() == TOWN and not address.input_value(), page.url
        assert hourly.is_checked() == short
        if short:
            assert q('#f-platform-duration').input_value() == '3 часа'
        else:
            assert shifts.input_value() == '2'
        assert cls.input_value() == 'Подобрать по задаче' and '₽' not in cost(), cost()
        assert (point.input_value(), floor.input_value()) == (('50', '') if mode == 'point' else ('', '50'))

    for path in (LOW, HIGH):
        visit(path)
        place.fill(PLACE)
        address.fill(PRIVATE)
        shifts.fill('2')
        if path == LOW:
            assert '37 420 ₽ × 2 = 74 840 ₽' in cost(), cost()
        else:
            assert '₽' not in cost(), cost()
        q('[data-pair-request="45-50"]').click()
        assert 'Цена 50 м по запросу' in cost() and '₽' not in cost(), cost()
        assert not q('#f-platform-estimate').input_value()
        cls.select_option(label='45 м')
        assert '74 840 ₽' in cost(), cost()
        cls.select_option(label='50 м')
        assert '₽' not in cost(), cost()
        cls.select_option(label='45 м')
        q('details:has(#f-platform-height) > summary').last.click()
        point.fill('50')
        assert '₽' not in cost() and not q('a[href*="need="]').count(), cost()

    for mode, other in (('point', 'floor'), ('floor', 'point')):
        for short in (False, True):
            visit(HIGH)
            place.fill(PLACE)
            address.fill(PRIVATE)
            q('#f-phone').fill(PHONE)
            if short:
                hourly.check()
                q('#f-platform-duration').select_option(label='3 часа')
            else:
                shifts.fill('2')
            need = mode + '-50'
            q(f'[data-lift-need="{need}"]').click()
            assert address.input_value() == PRIVATE
            term = {'hours': ['3']} if short else {'shifts': ['2']}
            expected = dict(term, need=[need])
            follow('[data-platform-district]', REGION, dict(expected, place=[PLACE]), 'okruga')
            label = 'Точка работы на 50 м' if mode == 'point' else 'Пол люльки на 50 м'
            assert label in q('#mo-height').inner_text() and '₽' not in q('#mo-height').inner_text()
            assert not q('[data-mo-height][href*="need="],[data-mo-days][href*="need="],#mo-gate[href*="need="]').count()
            rows = district_links(page)
            assert len(rows) == len(CENTRES) and {code: town for code, town, _ in rows} == CENTRES
            for code, town, url in rows:
                check_url(url, HIGH, dict(expected, place=[town]), 'order')
            q('#mo-query').fill('Ликино Дулево')
            q('.mo-town__alias button').filter(has_text=TOWN).first.click()
            q('#mo-both').click()
            assert label in q('#mo-pair-text').input_value()
            expected['place'] = [TOWN]
            follow('#mo-lift', HIGH, expected, 'order')
            check_form(mode, short)
            for service in sorted(SERVICES):
                follow(f'a[href^="{service}"]', service, expected)
                check_form(mode, short)
                follow(f'a[href^="{HIGH}"]', HIGH, expected)
                check_form(mode, short)
            q(f'[data-lift-need="{other}-50"]').click()
            check_form(other, short)
            q('[data-floor-request]').click()
            assert not point.input_value() and not floor.input_value()
            assert not q('a[href*="need="]').count()
            q(f'[data-lift-need="{other}-50"]').click()
            field = point if other == 'point' else floor
            for value in ('50.5', '50', PRIVATE):
                field.fill(value)
                assert not q('a[href*="need="]').count()
                urls = q('a[href]').evaluate_all('links => links.map(a => a.href)')
                assert all(not any(x in unquote_plus(url) for x in (PRIVATE, PHONE, '50.5')) for url in urls)
            q(f'[data-lift-need="{need}"]').click()
            assert field.input_value() == PRIVATE
            cls.select_option(label='45 м')
            assert '₽' not in cost() and not q('a[href*="need="]').count(), cost()

    visit(REGION + '#okruga?need=floor-50&shifts=2')
    q('#mo-both').click()
    for height, path, amount in [('45', LOW, '74 840 ₽'), ('50', HIGH, 'по запросу')]:
        q('#mo-metres').select_option(height)
        check_url(q('#mo-lift').evaluate('a => a.href'), path, {'shifts': ['2']}, 'order')
        text = ' '.join(q('#mo-pair-text').input_value().split())
        assert amount in text and 'Пол люльки' not in text, text
        if height == '50':
            assert '74 840' not in text and '₽' not in q('#mo-height').inner_text(), text

    for query in ('need=point-50&height=45', 'need=floor-50&spec=exact-22',
                  'need=point-50&need=floor-50', 'need=point-50.5', 'need=floor-22'):
        visit(HIGH + '#order?' + query)
        assert cls.input_value() == '50 м' and not point.input_value() and not floor.input_value(), query
    assert not errors, errors
    page.close()
    print(width, len(CENTRES), 'districts, 2 presets x 2 terms x 3 services, prices, privacy and conflicts OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (360, 1366):
            run(chromium, size)
        chromium.close()
