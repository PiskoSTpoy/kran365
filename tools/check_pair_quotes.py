"""Два предложения на одну машину, точное содержание сметы и сброс прежней цены."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def check(browser, width):
    p = browser.new_page(viewport={'width': width, 'height': 805}, reduced_motion='reduce', service_workers='block')
    p.route('**/*', cat.offline)
    p.set_default_timeout(4000)
    p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    errors = []
    p.on('pageerror', lambda exc: errors.append(str(exc)))
    q = p.locator

    def visit(path):
        source = (cat.ROOT / path / 'index.html').read_text('utf8')
        doc = BeautifulSoup(source, 'html.parser')
        schemas = [json.loads(t.string) for t in doc.select('script[type="application/ld+json"]')]
        items = next(item['mainEntity'] for item in schemas if item.get('@type') == 'FAQPage')
        for item in items:
            answer = BeautifulSoup(item['acceptedAnswer']['text'], 'html.parser').get_text(' ', strip=True)
            summary = next(t for t in doc.select('details summary') if t.get_text(strip=True) == item['name'])
            assert answer == summary.find_next_sibling('div').get_text(' ', strip=True), item['name']
        p.goto(cat.HOST + '/' + path + '/')
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('el=>el.checked=true')
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')

    def copy():
        text = p.evaluate("""()=>{window.draft=null;document.getElementById('orderForm').requestSubmit();return window.draft}""")
        return ' '.join(text.split()) if text else ''

    visit('avtokrany/marki/grove')
    assert q('.grove-sizes').evaluate('e=>e.scrollWidth<=e.parentElement.clientWidth+1')
    q('#model-shifts').fill('2')
    q('#model-repeat').select_option(index=2)
    q('#f-order-address').fill('Подольск, въезд 7')
    q('a[data-request-model^="Сравнить Grove"]').click()
    msg = copy()
    assert all(token in msg for token in ('GMK4100 и GMK4100L-1', 'Нужна одна машина', 'число рейсов',
                                          'Подольск, въезд 7', 'повторная подача', '266 720 ₽'))
    assert '533 440' not in msg and q('#model-limit').is_hidden()
    q('#f-crane-model').select_option(label='Grove GMK4080-3')
    assert not q('#order-copy-text').input_value()
    msg = copy()
    assert '₽' not in msg and 'GMK4100' not in msg
    for height in (45, 50):
        path = 'avtovyshki/' + str(height) + '-metrov'
        visit(path)
        q('#f-platform-place').fill('Химки')
        q('#f-platform-address').fill('Ворота 57')
        q('#f-platform-shifts').fill('2')
        first = copy()
        if height == 45:
            assert '74 840 ₽' in first
        else:
            assert '₽' not in first
            q('.page-hero [href="#dve-smety"]').click()
            assert q('#dve-smety').evaluate('el=>el.getBoundingClientRect().top<innerHeight')
        q('a[data-pair-request]').click()
        assert not q('#order-copy-text').input_value()
        msg = copy()
        assert all(s in msg for s in ('45 и 50 м', 'Нужна одна машина', 'Число смен: 2',
                                     'Химки', 'Ворота 57', 'НДС', 'подачу', 'минимальную оплату')), msg
        assert '₽' not in msg and '₽' not in q('#platform-total').inner_text()
        assert not q('#f-platform-estimate').input_value()
        q('#f-platform-short').check()
        q('#f-platform-duration').select_option(label='3 часа')
        msg = copy()
        assert '3 часа' in msg and '45 и 50 м' in msg and '₽' not in msg and 'Число смен' not in msg
        q('#f-platform-short').uncheck()
        q('#f-platform-class').select_option(label='45 м')
        msg = copy()
        assert '74 840 ₽' in msg and 'Нужна одна машина' not in msg
        if height == 50:
            q('[data-floor-request]').click()
            q('#f-platform-floor').fill('50')
            msg = copy()
            assert 'Высота пола люльки (м): 50' in msg and 'Подобрать по задаче' in msg
            assert '₽' not in msg and '45 и 50 м' not in msg
            assert not any('Ворота' in url or quote('Ворота') in url or '70000000000' in url
                           for url in q('a[href]').evaluate_all('a=>a.map(x=>x.href)'))
    assert not errors, errors
    print(width, 'Grove, 45/50 m, floor, hourly, FAQ OK')
    p.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(browser, size)
        browser.close()
