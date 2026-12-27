"""Сравнение двух стоянок и ставок в Жуковском, без внешних запросов и отправки заявки."""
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

    click('a[data-local-mode=crane][data-class=pair]')
    assert mode.input_value() == 'crane'
    assert q('#local-crane-class').input_value() == 'pair'
    q('#zh-dock').fill('Док 888')
    q('#zh-alt').fill('Проезд 77, справа 8 и 9 м')
    q('#f-lift-reach').evaluate('e=>e.closest("details").open=true')
    q('#f-lift-reach').fill('12')
    q('#local-pickup').fill('6')
    text = draft()
    assert all(v in text for v in ('Док 888','Проезд 77','23 880','27 870','Жуковский')), text
    assert '51 750' not in text
    assert '12' in text and '6' in text
    snapshot('#dve-stoyanki')
    click('a[data-local-mode=lift][data-class="21"]:has-text("к воротам")')
    text = draft()
    assert '19 900' in text and all(v not in text for v in ('Док 888','Проезд 77','23 880','27 870')), text
    click('a[data-local-mode=crane][data-class="25"]:has-text("только автокран")')
    text = draft()
    assert '23 880' in text and '27 870' not in text, text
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
            check(browser, 'zhukovskiy', width, args.screenshots)
        browser.close()
