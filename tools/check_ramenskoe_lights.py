"""Раменское и три Вереи. Перенос условий в освещение без сети и отправок."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat

TOWNS = ('д. Верея, Раменский округ', 'г. Верея, Наро-Фоминский округ',
         'п. Верея, Орехово-Зуевский округ')
SERVICE = '/uslugi/avtovyshka-dlya-zameny-svetilnikov/'
FORM = '[data-ram-lights]'
ARTICLE = '#ram-light-link'
MARK = 'МЕТКА-27581'


def check(browser, width):
    mobile = width < 700
    page = browser.new_page(viewport={'width': width, 'height': 850},
                            has_touch=mobile, is_mobile=mobile,
                            reduced_motion='reduce', service_workers='block')
    page.context.route('**/*', cat.offline)
    page.set_default_timeout(7000)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.context.on('request', lambda r: errors.append(r.url) if r.method != 'GET' or
                    MARK in unquote_plus(r.url) else None)
    page.add_init_script("""addEventListener('submit', e => {
        e.preventDefault(); e.stopImmediatePropagation(); throw Error('unexpected submit');
    }, true);""")
    q = page.locator
    action = lambda el: el.tap() if mobile else el.click()

    def layout():
        assert not errors, errors
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url

    def start():
        page.goto(cat.HOST + '/geo/ramenskoe/')
        assert q('#ram-light-place').is_visible()
        assert set(q('#ram-light-place option').evaluate_all('a=>a.map(o=>o.value)')) == {'', *TOWNS}
        layout()

    def linked(selector, **expected):
        href = q(selector).get_attribute('href')
        target = urlsplit(href)
        assert target.path == SERVICE and MARK not in unquote_plus(href), href
        args = parse_qs(target.fragment.partition('?')[2])
        assert args == {k: [v] for k, v in expected.items()}, href

    def follow(selector, name):
        layout()
        url = q(selector).evaluate('a=>a.href')
        action(q(selector))
        page.wait_for_url(url)
        page.wait_for_load_state()
        assert q('#f-platform-place').input_value() == name, url
        layout()

    for name in TOWNS:
        start()
        q('#ram-light-place').select_option(name)
        assert name in q('#ram-light-status').inner_text()
        assert q('#f-order-area').input_value() == 'Раменское'
        linked(ARTICLE, place=name)
        follow(ARTICLE, name)

    start()
    action(q('[data-local-mode="both"]').first)
    q('#local-crane-shifts').select_option('4')
    q('#local-lift-class').select_option('28')
    q('#local-lift-shifts').select_option('2')
    q('#ram-light-place').select_option(TOWNS[2])
    linked(ARTICLE, place=TOWNS[2], shifts='2', height='28')
    linked(FORM, place='Раменское', shifts='2', height='28')
    action(q('.local-near summary'))
    action(q(f'[data-local-town="{TOWNS[0]}"]'))
    q('#f-order-address').fill(MARK)
    assert not q('#ram-light-place').input_value()
    for selector in (ARTICLE, FORM):
        linked(selector, place=TOWNS[0], shifts='2', height='28')
    follow(FORM, TOWNS[0])
    assert q('#f-platform-shifts').input_value() == '2'
    assert q('#f-platform-class').input_value() == '28 м'
    assert '42 600 ₽' in ' '.join(q('#f-platform-estimate').input_value().split())
    action(q('#light-add'))
    q('#light-rows [data-part=surface]').first.select_option('offroad')
    assert not q('#f-platform-estimate').input_value() and '₽' not in q('#platform-total').inner_text()

    start()
    action(q('#ram-short-28'))
    q('#f-order-area').fill('Верея')
    linked(FORM, hours='0', height='28')
    q('#f-order-area').fill(MARK)
    assert 'вне списка' in q('#ram-light-status').inner_text()
    linked(ARTICLE, hours='0', height='28')
    action(q('#local-lift details:has(#f-local-height) > summary'))
    q('#f-local-height').fill('29')
    linked(ARTICLE, hours='0')
    linked(FORM, hours='0')
    follow(ARTICLE, '')
    assert q('#f-platform-short').is_checked() and q('#f-platform-class').input_value() == 'Подобрать по задаче'
    assert not q('#f-platform-estimate').input_value()
    assert not errors, errors
    page.close()
    print(width, 'three Vereya localities, separate terms, access, short lift and private fields OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
