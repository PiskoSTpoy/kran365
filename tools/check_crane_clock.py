"""Короткие выезды автокрана по времени доступа, без внешних запросов и отправки заявки."""
import argparse
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
import check_catalog_order as catalog
from crane_clock import NOTES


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

    click('a[data-local-mode=crane][data-term=short]')
    shifts = q('#local-crane-shifts')
    clock = q('#crane-clock')
    start, stop = q('#clock-from'), q('#clock-until')
    assert mode.input_value() == 'crane' and shifts.input_value() == 'short'
    assert clock.is_visible() and q('#local-crane-class').input_value() == '25'
    assert '₽' not in draft() and not q('#local-crane-card').is_visible()
    start.fill('09:17')
    assert 'Въезд с 09:17' in draft()
    stop.fill('10:43')
    text = draft()
    assert '1 ч 26 мин' in text and 'сравнить короткий выезд' in text and '₽' not in text, text
    snapshot('#crane-clock')
    start.fill('23:17')
    stop.fill('01:43')
    text = draft()
    assert 'следующего дня' in text and '2 ч 26 мин' in text, text
    stop.fill('23:17')
    assert 'Уточнить длительность' in draft()
    stop.fill('01:43')
    q('#local-crane-class').select_option('pair')
    text = draft()
    assert '25 и 32' in text and '2 ч 26 мин' in text and '₽' not in text, text
    mode.select_option('both')
    q('#local-lift-class').select_option('18')
    q('#local-lift-shifts').select_option('1')
    text = draft()
    assert '19 110' in text and '23:17' in text and '23 880' not in text, text
    mode.select_option('lift')
    assert not clock.is_visible() and '23:17' not in draft() and 'короткий выезд' not in draft()
    mode.select_option('crane')
    q('#local-crane-class').select_option('25')
    shifts.select_option('1')
    text = draft()
    assert not clock.is_visible() and '23:17' not in text and '23 880' in text, text
    assert not errors, errors
    urls = [unquote(u) for u in q('a[href]').evaluate_all('links=>links.map(a=>a.href)')]
    assert all(method=='GET' for method,url in requests)
    assert not any(value in url for url in urls + [u for m,u in requests] for value in ('Ворота 719','09:17','23:17','01:43'))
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
            for city in NOTES:
                check(browser, city, width, args.screenshots)
        browser.close()
