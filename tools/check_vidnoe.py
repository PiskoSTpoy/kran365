"""Проверка местных условий, расчётов и переключения техники в Видном. Сеть отключена."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def check(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 850}, reduced_motion='reduce')
    page.set_default_timeout(4800)
    page.route('**/*', cat.offline)
    errors, calls = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: calls.append((r.method, r.url)))
    page.add_init_script("""
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async msg=>window.draft=msg}});
        window.events=[];
        window.ym=(...args)=>window.events.push(args);
    """)
    q = page.locator
    url = cat.HOST + '/geo/vidnoe/'
    for src, dest in [('avtokrany', '#konteyner-40'), ('avtovyshki', '#lyulka-26'),
                      ('geo/domodedovo', '#konteyner-40'),
                      ('geo/moskovskaya-oblast', '#lyulka-26')]:
        page.goto(cat.HOST + '/' + src + '/')
        q('a[href="/geo/vidnoe/' + dest + '"]').first.click()
        page.wait_for_url(url + dest)
        q('#f-container').wait_for(state='attached')
        if dest:
            assert q(dest).is_visible()

    def shot(name, anchor):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if shots:
            q(anchor).first.evaluate("el=>window.scrollBy(0, el.getBoundingClientRect().top - 88)")
            page.screenshot(path=str(shots / f'{name}55-{width}.png'))

    def draft():
        return page.evaluate("""() => {
          window.draft='';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""").replace(chr(160),' ')
    shot('top', '.page-hero')
    shot('container', '#konteyner-40')
    shot('basket', '#lyulka-26')
    q('#f-phone').fill('70000000000')
    q('#f-order-address').fill('Ворота ТЕСТ004')
    q('#f-consent').evaluate('e=>e.checked=true')
    q('[data-class="container"]').click()
    assert q('#local-crane-card').is_hidden()
    q('#f-container').select_option(index=1)
    q('#f-gross').fill('26')
    q('#local-crane details summary').click()
    q('#local-pickup').fill('7,6')
    q('#f-lift-reach').fill('13,4')
    assert not q('#f-lift-mass').input_value()
    shot('crane', '#local-crane')
    first = draft()
    for item in ['Видное', 'ТЕСТ004', '40 футов с грузом','26','7,6','13,4','45 180','51 950','6 770']:
        assert item in first, first
    q('#local-crane-shifts').select_option('2')
    assert '13 540' in draft()
    for field, bad in [('gross','41'), ('gross','26т?'), ('lift-mass','25'), ('lift-mass','41')]:
        q('#f-'+field).fill(bad)
        assert '₽' not in q('#local-total').inner_text()
        assert '₽' not in draft()
        q('#f-'+field).fill('26' if field=='gross' else '')
    q('#f-lift-mass').fill('27')
    assert '90 360' in draft()
    q('[data-folding]').click()
    assert q('#local-lift-card').is_hidden() and not q('#order-copy-text').input_value()
    assert not q('#f-local-height').input_value()
    q('#f-basket-width').fill('2,38')
    shot('lift', '#local-lift')
    msg = draft()
    assert all(t in msg for t in ['Раскладная','2,38','Автовышка 26 м','Цена по запросу']), msg
    assert all(t not in msg for t in ['₽','40 футов','13,4','Масса брутто','Автокран']),msg
    assert all('/26-metrov/' not in a and 'height=26' not in a for a in q('a[href]').evaluate_all("a=>a.map(t=>t.href)"))
    q('#local-mode').select_option('both')
    assert '90 360' in draft() and 'Раскладная' in draft()
    q('#f-container').select_option(index=0)
    q('#f-gross').fill('')
    q('#f-lift-mass').fill('')
    q('#f-basket').select_option(index=0)
    q('#f-basket-width').fill('')
    q('[data-class="25,45"][data-order-area]').click()
    msg = draft()
    assert '61 300' in msg and 'ТЕСТ004' not in msg and 'Молоково' in msg, msg
    q('[data-local-plan="25,1,45,2"]').click()
    q('#local-crane-when').fill('10 января к 8')
    q('#local-lift-when').fill('10 и 11 января')
    msg = draft()
    assert all(v in msg for v in ['98 720','10 января к 8','10 и 11 января']),msg
    assert 'ТЕСТ004' not in page.url and 'ТЕСТ004' not in page.evaluate('JSON.stringify(events)')
    assert not errors and {m for m,url in calls} == {'GET'},errors
    print(width, '40/50, 26 m, 25 + 45, 4 incoming links OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width, args.shots)
        browser.close()
