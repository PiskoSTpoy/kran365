"""Локальная проверка заявки на кровлю, без записи в буфер обмена и без отправки."""
import argparse
from pathlib import Path
from urllib.parse import unquote

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
import roof_access


URL = catalog.HOST + '/' + roof_access.FILE.removesuffix('index.html')


def check(browser, width, html):
    page = browser.new_page(viewport={'width': width, 'height': 850}, service_workers='block')
    page.set_default_timeout(4500)
    errors, requests = [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda req: requests.append((req.method, unquote(req.url))))
    page.route('**/*', catalog.offline)
    page.route(URL, lambda route: route.fulfill(body=html, content_type='text/html; charset=utf-8'))
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value:{writeText: async text => window.draft=text}});
    """)
    page.goto(URL)
    field = page.locator

    def copy():
        page.evaluate('window.draft = null')
        field('#orderForm button[type=submit]').evaluate('el=>el.click()')
        draft = page.evaluate('window.draft')
        if draft:
            assert draft == field('#order-copy-text').input_value()
            draft = draft.replace('\xa0', ' ')
        return draft

    field('#f-phone').fill('70000000000')
    field('#f-comment').fill('Установка на раму 307')
    assert copy() is None
    field('#f-consent').evaluate('el=>el.checked=true')
    short = copy()
    assert 'Установка на раму 307' in short and 'Доступ на кровлю:' not in short
    assert '₽' not in short and 'Ведомость подъёмов' not in short

    field('#f-roof-operation').select_option(label='Замена за одну смену')
    field('#orderForm details:has(#f-roof-access) summary').click()
    values = {
        'f-order-area': 'Люберцы',
        'f-order-address': 'КПП 341',
        'f-order-window': '18 мая к 7 утра',
        'f-roof-arrival': '18 мая с 8 до 9',
        'f-roof-access': '18 мая с 10 до 14',
        'f-roof-removal': '19 мая к 16 часам',
        'f-lift-window': 'Уточнить перерыв',
    }
    for key, text in values.items():
        field('#' + key).fill(text)
    field('#steel-list [data-rows] input').first.fill('Установка 779')
    field('#steel-list [data-add]').click()
    field('#steel-list [data-rows] fieldset').nth(1).locator('input').first.fill('Блок 332')
    stages = field('#steel-budget [data-stage]')
    for i in range(2):
        stages.nth(i).locator('select').select_option(label='50 т')
        stages.nth(i).locator('input').fill('1')
    rate = int(stages.first.locator('select').input_value())
    amount = f'{rate * 2:,} ₽'.replace(',', ' ')
    full = copy()
    assert amount in full and 'Общая смена' not in full
    joint = field('[data-joint-shift]')
    joint.check()
    combined = copy()
    assert 'Общая смена' in combined and amount not in combined
    joint.uncheck()
    assert copy() == full
    for message in (full, combined):
        for token in (*values.values(), 'Установка 779', 'Блок 332', 'Ведомость подъёмов',
                      'Замена. Проверить спуск и подъём за одну смену', URL):
            assert message.count(token) == 1, (width, token)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    field('#f-roof-removal').fill('')
    assert not field('#order-copy-text').input_value()
    field('#f-roof-operation').select_option(label='Спуск оборудования')
    final = copy()
    assert 'Спуск оборудования' in final and values['f-roof-removal'] not in final
    assert 'Замена. Проверить' not in final
    urls = [unquote(url) for url in field('a[href]').evaluate_all('links=>links.map(a=>a.href)')]
    urls += [url for _, url in requests] + [unquote(page.url)]
    assert all(method == 'GET' for method, _ in requests)
    assert not any(value in url for value in (*values.values(), 'Установка 779', 'Блок 332') for url in urls)
    assert not errors, errors
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    parser.add_argument('--preview', action='store_true', help='Применить модуль к исходному HTML в памяти')
    args = parser.parse_args()
    catalog.ROOT = args.root.resolve()
    html = (catalog.ROOT / roof_access.FILE).read_text('utf8')
    if args.preview:
        html = roof_access.enhance(html)
    soup = BeautifulSoup(html, 'html.parser')
    assert soup.select_one('link[rel=canonical]')['href'] == URL
    assert soup.select_one('#grafik-zameny-na-krovle')
    ids = [node['id'] for node in soup.select('[id]')]
    assert len(ids) == len(set(ids))
    assert len(soup.select('#roof-towns option')) >= 223
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(chromium, width, html)
        chromium.close()
