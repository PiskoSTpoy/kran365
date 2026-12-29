"""Проверка готовой страницы зимней аренды вышек. Только локальные файлы, буфер обмена подменён."""
import argparse
import csv
import json
from pathlib import Path
from urllib.parse import quote, unquote

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
import winter_platform


URL = catalog.HOST + '/' + winter_platform.FILE.removesuffix('index.html')


def markup(html):
    soup = BeautifulSoup(html, 'html.parser')
    assert soup.select_one('link[rel=canonical]')['href'] == URL
    assert soup.select_one('link[type="application/atom+xml"]')
    assert soup.select_one('h1').get_text(strip=True) == winter_platform.H1
    assert soup.select_one('#orderForm #winter-list[data-lift-detail]')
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
    assert '28 м стоит 21 300 ₽ за 8 часов' in visible
    with (catalog.ROOT / "kran365-avtovyshki.csv").open(encoding="utf-8-sig") as fp:
        table = csv.reader(fp, delimiter=";")
        next(table)
        assert rates == {r[1].removeprefix("Автовышка "): int(r[2] or 0) for r in table}
    rows = soup.select('.winter-prices tbody tr')
    assert len(rows) == len(rates)
    for row in rows:
        rate = rates[row.th.get_text(strip=True)]
        values = [' '.join(el.get_text().split()) for el in row.select('td')]
        if row.th.get_text(strip=True) == '28 м':
            expected = ['21 300 ₽', '42 600 ₽']
            labels = [a['aria-label'] for a in row.select('td a')]
            assert labels == ['Автовышка 28 м, одна смена на 8 часов, 21 300 ₽',
                              'Автовышка 28 м, две смены по 8 часов, 42 600 ₽']
        else:
            expected = ['от ' + winter_platform.money(rate * count) for count in (1, 2)] if rate else ['По запросу'] * 2
        assert values == expected, (values, expected)
    return rates


def check(browser, width, rates):
    page = browser.new_page(viewport={'width': width, 'height': 860}, service_workers='block')
    page.set_default_timeout(4000)
    errors = []
    requests = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda req: requests.append((req.method, unquote(req.url))))
    page.route('**/*', catalog.offline)
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async s => window.draft=s}});
    """)
    page.goto(catalog.HOST + '/avtovyshki/28-metrov/#order?place=' + quote('Химки') + '&shifts=2')
    field = page.locator
    field('[data-winter-link]').click()
    assert field('#f-platform-place').input_value() == 'Химки'
    assert field('#f-platform-class').input_value() == '28 м'
    assert field('#f-platform-shifts').input_value() == '2'

    def copy():
        page.evaluate('window.draft = null')
        field('#orderForm button[type=submit]').evaluate('el=>el.click()')
        draft = page.evaluate('window.draft')
        if draft:
            assert draft == field('#order-copy-text').input_value()
            return draft.replace('\xa0', ' ')

    field('#f-phone').fill('70000000000')
    field('#f-platform-address').fill('Первый фасад 111')
    field('#f-platform-time').fill('9 января 07–09')
    field('#winter-side').fill('Водосток с улицы')
    assert copy() is None
    field('#f-consent').evaluate('el=>el.checked=true')
    assert 'Другие дома' not in copy()
    for height, rate in rates.items():
        for n in (1, 2):
            field(f'[data-winter-height="{height.split()[0]}"][data-shifts="{n}"]').evaluate('el=>el.click()')
            assert field('#f-platform-class').input_value() == height
            assert field('#f-platform-shifts').input_value() == str(n)
            draft = copy()
            if rate:
                assert winter_platform.money(rate*n) in draft, draft
            else:
                assert 'уточним' in draft and '₽' not in draft
    rows = field('#winter-stops fieldset')
    for addr in ('Москва Ворота 456', 'Королёв Улица 789'):
        field('#winter-add').click()
        for part, value in [('адрес', addr), ('график', 'До 11'), ('высота, м', '9,5'),
                            ('отступ, м', '6'), ('участок', 'Угол дома')]:
            rows.last.locator(f'[data-part="{part}"]').fill(value)
    field('#winter-plan select').select_option(index=3)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    field('[data-hour-plan="3 часа"]').first.click()
    draft = copy()
    for token in ('Водосток с улицы', 'Ворота 456', 'Улица 789', 'Дом 3', '3 часа',
                  'Сравнить один маршрут', URL):
        assert draft.count(token) == 1, (token, draft)
    assert draft.count('9,5') == draft.count('До 11') == 2
    assert '₽' not in draft and 'Число смен' not in draft
    rows.first.locator('button').click()
    assert not field('#order-copy-text').input_value()
    field('[data-winter-height="28"][data-shifts="1"]').click()
    draft = copy()
    assert all(s in draft for s in ('Дом 2', 'Улица 789', winter_platform.money(rates['28 м'])))
    assert all(s not in draft for s in ('Дом 3', 'Ворота 456', '3 часа'))
    field('#f-platform-place').fill('Москва')
    assert not field('#f-platform-address').input_value()
    assert 'Улица 789' in copy()
    urls = [unquote(url) for url in field('a[href]').evaluate_all('links=>links.map(a=>a.href)')]
    assert all(method == 'GET' for method, _ in requests)
    assert not any(private in url for url in urls + [req[1] for req in requests] + [unquote(page.url)]
                   for private in ('Ворота 456', 'Первый фасад 111', 'Улица 789', '70000000000'))
    rows.first.locator('button').click()
    draft = copy()
    assert all(s not in draft for s in ('Улица 789', 'Другие дома', 'Сравнить один маршрут'))
    assert not errors, errors
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default=catalog.ROOT, type=Path)
    catalog.ROOT = parser.parse_args().root.resolve()
    current_rates = markup((catalog.ROOT / winter_platform.FILE).read_text('utf8'))
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(chromium, size, current_rates)
        chromium.close()
