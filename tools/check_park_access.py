"""Проверка местных пунктов подачи, без внешних запросов и отправки заявки."""
import argparse
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
import check_catalog_order as catalog


def check(browser, city, width, directory):
    p = browser.new_page(viewport={'width':width,'height':840}, reduced_motion='reduce', service_workers='block')
    p.route('**/*', catalog.offline)
    p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>window.draft=text}})")
    p.set_default_timeout(4500)
    errors, requests = [], []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('request', lambda r: requests.append((r.method, unquote(r.url))))
    p.goto(catalog.HOST + '/geo/' + city + '/')
    q = p.locator
    area, mode = q('#f-order-area'), q('#local-mode')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    q('#f-order-address').fill('Ворота 719')

    def click(selector):
        q(selector).evaluate('e=>e.click()')

    def draft():
        p.evaluate('window.draft=null')
        click('#orderForm button[type=submit]')
        t = p.evaluate('window.draft')
        assert t and t == q('#order-copy-text').input_value(), (city,t)
        return t.replace('\xa0',' ')

    def snapshot(selector):
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if directory:
            q(selector).evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})")
            p.evaluate('window.scrollBy(0,-80)')
            p.screenshot(path=str(directory / f'{city}-{width}.png'))

    if city == 'solnechnogorsk':
        click('.local-start [data-local-mode="both"]')
        q('#local-lift-shifts').select_option('2')
        for machine, site in [('crane','1'),('lift','4')]:
            prefix = '#es-' + machine + '-'
            q(prefix+'park').select_option(site)
            q(prefix+'gate').fill('Проезд 77'+site)
            q(prefix+'point').fill('Метка 55'+site)
            q(prefix+'time').fill('Утро 11'+site)
        snapshot('#esipovo')
        click('#es-apply')
        assert mode.input_value() == 'both'
        text = draft()
        for word in ['Есипово 1','Есипово 4','Проезд 771','Метка 554','Утро 114','70 470']:
            assert word in text,(word,text)
        q('#es-crane-park').select_option('4')
        assert not q('#es-crane-gate').input_value() and q('#es-lift-gate').input_value()
        assert 'Проезд 771' not in draft()
        click('#es-apply')
        area.fill('Клин')
        assert not q('#es-detail').input_value() and q('#es-apply').is_disabled()
        area.fill('Солнечногорск')
        click('[data-allwheel="lift"]')
        text = draft()
        assert 'полный привод' in text.lower() and '₽' not in text, text
    elif city == 'stupino':
        q('#f-order-address').fill('Индустриальная, вл. 4')
        assert q('#st-check').is_visible()
        q('#st-park').select_option('village')
        snapshot('#industrialnaya')
        click('[data-st-machine="both"]')
        assert area.input_value() == 'Шматово' and mode.input_value() == 'both'
        q('#f-order-address').fill('Проезд 774')
        assert 'Ступино Квадрат' in draft()
        q('#st-park').select_option('city')
        click('[data-st-machine="lift"]')
        assert mode.input_value() == 'lift' and area.input_value() == 'Ступино'
        text = draft()
        assert 'Ступино-1' in text and 'Шматово' not in text and 'Проезд 774' not in text
        area.fill('Клин')
        assert not q('#st-detail').input_value()
    else:
        snapshot('#sklad')
        click('[data-order-area="Новосёлки, Чехов"]')
        assert area.input_value() == 'Новосёлки, Чехов'
        for key,value in [('arrival','08:00'),('ready','Док 888'),('wait','Проезд 774')]:
            q('#ch-'+key).fill(value)
        q('#f-order-address').fill('Ворота 719')
        text = draft()
        assert all(x in text for x in ('08:00','Док 888','Проезд 774','23 880')), text
        click('[data-order-area="Сергеево, Чехов"]')
        assert not q('#ch-ready').input_value() and not q('#f-order-address').input_value()
        q('#f-order-address').fill('Склад 61')
        text = draft()
        assert 'Сергеево' in text and 'Док 888' not in text and 'Проезд 774' not in text
        click('a[data-term="short"]')
        assert q('#local-lift-shifts').input_value() == 'short' and mode.input_value() == 'lift'
        assert '₽' not in draft()
    assert not errors, errors
    urls = [unquote(u) for u in q('a[href]').evaluate_all('links=>links.map(a=>a.href)')]
    assert all(method=='GET' for method,url in requests)
    assert not any(value in url for url in urls + [u for m,u in requests] for value in ('Ворота 719','Проезд 77','Метка 55','Док 888','Утро 11'))
    p.close()
    print(city, width, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    catalog.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320,390,1280):
            for city in ('solnechnogorsk','chekhov','stupino'):
                check(browser, city, width, args.screenshots)
        browser.close()
