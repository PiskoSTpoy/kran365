"""Проверки двух маршрутов на локальной сборке. Буфер обмена и сеть отключены."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from bs4 import BeautifulSoup
from playwright.sync_api import expect, sync_playwright

import check_catalog_order as catalog
import mo_schedule_links


ADDRESS = 'Ворота 91847'
COMMENT = 'Пропуск 62891'
PHONE = '70000000000'


def clean(text):
    return ' '.join(text.split())


def static_routes(root):
    destinations = {
        f'/geo/{town}/': BeautifulSoup((root / 'geo' / town / 'index.html').read_text('utf8'), 'html.parser')
        for town in ('taldom', 'bronnitsy')
    }
    checked = set()
    for path, (section, snippet) in mo_schedule_links.ROUTES.items():
        source = BeautifulSoup((root / path).read_text('utf8'), 'html.parser')
        heading = source.find('h2', id=section)
        assert heading, (path, section)
        paragraph = heading.find_next_sibling()
        for a in BeautifulSoup(snippet, 'html.parser').select('a[href]'):
            href = a['href']
            dest = urlsplit(href)
            assert dest.path in destinations and dest.fragment, href
            assert paragraph and paragraph.find('a', href=href), (path, href)
            assert len(source.find_all('a', href=href)) == 1, (path, href)
            assert len(destinations[dest.path].find_all(id=dest.fragment)) == 1, href
            checked.add((path, href))
    assert len(checked) == 6, checked
    print('Проверены переходы из пяти разделов к обеим страницам:', len(checked), flush=True)


def region_to_taldom(page, verify):
    q = page.locator
    page.goto(catalog.HOST + '/geo/moskovskaya-oblast/')
    q('#mo-query').fill('Запрудня')
    row = q('#mo-46778000')
    row.get_by_role('button', name='Запрудня', exact=True).click()
    q('#mo-both').click()
    q('#mo-metres').select_option('28')
    q('#mo-period').fill('2')
    expect(q('#mo-taldom-row')).to_be_visible()
    link = q('#mo-taldom')
    url = link.evaluate('a => a.href')
    assert row.locator('a[href^="/geo/taldom/"]').evaluate('a => a.href') == url
    target = urlsplit(url)
    assert target.path == '/geo/taldom/' and target.fragment.startswith('order?'), url
    params = parse_qs(target.fragment.partition('?')[2])
    assert params == {'place': ['Запрудня'], 'height': ['28'], 'shifts': ['2']}, params
    verify()
    link.click()
    page.wait_for_url(url)
    for reload in (False, True):
        if reload:
            page.reload()
        expect(q('#td-first')).to_have_value('Запрудня')
        expect(q('#f-platform-place')).to_have_value('Запрудня')
        expect(q('#f-platform-class')).to_have_value('28 м')
        expect(q('#f-platform-shifts')).to_have_value('2')
        assert '42 600 ₽' in clean(q('#platform-total').inner_text())
        verify()


def check(browser, width, city, scenario):
    ctx = browser.new_context(
        viewport={'width': width, 'height': 850}, is_mobile=width < 700,
        has_touch=width < 700, reduced_motion='reduce', service_workers='block', offline=True,
    )
    ctx.route('**/*', catalog.offline)
    ctx.add_init_script("""Object.defineProperty(navigator, 'clipboard',
        {value: {writeText: async text => {window.savedDraft = text;}}})""")
    page = ctx.new_page()
    page.set_default_timeout(5000)
    errors, requests = [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    ctx.on('request', lambda req: requests.append((req.method, req.url)))
    q = page.locator

    def verify():
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (city, width)
        assert all(method == 'GET' for method, _ in requests), requests
        urls = [url for _, url in requests] + [page.url]
        urls.extend(q('a[href]').evaluate_all('links => links.map(link => link.href)'))
        for url in urls:
            decoded = unquote_plus(url)
            assert not any(t in decoded for t in ('91847', '62891', '45793', PHONE, '000) 000-00-00')), decoded

    def draft():
        q('#orderForm').evaluate('form => {window.savedDraft = null; form.requestSubmit()}')
        message = page.evaluate('window.savedDraft')
        assert message and message == q('#order-copy-text').input_value(), message
        assert ADDRESS in message and COMMENT in message, message
        verify()
        return message

    try:
        url = catalog.HOST + '/geo/' + city + '/'
        page.goto(url)
        expect(q('link[rel="canonical"]')).to_have_attribute('href', url)
        verify()
        q('#f-phone').fill(PHONE)
        q('#f-consent').check()
        scenario(q, draft, verify)
        verify()
        if city == 'taldom':
            region_to_taldom(page, verify)
        print(width, city, 'OK — вход, сумма, изменение, копирование и сброс', flush=True)
    finally:
        ctx.close()


def taldom(q, draft, verify):
    first, second = q('#td-first'), q('#td-second')
    place, duration = q('#f-platform-place'), q('#f-platform-shifts')
    result, apply = q('#td-result'), q('#td-apply')
    saved = q('#f-taldom-route')
    expect(first).to_have_value('Талдом')
    expect(second).to_have_value('Вербилки')
    expect(place).to_have_value('Талдом')
    assert saved.evaluate('el => el.readOnly')
    q('#f-platform-address').fill(ADDRESS)
    q('#f-comment').fill(COMMENT)
    q('#td-address').fill('КПП 45793')
    q('#f-platform-class').select_option('28 м')
    duration.fill('2')

    def transfer(route):
        apply.click()
        expect(duration).to_have_value('2')
        expect(place).to_have_value(first.input_value())
        value = saved.input_value()
        assert route in value and '₽' not in value, value
        text = draft()
        assert text.count(value) == 1 and 'Маршрут вышки:' in text, text
        assert '42 600 ₽' in clean(text), text
        return text

    def cleared():
        expect(saved).to_have_value('')
        expect(q('#order-copy-text')).to_have_value('')
        assert 'Маршрут вышки:' not in draft()

    minutes = {'work-a':'180', 'work-b':'150', 'travel':'60', 'setup':'45'}
    for key, value in minutes.items():
        q('#td-' + key).fill(value)
    for key, value in minutes.items():
        field = q('#td-' + key)
        for bad in ('', '-1', '1.5'):
            field.fill(bad)
            expect(apply).to_be_disabled()
        field.fill('0')
        assert apply.is_enabled() == (key in ('travel', 'setup')), key
        field.fill(value)
    summary = clean(result.inner_text())
    for part in ('На работу остаётся 375 мин', 'Запас 45 мин', '21 300 ₽', '42 600 ₽'):
        assert part in summary, summary
    assert '45793' in transfer('Талдом → Вербилки')
    q('#td-remove').click()
    cleared()
    transfer('Талдом → Вербилки')
    q('#td-work-b').fill('210')
    cleared()
    expect(result).to_contain_text('Не хватает 15 мин')
    transfer('Талдом → Вербилки')
    second.select_option('Запрудня')
    cleared()
    expect(q('#td-address')).to_have_value('')
    assert '45793' not in transfer('Талдом → Запрудня')
    q('#td-work-b').evaluate("field => field.value = '195'")
    assert 'Маршрут вышки:' not in draft()
    expect(saved).to_have_value('')
    expect(result).to_contain_text('Запаса времени нет')
    transfer('Талдом → Запрудня')
    q('#td-clear').click()
    cleared()
    expect(apply).to_be_disabled()
    first.select_option('Темпы')
    expect(place).to_have_value('Темпы')
    expect(q('#f-platform-address')).to_have_value('')
    place.fill('Вербилки')
    place.press('Tab')
    expect(first).to_have_value('Вербилки')
    verify()


def bronnitsy(q, draft, verify):
    expect(q('#f-order-area')).to_have_value('Бронницы')
    expect(q('#adres a[href="/geo/ramenskoe/"]').first).to_be_attached()
    prices = q('#ceny + .ptable-wrap tbody tr')
    for i, amount in enumerate(('23 880 ₽', '21 300 ₽', '45 180 ₽')):
        assert amount in clean(prices.nth(i).inner_text()), prices.nth(i).inner_text()
    kind, saved = q('#f-br-kind'), q('#f-br-plan')
    expect(kind).to_have_value('')
    assert saved.evaluate('el => el.readOnly')
    q('#f-order-address').fill(ADDRESS)
    q('#f-comment').fill(COMMENT)
    result, apply = q('#br-result'), q('#br-apply')

    def transfer(*parts):
        for part in parts:
            expect(result).to_contain_text(part)
        apply.click()
        expect(kind).to_have_value('Обе машины')
        expect(saved).to_be_visible()
        plan = saved.input_value()
        assert plan and all(part in plan for part in parts), plan
        text = draft()
        assert text.count(plan) == 1 and 'Техника: Обе машины' in text and 'Бронницы' in text, text
        assert '₽' not in text, text

    def cleared():
        expect(saved).to_have_value('')
        expect(q('#order-copy-text')).to_have_value('')
        expect(q('#br-applied')).to_be_hidden()
        assert 'График въезда:' not in draft()

    fields = {'start':'09:00', 'end':'17:00', 'crane':'150', 'gap':'30', 'lift':'270'}
    for key, value in fields.items():
        q('#br-' + key).fill(value)
    for key, value in fields.items():
        field = q('#br-' + key)
        field.fill('')
        expect(apply).to_be_disabled()
        if key in ('crane', 'gap', 'lift'):
            for bad in ('-1', '1.5', '1441'):
                field.fill(bad)
                expect(apply).to_be_disabled()
            field.fill('0')
            assert apply.is_enabled() == (key == 'gap'), key
        field.fill(value)
    transfer('09:00', '11:30', '12:00', '16:30', '450 мин', 'запас 30 мин')
    q('#br-lift').fill('330')
    cleared()
    expect(result).to_contain_text('не хватает 30 мин')
    q('#br-end').fill('09:00')
    expect(apply).to_be_disabled()
    q('#br-start').fill('23:30')
    q('#br-end').fill('08:00')
    transfer('23:30', '02:30 следующего дня', '08:00 следующего дня', 'без запаса')
    q('#br-gap').evaluate("field => field.value = '0'")
    assert 'График въезда:' not in draft()
    expect(saved).to_have_value('')
    transfer('23:30', '02:00', 'запас 30 мин')
    kind.select_option('Автокран')
    cleared()
    expect(kind).to_have_value('Автокран')
    transfer('23:30', '02:00')
    q('#br-remove').click()
    cleared()
    town = q('#br-place')
    station = 'посёлок станции Бронницы, Раменский муниципальный округ'

    def cards(location):
        for path in ('/avtokrany/25-tonn/', '/avtovyshki/28-metrov/'):
            href = q(f'a[data-br-card][href^="{path}"]').get_attribute('href')
            params = parse_qs(urlsplit(href).fragment.split('?')[-1])
            assert params.get('shifts') == ['1'] and params.get('place') == location, href

    cards(['Бронницы'])
    town.select_option('station')
    expect(q('#f-order-area')).to_have_value(station)
    assert station in draft()
    cards(None)
    town.select_option('city')
    expect(q('#f-order-area')).to_have_value('Бронницы')
    assert station not in draft()
    cards(['Бронницы'])
    verify()


def run(root):
    catalog.ROOT = root.resolve()
    static_routes(catalog.ROOT)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width, 'taldom', taldom)
            check(browser, width, 'bronnitsy', bronnitsy)
        browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    run(parser.parse_args().root)
