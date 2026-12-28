"""Проверка переходов для автовышки 20 м. Chromium без сети и отправок."""
import argparse
from pathlib import Path
import sys
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

CATALOG = '/avtovyshki/'
TWENTY = CATALOG + '20-metrov/'
MX = CATALOG + '21-metrov/'
GATE = CATALOG + '22-metra/'
SIGN = '/uslugi/avtovyshka-dlya-montazha-vyvesok/'
LIGHT = '/uslugi/avtovyshka-dlya-zameny-svetilnikov/'
SNOW = '/uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/'
PRIVATE = 'ENTRY-TEST-78'


def check(browser, site, width):
    mobile = width < 700
    page = browser.new_page(viewport={'width': width, 'height': 844}, is_mobile=mobile,
                            has_touch=mobile, reduced_motion='reduce', service_workers='block')
    page.context.route('**/*', site.offline)
    page.set_default_timeout(8500)
    page.add_init_script("""
        addEventListener('pageshow', () => setTimeout(() => window.ready20 = true, 0));
        addEventListener('submit', e => {
            e.preventDefault();
            e.stopImmediatePropagation();
            throw Error('unexpected submit');
        }, true);
    """)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.context.on('request', lambda req: errors.append(req.url) if req.method != 'GET' or
                    any(x in unquote_plus(req.url) for x in (PRIVATE, '21,75')) else None)
    q = page.locator
    place, address, shifts = [q('#f-platform-' + name) for name in ['place', 'address', 'shifts']]
    cls, point, floor = [q('#f-platform-' + name) for name in ['class', 'height', 'floor']]
    hourly, duration = [q('#f-platform-' + name) for name in ['short', 'duration']]

    def ready():
        page.wait_for_function('window.ready20 === true')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
        assert not errors, errors

    def visit(path):
        page.goto('about:blank')
        page.goto(site.HOST + path)
        ready()

    def click(link):
        link.tap() if mobile else link.click()

    def choose(name):
        click(q(f'[data-lift-need="{name}"]:visible').first)

    def link_to(path, **expected):
        selector = f'a[href="{path}"]:visible, a[href^="{path}#"]:visible'
        links = q(selector).all()
        plain = [a for a in links if '?' not in a.get_attribute('href')]
        assert plain, (page.url, path)
        for a in plain:
            url = urlsplit(a.evaluate('a=>a.href'))
            assert not url.query and url.path == path
            assert parse_qs(url.fragment, keep_blank_values=True) == {k: [str(v)] for k, v in expected.items()}, url
        assert all(not any(key in unquote_plus(a) for key in (PRIVATE, '21,75'))
                   for a in q('a[href]').evaluate_all('links=>links.map(a=>a.href)'))
        return plain[0]

    def follow(path, **expected):
        link = link_to(path, **expected)
        url = link.evaluate('a=>a.href')
        click(link)
        page.wait_for_url(url)
        ready()
        assert place.input_value() == expected.get('place', '') and not address.input_value(), url
        assert hourly.is_checked() == ('hours' in expected)
        if 'hours' in expected:
            assert duration.evaluate('e=>e.selectedIndex') == expected['hours']
        elif 'shifts' in expected:
            assert shifts.input_value() == str(expected['shifts'])

    def unpriced():
        for selector in ('#platform-total', '#lift-fast-output'):
            if q(selector).count():
                assert '₽' not in q(selector).inner_text(), (page.url, q(selector).inner_text())
        assert not q('#f-platform-estimate').input_value(), page.url

    def preset(value):
        unpriced()
        if value.startswith(('exact', 'min')):
            selected = cls.locator('option:checked')
            assert selected.get_attribute('data-spec') == value.split('-')[0], page.url
            assert selected.get_attribute('data-metres') == '20'
        else:
            assert cls.evaluate('s=>s.selectedIndex') == 0, (page.url, cls.input_value())
        assert point.input_value() == ('20' if value == 'point-20' else ''), page.url
        assert floor.input_value() == ('20' if value == 'floor-20' else ''), page.url

    visit(TWENTY)
    preset('exact-20')
    place.fill('Раменское')
    click(q('[data-hour-plan="2 часа"]').first)
    assert hourly.is_checked() and duration.evaluate('e=>e.selectedIndex') == 2
    preset('exact-20')
    follow(MX, place='Раменское', hours=2)
    unpriced()
    choose('floor-20')
    follow(TWENTY, place='Раменское', hours=2, need='floor-20')
    preset('floor-20')
    follow(GATE, place='Раменское', hours=2)
    unpriced()
    for foreign in (MX, GATE):
        visit(foreign)
        shifts.fill('2')
        place.fill('Химки')
        follow(TWENTY, place='Химки', shifts=2)
        preset('exact-20')
    for value in ('exact-20', 'min-20', 'point-20', 'floor-20'):
        visit(CATALOG)
        place.fill('Истра')
        address.fill(PRIVATE)
        shifts.fill('2')
        choose(value)
        params = {'spec' if value.startswith(('exact', 'min')) else 'need': value}
        follow(TWENTY, place='Истра', shifts=2, **params)
        preset(value)
        address.fill(PRIVATE)
        place.fill('Раменское')
        assert not address.input_value()
        hourly.check()
        duration.select_option(index=3)
        address.fill(PRIVATE)
        for task in [SIGN, LIGHT, SNOW]:
            follow(task, place='Раменское', hours=3, **params)
            preset(value)
            if task != SIGN:
                follow(CATALOG, place='Раменское', hours=3, **params)
                preset(value)
            follow(TWENTY, place='Раменское', hours=3, **params)
            preset(value)
        hourly.uncheck()
        shifts.fill('4')
        follow(CATALOG, place='Раменское', shifts=4, **params)
        preset(value)
        print(width, value, 'city, terms, three services and catalog OK', flush=True)

    visit(TWENTY)
    shifts.fill('2')
    place.fill('Истра')
    for value in ('min-20', 'point-20', 'floor-20', 'exact-20', 'point-20'):
        choose(value)
        preset(value)
    point.fill('20')
    link_to(SIGN, place='Истра', shifts=2, review='height')
    point.fill('21,75')
    choose('min-20')
    assert point.input_value() == '21,75'
    link_to(SIGN, place='Истра', shifts=2, spec='min-20', review='height')
    choose('floor-20')
    assert point.input_value() == '21,75' and floor.input_value() == '20'
    link_to(GATE, place='Истра', shifts=2, review='height')
    link_to(MX, place='Истра', shifts=2, review='height')
    follow(SIGN, place='Истра', shifts=2, review='height')
    unpriced()
    follow(TWENTY, place='Истра', shifts=2, review='height')
    preset('exact-20')
    assert 'вручную' in q('#platform-check').inner_text()
    cls.select_option(label='21 м')
    unpriced()
    point.fill('18')
    assert '39 800 ₽' in ' '.join(q('#platform-total').inner_text().split())
    point.fill('')
    unpriced()
    choose('floor-20')
    preset('floor-20')
    follow(SIGN, place='Истра', shifts=2, need='floor-20')
    preset('floor-20')
    for bad in ('height=21', 'spec=min-22', 'need=floor-22', 'need=point-50',
                'need=point-20&height=21', 'need=floor-20&spec=min-20',
                'spec=min-20&spec=exact-20', 'need=floor-20&need=point-20'):
        visit(TWENTY + '#order?shifts=2&' + bad)
        preset('exact-20')
    visit(TWENTY + '#order?spec=min-20&compact=1&two=1&access=offroad&boom=1&shifts=2')
    preset('min-20')
    follow(SIGN, spec='min-20', compact=1, two=1, access='offroad', boom=1, shifts=2)
    preset('min-20')
    visit(TWENTY)
    preset('exact-20')
    q('[data-hour-plan="2 часа"]').click()
    assert hourly.is_checked() and duration.input_value() == '2 часа'
    unpriced()
    choose('floor-20')
    note = q('#lift-20-check')
    assert 'P 200' in note.inner_text() and 'MX 210' in note.inner_text()
    floor.fill('19')
    load = q('#f-platform-load')
    load.fill('215')
    assert 'высота пола до 18 м' in note.inner_text() and 'нагрузка до 200 кг' in note.inner_text()
    floor.fill('18')
    load.fill('200')
    assert 'не подходит' not in note.inner_text()
    load.fill('251')
    assert note.inner_text().count('не подходит') == 2
    load.fill('')
    floor.fill('18,1')
    assert 'P 200' in note.inner_text() and 'MX 210' not in note.inner_text()
    floor.fill('')
    assert note.is_hidden()
    assert not errors, errors
    page.close()
    print(width, 'manual fields, review, invalid links and special requirements OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_catalog_order as site
    site.ROOT = root
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        for size in (390, 1366):
            check(chromium, site, size)
        chromium.close()
