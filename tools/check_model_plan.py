"""Проверка ставок для всех индексов марок по прайсу, каталогу и содержимому заявки."""
import argparse
import csv
from pathlib import Path

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def verify(root, page):
    cat.ROOT = root
    page.set_default_timeout(3500)
    page.route("**/*", cat.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    with (root / 'kran365-avtokrany.csv').open(encoding='utf-8-sig') as fp:
        table = csv.reader(fp, delimiter=';')
        next(table)
        rates = {r[1].split()[1]: int(r[2] or 0) for r in table}
    catalog = BeautifulSoup((root / 'avtokrany/index.html').read_text('utf8'), 'html.parser')
    classes = {a['data-order-crane']: a['data-class'] for a in catalog.select('[data-order-crane][data-class]')}
    assert len(classes) >= 71
    seen = set()
    comparisons = set()
    q = page.locator

    def draft():
        text = page.evaluate("""() => {
          window.draft=null;
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""")
        return ' '.join((text or '').split())

    def amount(n):
        return f"{n:,}".replace(",", " ") + " ₽"

    counts = [0, 0]
    tiles = catalog.select('.brand-tile')
    assert len(tiles) == 10
    for tile in tiles:
        path = tile.a['href']
        page.goto(cat.HOST + path)
        assert page.evaluate("document.getElementById(document.querySelector('.model-list').getAttribute('aria-labelledby')) !== null"), path
        prefix = {'galichanin': 'Галичанин ', 'klincy': 'Клинцы '}.get(path.split('/')[3], '')
        options = q('#f-crane-model option[data-rate]').evaluate_all("""opts=>opts.map(o=>
           [o.value, o.dataset.tonnes, Number(o.dataset.rate),o.hasAttribute('data-multi')])""")
        values = {}
        for name, tonnes, rate, multi in options:
            if multi:
                if 'grove' in path:
                    assert 'GMK4100 и GMK4100L-1' in name and tonnes == '100'
                else:
                    assert 'liebherr' in path
                    assert ('1100' in name and tonnes == '100') or ('1150' in name and tonnes == '150')
                comparisons.add((path.split('/')[3], tonnes))
            else:
                assert classes[prefix + name] == tonnes, (path, name, tonnes)
                seen.add(prefix + name)
            assert rates.get(tonnes, 0) == rate, (name, tonnes, rate)
            values[name] = rate
        q('#f-phone').fill('70000000000')
        q('#f-order-address').fill('Москва, тестовый въезд')
        q('#f-consent').evaluate('el=>el.checked=true')
        q('#model-shifts').fill('3')
        q('#model-itemize').evaluate('el=>el.click()')
        requested = set()
        for a in q('a[data-request-model]').all():
            name, count, label = a.evaluate("a=>[a.dataset.requestModel,a.dataset.modelShifts,a.innerText]")
            requested.add(name)
            a.evaluate("a=>a.click()")
            assert q('#f-crane-model').input_value() == name
            n = int(q('#model-shifts').input_value())
            if count:
                counts[0] += 1
                assert n == int(count)
                if a.evaluate("a=>!!a.closest('.model-cost')"):
                    assert amount(values[name] * n) in ' '.join(label.split()), label
            msg = draft()
            assert name in msg and 'Москва, тестовый въезд' in msg and 'НДС' in msg, name
            assert f'Число смен: {n}' in msg
            if values[name]:
                assert 'от ' + amount(values[name] * n) in msg, (name, msg)
            else:
                assert '₽' not in msg and 'по запросу' in q('#model-total').inner_text()
                counts[1] += 1
        assert requested == set(values), path
        for width in (320, 390, 700, 950, 1150, 1280):
            page.set_viewport_size({'width': width, 'height': 880})
            issues = page.evaluate("""()=>[document.documentElement,...document.querySelectorAll(
                '.model-cost, .model-cost a, .model-list, .model-list td, #model-plan'
            )].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>[e.className,e.clientWidth,e.scrollWidth])""")
            assert not issues, (path, width, issues[:3])
    assert seen == set(classes) and comparisons == {('liebherr','100'), ('liebherr','150'), ('grove','100')}
    page.goto(cat.HOST + '/avtokrany/marki/liebherr/')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('el=>el.checked=true')
    q('#ltm-1060-3-1 ~ span [data-model-shifts="2"]').first.click()
    assert '135 740 ₽' in draft()
    q('#model-replace').select_option(index=1)
    q('#model-repeat').select_option(index=2)
    assert not q('#order-copy-text').input_value()
    assert 'Только указанная модель' in draft() and 'повторная подача' in draft()
    q('#f-crane-model').select_option(label='Сравнить две LTM 1150')
    msg = draft()
    assert '346 720 ₽' in msg and 'Только указанная модель' not in msg and '135 740' not in msg
    q('#model-shifts').fill('1')
    assert 'повторная подача' not in draft()
    for bad in ('0', '-1', '1.5', '1e3'):
        q('#model-shifts').fill(bad)
        assert not draft() and q('#model-error').is_visible() and '₽' not in q('#model-total').inner_text()
    q('#model-shifts').fill('3')
    assert '520 080 ₽' in draft()
    q('#f-crane-model').select_option('')
    assert '₽' not in draft() and 'LTM 1150' not in draft()
    assert not errors, errors
    print(len(seen), 'indices,', len(comparisons), 'comparisons,', counts, 'shift links / on request, 6 widths OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        verify(parser.parse_args().root.resolve(), browser.new_page(reduced_motion='reduce', service_workers='block'))
        browser.close()
