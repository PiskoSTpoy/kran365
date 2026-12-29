"""Проверка ставок для всех индексов марок по прайсу, каталогу и содержимому заявки."""
import argparse
import csv
from pathlib import Path

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import check_catalog_order as cat
from model_plan import OFFROAD_25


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
    assert len(classes) >= 73
    seen = set()
    comparisons = set()
    offroad = set()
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
                elif 'galichanin' in path:
                    assert 'Пионер' in name and 'Комсомолец' in name and tonnes == '35' and not rate
                else:
                    assert 'liebherr' in path
                    assert ('1100' in name and tonnes == '100') or ('1150' in name and tonnes == '150')
                comparisons.add((path.split('/')[3], tonnes))
            else:
                assert classes[prefix + name] == tonnes, (path, name, tonnes)
                seen.add(prefix + name)
            if path.endswith('/kato/'):
                assert name.startswith('KATO ') and tonnes in ('25', '35') and rate == 0, (name, tonnes, rate)
            elif name in OFFROAD_25:
                assert tonnes == '25' and rate == 0, (name, tonnes, rate)
                offroad.add(name)
            else:
                assert rates.get(tonnes, 0) == rate, (name, tonnes, rate)
            values[name] = rate
        q('#f-phone').fill('70000000000')
        q('#f-order-address').fill('Москва, тестовый въезд')
        q('#f-consent').evaluate('el=>el.checked=true')
        assert 'Марка автокрана: ' + tile.strong.get_text(strip=True) in draft(), path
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
            if name in OFFROAD_25:
                assert not count and '6×6' in msg and '₽' not in label, (name, msg)
            if values[name]:
                assert 'от ' + amount(values[name] * n) in msg, (name, msg)
            else:
                assert '₽' not in msg and 'по запросу' in q('#model-total').inner_text()
                counts[1] += 1
        assert requested == set(values), path
        # Проверяем отдельно каждый индекс, в том числе сравнения без обычной ссылки в таблице.
        invalid = page.evaluate('''() => {
            const model = document.getElementById('f-crane-model');
            const mass = document.getElementById('f-lift-mass');
            const total = document.getElementById('model-total');
            const quote = document.getElementById('model-result');
            const failures = [];
            for (const opt of model.querySelectorAll('option[data-rate]')) {
                model.value = opt.value;
                model.dispatchEvent(new Event('change', {bubbles:true}));
                for (const [raw, conflict] of [[Number(opt.dataset.tonnes) + 0.1, true],
                        ['уточню', true], ['1,2 т', false], ['', false]]) {
                    mass.value = raw;
                    mass.dispatchEvent(new Event('input', {bubbles:true}));
                    const price = !conflict && Number(opt.dataset.rate) > 0;
                    if (total.textContent.includes('₽') !== price || quote.value.includes('₽') !== price ||
                            (conflict && !quote.value.includes('по запросу'))) failures.push([opt.value, raw]);
                }
            }
            return failures;
        }''')
        assert not invalid, invalid[:4]
        quote_only = path.endswith('/kato/')
        if quote_only:
            assert len(values) == 6 and not any(values.values())
            assert {'KATO SR-250R PREMIUM H-PJ', 'KATO SR-250R PREMIUM X-PJ'} <= set(values)
        name, limit, rate, _ = next(row for row in options if (row[2] or quote_only) and not row[3])
        q('#f-crane-model').select_option(value=name)
        q('#model-shifts').fill('2')
        mass = q('#f-lift-mass')
        def valid_quote():
            msg = draft()
            return ('₽' not in msg and 'по запросу' in msg and name in msg) if quote_only else amount(rate * 2) in msg
        assert valid_quote()
        for raw in ('0', '-1', '1e2', '8–10 т', '1200 кг', limit + ',01'):
            mass.fill(raw)
            assert not q('#order-copy-text').input_value()
            msg = draft()
            assert '₽' not in msg and 'по запросу' in msg and name in msg and raw in msg, (path, msg)
        for raw in (limit + ' т', '1,25 тонны', ''):
            mass.fill(raw)
            assert valid_quote(), (name, raw)
        for width in (320, 390, 700, 950, 1150, 1280):
            page.set_viewport_size({'width': width, 'height': 880})
            issues = page.evaluate("""()=>[document.documentElement,...document.querySelectorAll(
                '.model-cost, .model-cost a, .model-list, .model-list td, #model-plan'
            )].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>[e.className,e.clientWidth,e.scrollWidth])""")
            assert not issues, (path, width, issues[:3])
    assert offroad == OFFROAD_25 and len(offroad) == 7, offroad
    assert seen == set(classes) and comparisons == {
        ('liebherr','100'), ('liebherr','150'), ('grove','100'), ('galichanin','35')}
    page.goto(cat.HOST + '/avtokrany/marki/galichanin/')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('el=>el.checked=true')
    q('[data-request-model*="55713-1В"][data-model-shifts="2"]').first.click()
    assert '47 760 ₽' in draft()
    q('#galichanin-35-tonn ~ p [data-request-model*="Сравнить"]').click()
    msg = draft()
    assert 'Пионер' in msg and 'Комсомолец' in msg and '35 т' in msg and 'по запросу' in msg
    assert '₽' not in msg and '55713' not in msg and q('#model-limit').is_hidden()
    for slug, other in [('Пионер','Комсомолец'),('Комсомолец','Пионер')]:
        page.get_by_text(f'Запросить «{slug}»',exact=True).click()
        msg = draft()
        assert slug in msg and other not in msg and '35 т' in msg and '₽' not in msg
    page.goto(cat.HOST + '/avtokrany/marki/liebherr/')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('el=>el.checked=true')
    q('[data-request-model*="1050"][data-model-shifts="2"]').first.click()
    assert '103 900 ₽' in draft()
    page.get_by_text('расчёта аренды LTM 1160-5.2 в Москве и области',exact=True).click()
    msg = draft()
    assert 'LTM 1160-5.2' in msg and '180 т' in msg and '1050' not in msg and '₽' not in msg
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
