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

    operation = field('#f-roof-operation')
    field('#f-receive').fill('Верхний пост 344')
    field('#f-install').fill('Рама 803')
    field('a[data-roof-task="Спуск оборудования"]').click()
    assert operation.input_value() == 'Спуск оборудования' and field('#roof-work').input_value() == operation.input_value()
    assert field('#roof-down').is_visible() and field('#f-receive').is_hidden() and field('#f-install').is_hidden()
    route = {'f-down-from': 'Ось 741', 'f-down-to': 'Кузов 842', 'f-down-ready': 'Бригада 943', 'f-down-extra': 'Такелаж 444'}
    for key, text in route.items():
        field('#' + key).fill(text)
    down = copy()
    assert all(down.count(t)==1 for t in route.values()) and 'Верхний пост 344' not in down and 'Рама 803' not in down
    field('#roof-work').select_option(label='Подъём оборудования')
    assert field('#roof-down').is_hidden() and not field('#order-copy-text').input_value()
    up = copy()
    assert 'Верхний пост 344' in up and 'Рама 803' in up and all(t not in up for t in route.values())
    field('a[data-roof-task="Замена оборудования"]').click()
    swap = copy()
    assert all(swap.count(t)==1 for t in (*route.values(), 'Верхний пост 344', 'Рама 803'))
    assert 'Замена оборудования' in swap and field('#roof-down').is_visible()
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
                      'Задача на кровле: Замена оборудования', URL):
            assert message.count(token) == 1, (width, token)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    field('#f-roof-removal').fill('')
    assert not field('#order-copy-text').input_value()
    field('#f-roof-operation').select_option(label='Спуск оборудования')
    final = copy()
    assert 'Спуск оборудования' in final and values['f-roof-removal'] not in final
    assert 'Замена оборудования' not in final and '₽' not in final
    assert field('#roof-work').input_value() == 'Спуск оборудования'
    for i in range(2):
        stages.nth(i).locator('select').select_option(label='50 т')
        stages.nth(i).locator('input').fill('1')
    for single in (False, True):
        joint.set_checked(single)
        msg = copy()
        assert 'Спуск с кровли' in msg and 'Погрузка на машину' in msg
        assert 'Разгрузка на объекте' not in msg and 'Подъём на кровлю' not in msg
        assert (amount in msg) == (not single)
    field('#roof-work').select_option(label='Замена оборудования')
    assert not field('#order-copy-text').input_value()
    assert 'Спуск старого блока' in copy() and 'Подъём нового блока' in copy()
    assert not joint.is_checked() and amount in copy()
    joint.check()
    lift = field('#roof-lift')
    length = field('#roof-lift-shifts')
    lift.select_option(label='28 м')
    assert '₽' not in copy()
    length.select_option(label='2')
    point = field('#roof-lift-point')
    point.fill('Фасад 549')
    field('#roof-lift-height').fill('12,7')
    field('#roof-lift-load').fill('220')
    field('#roof-lift-distance').fill('8')
    field('#roof-lift-other').fill('6,5')
    msg = copy()
    assert '94 550 ₽' in msg and 'Фасад 549' in msg and '42 600 ₽' in msg, msg
    for line in ('Высота рабочей точки на фасаде, м — 12,7', 'Нагрузка в люльке, кг — 220',
                 'От первой стоянки, м — 8', 'От второй стоянки, м — 6,5', 'Сравнить две стоянки'):
        assert msg.count(line) == 1, msg
    assert '104 000' not in msg and 'Общая смена' in msg
    for value in ('match', '50'):
        lift.select_option(value)
        msg = copy()
        assert '₽' not in msg and 'Автовышка' in msg
    lift.select_option('28')
    length.select_option('hours')
    assert 'несколько часов' in copy() and '₽' not in copy()
    lift.select_option('')
    msg = copy()
    assert 'Автовышка' not in msg and 'Фасад 549' not in msg and '51 950 ₽' in msg
    assert 'люльке' not in msg and 'Сравнить две стоянки' not in msg
    field('#roof-work').select_option(label='Подъём оборудования')
    assert '₽' not in copy()
    field('#f-roof-operation').select_option(label='Спуск оборудования')
    assert 'Общая смена' in copy() and 'Спуск с кровли' in copy()
    field('[data-reset-budget]').click()
    assert '₽' not in copy() and 'КПП 341' in copy() and 'Блок 332' in copy()
    field('#f-roof-operation').select_option(label='Замена оборудования')
    assert '₽' not in copy() and not point.input_value()
    assert field('[data-lift-spec]').evaluate_all("fields => fields.length === 4 && fields.every(f=>!f.value)")
    lift.select_option('28')
    length.select_option('1')
    assert 'Только вышка — 21 300 ₽' in copy(), copy()
    field('[data-reset-budget]').click()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    urls = [unquote(url) for url in field('a[href]').evaluate_all('links=>links.map(a=>a.href)')]
    urls += [url for _, url in requests] + [unquote(page.url)]
    assert all(method == 'GET' for method, _ in requests)
    assert not any(value in url for value in (*values.values(), *route.values(), 'Рама 803', 'Установка 779', 'Блок 332', 'Фасад 549') for url in urls)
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
        import build_pages
        html = roof_access.enhance(html, dict(build_pages.VYSHKI))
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
