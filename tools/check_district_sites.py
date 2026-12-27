"""Районные примеры заказа. Проверки работают с локальными HTML, CSV и сценариями без сети."""
import argparse
import csv
from pathlib import Path
from urllib.parse import unquote_plus

from playwright.sync_api import sync_playwright
import check_catalog_order as catalog


# Город, техника с полями площадки и ожидаемые переходы из примеров.
# У ссылки без явного места подачи сохраняется выбранный населённый пункт.
CASES = {
    'pavlovskiy-posad': ('Павловский Посад', 'crane', [
        ('crane', 'pair', '1', ''), ('crane', '25', '1', ''), ('lift', '18', 'short', '')]),
    'elektrostal': ('Электросталь', 'lift', [
        ('lift', '21', '2', ''), ('lift', '28', '2', ''), ('lift', '21', 'short', '')]),
    'mozhaysk': ('Можайск', 'crane', [
        ('both', '25,21', '1', ''), ('crane', '25', '1', 'Уваровка'), ('lift', '21', '1', '')]),
    'volokolamsk': ('Волоколамск', 'lift', [
        ('lift', '18', '1', 'Чисмена'), ('lift', '18', 'short', 'Чисмена'),
        ('lift', '18', 'short', 'Волоколамск')]),
    'serpuhov': ('Серпухов', 'lift', [
        ('lift', '18', 'short', ''), ('lift', '18', '1', ''), ('lift', '18', '1', 'Пущино')]),
    'kashira': ('Кашира', 'crane', [
        ('crane', '25', '1', ''), ('crane', '25', '2', ''), ('lift', '21', '1', 'Ожерелье')]),
}
DETAILS = ('Метка 671', 'Бригада 872')
ADDRESS = 'Ворота 719'


def prices(filename):
    with (catalog.ROOT / filename).open(encoding='utf-8-sig') as source:
        rows = csv.reader(source, delimiter=';')
        next(rows)
        return {r[1].split()[1]: int(r[2] or 0) for r in rows}


def check(browser, slug, width, rates):
    town, owner, cases = CASES[slug]
    page = browser.new_page(viewport={'width': width, 'height': 840},
                            reduced_motion='reduce', service_workers='block')
    page.set_default_timeout(4500)
    page.route('**/*', catalog.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    errors, requests = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: requests.append((r.method, r.url)))
    page.goto(catalog.HOST + '/geo/' + slug + '/')
    q = page.locator
    area, mode = q('#f-order-area'), q('#local-mode')
    assert area.input_value() == town, slug
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')

    def draft():
        page.evaluate("window.draft=null; document.getElementById('orderForm').requestSubmit()")
        text = page.evaluate('window.draft')
        assert text and text == q('#order-copy-text').input_value(), (slug, text)
        assert area.input_value() in text and ADDRESS in text, (slug, text)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (slug, width)
        urls = q('a[href]').evaluate_all('links=>links.map(a=>a.href)')
        for url in [page.url, *urls, *(u for _, u in requests)]:
            decoded = unquote_plus(url)
            assert not any(token in decoded for token in (*DETAILS, ADDRESS, '70000000000')), (slug, url)
        return text

    # Ограничиваем выборку заголовками примеров, не затрагивая верхние карточки и прайс.
    nodes = q('main #primer-smety-kran-i-vyshka, main #ceny-avtovyshek, '
              'main a[data-local-mode][data-class]:not([data-local-mode="crane"][data-term="short"])')
    marks = nodes.evaluate_all('els=>els.map(e=>e.id)')
    start, end = marks.index('primer-smety-kran-i-vyshka'), marks.index('ceny-avtovyshek')
    links = [nodes.nth(i) for i in range(start + 1, end)]
    plans = [link.evaluate("e=>[e.dataset.localMode,e.dataset.class,e.dataset.term||'1',e.dataset.orderArea||'']")
             for link in links]
    assert sorted(map(tuple, plans)) == sorted(cases), (slug, plans)
    for link, (kind, models, term, place) in zip(links, plans):
        current = place or area.input_value()
        link.evaluate('e=>e.click()')
        assert mode.input_value() == kind and area.input_value() == current, (slug, kind, current)
        q('#f-order-address').fill(ADDRESS)
        keys = ('crane', 'lift') if kind == 'both' else (kind,)
        amounts = []
        for key, model in zip(keys, models.split(','), strict=True):
            assert q(f'#local-{key}-class').input_value() == model, (slug, kind, model)
            assert q(f'#local-{key}-shifts').input_value() == term, (slug, kind, term)
            if term == 'short':
                continue
            for size in (('25', '32') if model == 'pair' else (model,)):
                rate = rates[key][size]
                assert rate > 0, (slug, key, size)
                amounts.append(rate * int(term))
        for raw in (q('#local-total').inner_text(), draft()):
            value = ''.join(raw.split())
            if term == 'short':
                assert '₽' not in value and 'минимальнуюоплату' in value, (slug, raw)
            else:
                assert all(f'{n}₽' in value for n in amounts), (slug, raw)
                if models == 'pair':
                    assert f'{sum(amounts)}₽' not in value and f'{amounts[1]-amounts[0]}₽' in value, raw
                else:
                    assert f'{sum(amounts)}₽' in value, (slug, raw)

    mode.select_option(owner)
    for selector, value in zip(('#site-first', '#site-second'), DETAILS):
        field = q(f'#local-{owner} {selector}')
        field.evaluate("e=>{const d=e.closest('details'); if(d) d.open=true}")
        field.fill(value)
    other = 'crane' if owner == 'lift' else 'lift'
    for selected in (owner, other, 'both', owner):
        mode.select_option(selected)
        text = draft()
        for token in DETAILS:
            assert text.count(token) == (0 if selected == other else 1), (slug, selected, text)
    assert not errors, (slug, errors)
    assert all(method == 'GET' for method, _ in requests), (slug, requests)
    page.close()
    print(slug, width, len(links), 'examples, rates, switches and privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    args = parser.parse_args()
    catalog.ROOT = args.root.resolve()
    rates = {'crane': prices('kran365-avtokrany.csv'), 'lift': prices('kran365-avtovyshki.csv')}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 1280):
            for slug in CASES:
                check(browser, slug, width, rates)
        browser.close()
