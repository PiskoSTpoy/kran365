"""Подъезд к группам уличных светильников. Chromium, без сети и отправок."""
import argparse
import csv
from pathlib import Path
import sys
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

PATH = '/uslugi/avtovyshka-dlya-zameny-svetilnikov/'
MARK = 'LIGHT-PRIVATE-79'


def check(browser, site, width, rate):
    touch = width < 700
    page = browser.new_page(viewport={'width': width, 'height': 844}, is_mobile=touch, has_touch=touch,
                            reduced_motion='reduce', service_workers='block')
    page.context.route('**/*', site.offline)
    page.set_default_timeout(9000)
    page.add_init_script("""
        addEventListener('pageshow', () => setTimeout(() => window.ready79 = true, 0));
        addEventListener('submit', e => {
            e.preventDefault();
            e.stopImmediatePropagation();
            throw Error('unexpected submit');
        }, true);
    """)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.context.on('request', lambda req: errors.append(req.url) if req.method != 'GET' or
                    MARK in unquote_plus(req.url) else None)
    q = page.locator
    zones = q('#light-rows fieldset')
    terrain = q('#f-platform-terrain')
    total = q('#platform-total')
    estimate = q('#f-platform-estimate')
    shifts = q('#f-platform-shifts')
    classes = q('#f-platform-class')
    rate_link = q('#light-rates a[href^="/avtovyshki/28-metrov/"]')

    def visit(suffix=''):
        page.goto('about:blank')
        page.goto(site.HOST + PATH + '#order?place=Солнечногорск&height=28&shifts=1' + suffix)
        page.wait_for_function('window.ready79 === true')
        assert q('#podezd-k-fonaryam').count()
        assert q('#f-platform-place').input_value() == 'Солнечногорск'

    def click(link):
        link.tap() if touch else link.click()

    def row(n, part):
        return zones.nth(n).locator('[data-part=' + part + ']')

    def add(area, count, offset):
        click(q('#light-add'))
        for k, v in [('area', area), ('count', count), ('height', '9'), ('offset', offset)]:
            row(-1, k).fill(v)

    def snapshot(mode, days=0):
        # app.js берёт эти поля в текст заявки. Форма остаётся открытой.
        draft = q('#orderForm [data-lift-detail]').evaluate_all(
            "fields => fields.map(f => f.value.trim()).filter(Boolean).join('\\n')").replace(chr(160), ' ')
        assert terrain.evaluate('e => e.selectedIndex') == mode, (mode, terrain.input_value(), draft)
        params = parse_qs(urlsplit(rate_link.get_attribute('href')).fragment)
        assert params.get('access') == [None, ['offroad'], ['compare']][mode], params
        assert all(MARK not in unquote_plus(href) for href in
                   q('a[href]').evaluate_all('links => links.map(a => a.href)'))
        for text in (total.inner_text(), estimate.input_value(), draft):
            if days:
                expected = f'{rate * days:,} ₽'.replace(',', ' ')
                assert expected in ' '.join(text.split()), (expected, text)
            else:
                assert '₽' not in text, text
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors, errors
        return draft

    visit()
    snapshot(0, 1)
    add('Ворота', '4', '4')
    row(0, 'surface').select_option('road')
    assert row(0, 'track').is_hidden() and row(0, 'track').is_disabled()
    add('Ограда ' + MARK, '2', '8')
    row(1, 'access').fill('Здесь нужен вездеход, 50 м по грунту')
    assert 'проверить условия подъезда' in snapshot(2)
    row(1, 'access').fill('До 11 утра')
    snapshot(0, 1)
    row(1, 'surface').select_option('offroad')
    row(1, 'track').fill('50')
    draft = snapshot(1)
    for item in ('светильников — 6', 'Ворота', 'твёрдое покрытие', 'Ограда ' + MARK,
                 'отступ — 8 м', 'путь по грунту — 50 м', 'грунт, нужен вездеход'):
        assert item in draft, (item, draft)
    assert q('#light-ground').is_visible() and q('#light-linked').is_visible()
    shifts.fill('2')
    row(1, 'surface').select_option('compare')
    assert 'число подач, время на переезды' in snapshot(2)
    row(1, 'surface').select_option('unknown')
    assert 'покрытие нужно уточнить' in snapshot(2)
    row(1, 'surface').select_option('road')
    assert 'путь по грунту' not in snapshot(0, 2)
    assert row(1, 'track').is_hidden() and row(1, 'track').is_disabled()
    row(1, 'surface').select_option('offroad')
    assert row(1, 'track').input_value() == '50'
    terrain.select_option(label='Без особых требований')
    snapshot(1)
    add('Фасад', '3', '4')
    row(2, 'surface').select_option('compare')
    snapshot(2)
    click(zones.last.locator('.light-remove'))
    snapshot(1)
    click(zones.last.locator('.light-remove'))
    draft = snapshot(0, 2)
    assert MARK not in draft and 'путь по грунту' not in draft and q('#light-ground').is_hidden()

    for action, mode in [('offroad', 1), ('access', 2)]:
        click(q(f'[data-lift-need="{action}"]'))
        snapshot(mode)
        add(MARK, '2', '6')
        row(-1, 'surface').select_option('offroad' if mode == 2 else 'compare')
        click(zones.last.locator('.light-remove'))
        assert MARK not in snapshot(mode)
        terrain.select_option(label='Без особых требований')
        snapshot(0, 2)
    q('#f-platform-short').check()
    q('#f-platform-duration').select_option(index=3)
    row(0, 'surface').select_option('compare')
    snapshot(2)
    click(zones.first.locator('.light-remove'))
    snapshot(0)
    q('#f-platform-short').uncheck()
    snapshot(0, 2)
    classes.select_option(label='50 м')
    add(MARK, '1', '2')
    row(0, 'surface').select_option('offroad')
    click(zones.first.locator('.light-remove'))
    snapshot(0)

    visit('&access=offroad')
    add(MARK, '2', '4')
    row(0, 'surface').select_option('compare')
    click(zones.first.locator('.light-remove'))
    snapshot(1)
    q('#orderForm').evaluate('f=>f.reset()')
    assert not zones.count()
    snapshot(0)
    visit()
    add(MARK, '2', '8')
    row(0, 'surface').select_option('offroad')
    snapshot(1)
    click(rate_link)
    page.wait_for_url('**/avtovyshki/28-metrov/**')
    page.wait_for_function('window.ready79 === true')
    assert terrain.evaluate('e=>e.selectedIndex') == 1 and not estimate.input_value()
    assert '₽' not in total.inner_text() and shifts.input_value() == '1'
    assert q('#f-platform-place').input_value() == 'Солнечногорск'
    assert MARK not in unquote_plus(page.url) and not errors, errors
    page.close()
    print(width, 'mixed access, distances, comparison, reset, price recovery and privacy OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    sys.path.insert(0, str(root / 'tools'))
    import check_catalog_order as site
    site.ROOT = root
    with (root / 'kran365-avtovyshki.csv').open(encoding='utf-8-sig') as f:
        rate = next(int(r[2]) for r in csv.reader(f, delimiter=';') if r[1] == 'Автовышка 28 м')
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1366):
            check(browser, site, size, rate)
        browser.close()
