"""Проверка переходов между справочником МО и карточками техники без сети."""
import argparse
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


CRANES = (16, 25, 32, 40, 50, 60, 70, 90, 100, 150, 200, 250)
LIFTS = (18, 21, 28, 32, 40, 45, 50)
REGION = '/geo/moskovskaya-oblast/'
TOWN = 'Истра'
ENTRANCE = 'Въезд 917'
FLAT = '39817'
PHONE = '70000000000'


def no_private_data(value):
    compact = ''.join(unquote(value).split())
    for item in ('917', FLAT, PHONE):
        assert item not in compact, (item, value)


def visit(page, link, path):
    assert link.is_visible(), (page.url, path)
    no_private_data(link.get_attribute('href'))
    link.click()
    page.wait_for_url(catalog.HOST + path + '*')
    assert urlsplit(page.url).path == path, page.url
    no_private_data(page.url)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url


def select_town(page):
    page.locator('#mo-query').fill(TOWN)
    page.locator(f'[data-town="{TOWN}"] [data-mo-pick]').click()
    assert TOWN in page.locator('#mo-selected').inner_text()


def check_crane(page, tonnes):
    q = page.locator
    card = f'/avtokrany/{tonnes}-tonn/'
    page.goto(catalog.HOST + REGION)
    select_town(page)
    q('#mo-crane').click()
    q('#kk-type').select_option(card)
    q('#kk-shifts').fill('3')
    q('#kk-overnight').select_option('return')
    parking = q('#kk-overnight option:checked').text_content().strip()
    q('#f-order-address').fill(ENTRANCE)
    assert q('#f-order-area').input_value() == TOWN
    if q('#kk-type option:checked').get_attribute('data-rate'):
        q('#kk-mode').select_option('flat')
        q('#kk-flat').fill(FLAT)
        assert FLAT in ''.join(q('#f-delivery').input_value().split()), card
    estimate = q('#kk-price').inner_text()

    def check_fields():
        assert q('#kk-type').input_value() == card, page.url
        assert q('#f-order-area').input_value() == TOWN, page.url
        assert q('#kk-shifts').input_value() == '3', page.url
        assert q('#kk-overnight').input_value() == 'return', page.url
        assert q('#kk-price').inner_text() == estimate, page.url
        for selector in ('#f-order-address', '#kk-mode', '#kk-flat', '#f-delivery'):
            if q(selector).count():
                assert not q(selector).input_value(), (page.url, selector)

    visit(page, q('#kk-details'), card)
    check_fields()
    q('#kk-request').evaluate('el=>el.click()')
    q('#f-phone').fill(PHONE)
    q('#f-consent').evaluate('el=>el.checked=true')
    q('#orderForm button[type=submit]').evaluate('el=>el.click()')
    draft = page.evaluate('window.draft')
    assert draft and draft == q('#order-copy-text').input_value()
    for token in (TOWN, f'Автокран {tonnes} т', 'смен: 3', parking):
        assert token in draft, (card, token, draft)
    assert ENTRANCE not in draft and FLAT not in ''.join(draft.split()), draft
    q('#f-order-address').fill(ENTRANCE)
    visit(page, q(f'a[href^="{REGION}#mo-{tonnes}t"]').first, REGION)
    check_fields()


def check_lift(page, height):
    q = page.locator
    card = f'/avtovyshki/{height}-metrov/'
    page.goto(catalog.HOST + card)
    q('#f-platform-address').fill(ENTRANCE)
    if height == 50:
        q('#f-platform-short').check()
        q('#f-platform-duration').select_option(label='3 часа')
    else:
        q('#f-platform-shifts').fill('2')
    visit(page, q(f'a[href^="{REGION}#mo-{height}m"]').first, REGION)
    select_town(page)
    visit(page, q('#mo-lift'), card)
    assert q('#f-platform-place').input_value() == TOWN, page.url
    assert q('#f-platform-class').input_value() == f'{height} м', page.url
    assert not q('#f-platform-address').input_value(), page.url
    if height == 50:
        assert q('#f-platform-short').is_checked()
        assert q('#f-platform-duration').input_value() == '3 часа'
        assert not q('#f-platform-estimate').input_value()
    else:
        assert q('#f-platform-shifts').input_value() == '2'


def check_undecided_lift(page):
    q = page.locator
    page.goto(catalog.HOST + '/avtovyshki/')
    q('#f-platform-place').fill(TOWN)
    q('#f-platform-address').fill(ENTRANCE)
    q('#f-platform-shifts').fill('3')
    visit(page, q('[data-platform-district]'), REGION)
    assert TOWN in q('#mo-selected').inner_text()
    visit(page, q('[data-mo-height="32"]'), '/avtovyshki/32-metrov/')
    assert q('#f-platform-place').input_value() == TOWN
    assert q('#f-platform-shifts').input_value() == '3'
    assert not q('#f-platform-address').input_value()


def run(browser, width, cranes, lifts):
    page = browser.new_page(viewport={'width': width, 'height': 860},
                            service_workers='block', reduced_motion='reduce')
    page.set_default_timeout(5000)
    errors, requests = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda request: requests.append((request.method, request.url)))
    page.route('**/*', catalog.offline)
    page.add_init_script("""
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>window.draft=text}});
    """)
    check_undecided_lift(page)
    for t in cranes:
        check_crane(page, t)
    for h in lifts:
        check_lift(page, h)
    assert not errors, errors
    for method, url in requests:
        assert method == 'GET', (method, url)
        no_private_data(url)
    page.close()
    print(width, 'OK', len(cranes), 'cranes', len(lifts), 'lifts')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        run(chromium, 390, (50, 200), (40, 50))
        run(chromium, 1280, CRANES, LIFTS)
        chromium.close()
