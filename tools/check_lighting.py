"""Проверка готовой страницы освещения. Только локальные файлы, буфер обмена подменён."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote, unquote

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
import lighting


URL = catalog.HOST + '/' + lighting.FILE.removesuffix('index.html')


def markup(html):
    soup = BeautifulSoup(html, 'html.parser')
    assert soup.select_one('link[rel=canonical]')['href'] == URL
    assert soup.select_one('link[type="application/atom+xml"]')
    assert soup.select_one('h1').get_text(strip=True) == lighting.H1
    assert soup.select_one('#orderForm #light-list[data-lift-detail]')
    ids = [node['id'] for node in soup.select('[id]')]
    assert len(ids) == len(set(ids))
    schema = [json.loads(node.string) for node in soup.select('script[type="application/ld+json"]')]
    assert any('FAQPage' in str(item) for item in schema)
    assert any('Service' in str(item) for item in schema)
    rates = {el.get_text(strip=True): int(el['data-rate'] or 0)
             for el in soup.select('#f-platform-class option[data-rate]')}
    assert rates['50 м'] == 0
    assert rates['28 м'] == 21300
    visible = ' '.join(soup.main.get_text(' ', strip=True).split())
    assert '8 часов' in visible and 'от 21 300 ₽' not in visible and 'от 42 600 ₽' not in visible
    assert 'на 8 часов с оператором и топливом стоит 21 300 ₽' in visible
    rows = soup.select('#light-rates tbody tr')
    assert len(rows) == len(rates)
    for row in rows:
        rate = rates[row.th.get_text(strip=True)]
        values = [' '.join(el.get_text().split()) for el in row.select('td')]
        if row.th.get_text(strip=True) == '28 м':
            expected = ['21 300 ₽', '42 600 ₽']
        else:
            expected = ['от ' + lighting.money(rate * count) for count in (1, 2)] if rate else ['По запросу']
        assert values == expected, (values, expected)
    return rates


def check(browser, width, rates, render=None):
    page = browser.new_page(viewport={'width': width, 'height': 860}, service_workers='block')
    page.set_default_timeout(4000)
    errors = []
    requests = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda req: requests.append((req.method, unquote(req.url))))
    page.route('**/*', catalog.offline)
    if render:
        page.route(URL, lambda route: route.fulfill(body=render, content_type='text/html; charset=utf-8'))
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async s => window.draft=s}});
    """)
    page.goto(catalog.HOST + '/avtovyshki/#order?place=' + quote('Химки'))
    link = page.locator('a[href*="avtovyshka-dlya-zameny-svetilnikov/"]').first
    assert unquote(link.get_attribute('href')).endswith('#place=Химки')
    target = link.evaluate('a => a.href')
    link.click()
    page.wait_for_url(target)
    page.wait_for_load_state()
    field = page.locator

    def copy():
        page.evaluate('window.draft = null')
        field('#orderForm button[type=submit]').evaluate('el=>el.click()')
        draft = page.evaluate('window.draft')
        if draft:
            assert draft == field('#order-copy-text').input_value()
        return draft

    assert field('#f-platform-place').input_value() == 'Химки'
    field('#f-phone').fill('70000000000')
    field('#f-platform-address').fill('Первый фасад 111')
    field('#f-platform-time').fill('9 января 07–09')
    field('#f-platform-class').select_option(label='28 м')
    field('#f-platform-shifts').fill('2')
    assert copy() is None
    field('#f-consent').evaluate('el=>el.checked=true')
    assert 'Наружное освещение' not in copy()
    add = field('#light-add')
    rows = field('#light-rows fieldset')
    for name, count in [('Док 123', '6'), ('Ворота 456', '4'), ('Блок 789', '')]:
        add.click()
        for part, value in [('area', name), ('count', count), ('height', '9,5'), ('offset', '6'), ('access', 'До 11')]:
            rows.last.locator(f'[data-part={part}]').fill(value)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    draft = copy().replace('\xa0', ' ')
    for token in ('Док 123', 'Ворота 456', 'Блок 789', 'светильников — 10', 'Уточнить количество',
                  URL, lighting.money(rates['28 м'] * 2)):
        assert draft.count(token) == 1, (token, draft)
    assert draft.count('9,5') == draft.count('До 11') == 3
    rows.first.locator('button').click()
    assert not field('#order-copy-text').input_value()
    field('#f-platform-short').check()
    short = copy()
    assert all(s in short for s in ('Зона 2', 'Ворота 456', 'Несколько часов'))
    assert all(s not in short for s in ('Зона 3', 'Док 123', '₽', 'Число смен'))
    field('#f-platform-short').uncheck()
    field('#f-platform-class').select_option(label='50 м')
    rows.last.locator('[data-part=count]').fill('2')
    draft = copy()
    assert '₽' not in draft and 'уточним' in draft and 'Ворота 456' in draft
    assert 'Указано светильников — 6' in draft and 'Уточнить количество' not in draft
    urls = [unquote(url) for url in field('a[href]').evaluate_all('links=>links.map(a=>a.href)')]
    assert all(method == 'GET' for method, _ in requests)
    assert not any(private in url for url in urls + [req[1] for req in requests] + [unquote(page.url)]
                   for private in ('Док 123', 'Ворота 456', 'Первый фасад 111', 'Блок 789'))
    for _ in range(2):
        rows.first.locator('button').click()
    assert 'Наружное освещение' not in copy()
    assert not errors, errors
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default=catalog.ROOT, type=Path)
    catalog.ROOT = parser.parse_args().root.resolve()
    current_rates = markup((catalog.ROOT / lighting.FILE).read_text('utf8'))
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(chromium, size, current_rates)
        chromium.close()
