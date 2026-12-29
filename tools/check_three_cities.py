"""Офлайн-проверка расчётов в Красногорске, Люберцах и Раменском."""
import argparse
import csv
from pathlib import Path
from urllib.parse import unquote_plus

from playwright.sync_api import sync_playwright
import check_catalog_order as catalog


TOWNS = {'krasnogorsk': 'Красногорск', 'lyubercy': 'Люберцы', 'ramenskoe': 'Раменское'}
CRANE_FIELDS = {
    'arrival-point': 'Проезд 763',
    'arrival-time': 'Встреча 17:38',
    'local-pickup': '6,31',
    'f-lift-reach': '9,47',
    'f-crane-access': 'Арка 857',
}
ADDRESS = 'Корпус 719'


def check(page, slug, width, rates):
    page.set_default_timeout(4500)
    page.route('**/*', catalog.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    errors, requests = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: requests.append((r.method, r.url)))
    page.goto(catalog.HOST + '/geo/' + slug + '/')
    q = page.locator
    mode = q('#local-mode')
    model = q('#local-crane-class')
    shifts = q('#local-crane-shifts')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    q('#f-order-address').fill(ADDRESS)

    def draft():
        page.evaluate("window.draft=null; document.getElementById('orderForm').requestSubmit()")
        text = page.evaluate('window.draft')
        assert text and text == q('#order-copy-text').input_value(), (slug, text)
        assert TOWNS[slug] in text and ADDRESS in text, (slug, text)
        active = mode.input_value() in ('crane', 'both')
        for token in CRANE_FIELDS.values():
            assert text.count(token) == int(active), (slug, mode.input_value(), token, text)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (slug, width)
        urls = q('a[href]').evaluate_all('links=>links.map(a=>a.href)')
        for url in [page.url, *urls, *(u for _, u in requests)]:
            decoded = unquote_plus(url)
            assert not any(v in decoded for v in (*CRANE_FIELDS.values(), ADDRESS, '70000000000')), (slug, url)
        return text

    pair = q('a[data-local-mode="crane"][data-class="courtyard"]')
    if slug == 'krasnogorsk':
        pair.first.click()
        assert mode.input_value() == 'crane' and model.input_value() == 'courtyard'
        assert shifts.input_value() == '1'
    else:
        assert not pair.count() and not q('#local-crane-class option[value="courtyard"]').count()
        mode.select_option('crane')
        model.select_option('25')
        shifts.select_option('1')

    for key, value in CRANE_FIELDS.items():
        field = q('#local-crane #' + key)
        field.evaluate("e=>{const d=e.closest('details'); if(d) d.open=true}")
        field.fill(value)

    if slug == 'krasnogorsk':
        for days in (1, 2):
            shifts.select_option(str(days))
            a, b = rates[25] * days, rates[40] * days
            for raw in (q('#local-total').inner_text(), draft()):
                value = ''.join(raw.split())
                period = "за8часов" if days == 1 else f"за{days}×8часов"
                assert '25и40т' in value and f'25т{period}—{a}₽' in value and f'40т—от{b}₽' in value, raw
                assert f'{b-a}₽' in value and f'{a+b}₽' not in value, raw
            assert '₽' not in q('#local-subtotal').inner_text()
            assert not q('#local-crane-card').is_visible()
        mass = q('#f-lift-mass')
        mass.fill('25,1')
        for raw in (q('#local-total').inner_text(), draft()):
            assert '₽' not in raw and 'подбор' in raw.lower(), raw
        mass.fill('4,2')
        assert f'{rates[25]*2}₽' in ''.join(draft().split())
    else:
        assert f'{rates[25]}₽' in ''.join(draft().split())

    mode.select_option('both')
    q('#local-lift-class').select_option('18')
    q('#local-lift-shifts').select_option('1')
    assert 'Автовышка 18 м' in draft()
    mode.select_option('lift')
    assert not q('#local-crane').is_visible()
    text = draft()
    assert 'Автовышка 18 м' in text and '25 и 40 т' not in text and 'Автокран 25 т' not in text, text
    assert all(method == 'GET' for method, _ in requests), requests
    assert not errors, errors
    print(width, slug, 'rates, form, mode switching and privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with (catalog.ROOT / 'kran365-avtokrany.csv').open(encoding='utf-8-sig') as source:
        rows = csv.reader(source, delimiter=';')
        next(rows)
        prices = {int(r[1].split()[1]): int(r[2]) for r in rows if r[1].split()[1] in ('25', '40')}
    assert 0 < prices[25] < prices[40]
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            for city in TOWNS:
                p = browser.new_page(viewport={'width': size, 'height': 840},
                                     reduced_motion='reduce', service_workers='block')
                try:
                    check(p, city, size, prices)
                finally:
                    p.close()
        browser.close()
