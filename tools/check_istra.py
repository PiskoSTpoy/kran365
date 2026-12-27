"""Проверка местных условий, расчётов и переключения техники в Истре. Сеть отключена."""
import argparse
from pathlib import Path
from urllib.parse import unquote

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
    url = cat.HOST + '/geo/istra/'
    for src, dest in [('avtokrany', ''), ('avtovyshki', '#vodostok-22'),
                      ('geo/krasnogorsk', '#podacha-tehniki-v-istre'),
                      ('geo/moskovskaya-oblast', '#strela-31-dedovsk')]:
        page.goto(cat.HOST + '/' + src + '/')
        q('a[href="/geo/istra/' + dest + '"]').first.click()
        page.wait_for_url(url + dest)
        q('#istra-crane').wait_for(state='attached')
        if dest:
            assert q(dest).is_visible()

    def shot(name, anchor):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if shots:
            q(anchor).first.evaluate("el=>window.scrollBy(0, el.getBoundingClientRect().top - 88)")
            page.screenshot(path=str(shots / f'{name}50-{width}.png'))

    def draft():
        return page.evaluate("""() => {
          window.draft='';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""").replace(chr(160),' ')

    shot('top', '.page-hero')
    shot('intro', '#strela-31-dedovsk')
    q('#f-phone').fill('70000000000')
    q('#f-order-address').fill('КППТест550')
    q('#f-consent').evaluate('e=>e.checked=true')
    assert 'КППТест550' in draft()
    q('.local-start [data-local-mode="both"]').click()
    assert '45 180 ₽' in draft()
    q('[data-istra-need="crane"]').click()
    assert not q('#order-copy-text').input_value()
    first = draft()
    assert 'КППТест550' not in first and 'Дедовск' in first and 'Автовышка' not in first, first
    assert '25 и 32 т' in first and 'от 31 м' in first and '₽' not in first, first
    shot('crane', '#local-crane')
    q('#istra-crane').select_option(index=2)
    msg = draft()
    assert 'короткий выезд' in msg and 'минимальную оплату' in msg
    assert '31 м' not in msg and '₽' not in msg
    q('#local-crane-class').select_option('32')
    q('#local-crane-shifts').select_option('2')
    assert '55 740 ₽' in draft() and 'короткий выезд' not in draft()
    q('[data-istra-need="crane"]').click()
    q('[data-local-plan="25,1,28,2"]').click()
    msg = draft()
    assert '66 480 ₽' in msg and '31 м' not in msg, msg
    q('[data-istra-need="lift"]').click()
    msg = draft()
    assert 'Высота рабочей точки (м): 22' in msg and '₽' not in msg and '25 т' not in msg, msg
    assert 'Дедовск' in msg and 'Автовышка, нужен подбор' in msg
    assert not q('#f-local-distance').input_value()
    shot('lift', '#local-lift')
    q('#f-local-height').fill('24')
    q('[data-istra-need="lift"]').click()
    assert 'Высота рабочей точки (м): 24' in draft()
    q('.local-near summary').click()
    q('[data-local-town="Истра"]').click()
    assert 'КППТест550' in draft()
    hrefs = q('a[href]').evaluate_all('links=>links.map(link=>link.href)')
    assert all(method == 'GET' for method, _ in calls)
    texts = [url for method, url in calls] + hrefs + [page.url, page.evaluate('JSON.stringify(events)')]
    assert not any('КППТест550' in unquote(s) or '70000000000' in s for s in texts)
    assert not errors, errors
    page.close()
    print('Istra', width, 'OK')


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
