"""Check Moscow service areas and combined order drafts. All requests stay offline."""
import argparse
import csv
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
from moscow_districts import DISTRICTS, SOURCE

WIDTHS = (320, 390, 1280)
ROWS = [[code, name, g['district']] for g in DISTRICTS for code, name in g['areas']]
URL = cat.HOST + '/geo/moskva/'


def check(page):
    page.route('**/*', cat.offline)
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => window.draft = text}});
        window.metrics = [];
        window.ym = (...e) => window.metrics.push(e);
    """)
    q = page.locator
    for service in ('avtokrany', 'avtovyshki'):
        page.goto(cat.HOST + '/' + service + '/')
        q('a[href="/geo/moskva/#rayony-moskvy"]').click()
        q('#msk-query').wait_for()
        assert page.url == URL + '#rayony-moskvy'
    query = q('#msk-query')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e => e.checked = true')

    def click(selector):
        q(selector).evaluate('e => e.click()')

    def draft():
        page.evaluate("window.draft = ''")
        click('#orderForm button[type=submit]')
        return page.evaluate('window.draft')

    def total():
        return ''.join(q('#local-total').inner_text().split())

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    fits()
    assert len(ROWS) == len(set(x[0] for x in ROWS)) == 132
    assert q('[data-msk-name]').count() == 132
    for group in DISTRICTS:
        query.fill(group['district'].lower())
        ids = q('[data-msk-name]:visible').evaluate_all('links => links.map(e => e.id.slice(4))')
        assert ids == [item[0] for item in group['areas']], group
        fits()
    for token, count in [('Новая Москва', 8), ('тиНАО', 8), ('Зеленоград', 5), ('черёмушки', 1),
                         ('Щёлково', 0), ('ювао печатники', 1), ('Восточный округ', 16)]:
        query.fill(token)
        assert q('[data-msk-name]:visible').count() == count, token
        assert q('#msk-empty').is_visible() == (count == 0)
    q('#msk-reset').click()
    assert not query.input_value() and q('.msk-group:visible').count() == 12
    click('.local-start [data-class="50,32"]')
    assert '75830' in total(), total()
    for classes, amount in [('25', '23880'), ('28', '21300'), ('25,28', '45180')]:
        click(f'.page-hero [data-class="{classes}"]')
        assert amount in total() and amount in ''.join(draft().split()), total()
    click('[data-local-plan="25,1,28,2"]')
    assert '66480' in total() and '66480' in ''.join(draft().split()), total()
    click('.page-hero [data-class="25,28"]')
    failed = page.evaluate("""rows => {
      const query = document.getElementById('msk-query');
      const form = document.getElementById('orderForm');
      const area = document.getElementById('f-order-area');
      return rows.filter(([code, name, district]) => {
        const el = document.getElementById('msk-' + code);
        query.value = name;
        query.dispatchEvent(new Event('input', {bubbles:true}));
        if (!el || !el.offsetWidth || el.textContent !== name) return true;
        el.click();
        const expected = 'Москва, ' + district + ', район ' + name;
        if (area.value !== expected) return true;
        window.draft = '';
        form.requestSubmit();
        return !window.draft.includes(expected) || !window.draft.includes('Телефон') ||
          !window.draft.replace(/\\s/g, '').includes('45180');
      });
    }""", ROWS)
    assert not failed, (len(failed), failed[:2])
    query.fill('печаТники')
    query.press('Enter')
    assert 'Печатники' in q('#f-order-area').input_value()
    q('#f-order-address').fill('СкладТест47')
    assert 'СкладТест47' in draft()
    query.fill('Щукино')
    q('[data-msk-name="Щукино"]').click()
    msg = draft()
    assert 'Щукино' in msg and 'СкладТест47' not in msg and 'Печатники' not in msg, msg
    query.fill('Печатники')
    q('[data-msk-name="Печатники"]').click()
    assert 'СкладТест47' in draft()
    for shifts, value in [(1, '114010'), (2, '146810')]:
        click(f'[data-local-plan="70,1,40,{shifts}"]')
        assert value in total() and value in ''.join(draft().split()), total()
    fits()
    click('.local-start [data-class="32"]')
    assert '23880' in total()
    prices = q('.local-rates [data-local-pick]')
    assert prices.count() == 14
    for a in prices.all():
        a.evaluate('e => e.click()')
        assert q('#local-lift-class').input_value() == a.get_attribute('data-local-pick')
        assert q('#local-lift-shifts').input_value() == a.get_attribute('data-shifts')
        price = ''.join(c for c in a.inner_text() if c.isdigit())
        assert (price in total()) if price else '₽' not in total(), total()
    click('.local-start [data-class="32"]')
    click('.local-hourly')
    q('#local-time-compare').check()
    msg = draft()
    assert 'два отдельных расчёта' in msg and '₽' not in msg, msg
    assert 'СкладТест47' not in page.evaluate('JSON.stringify(metrics) + decodeURI(location.href)')
    fits()
    assert not errors, errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in WIDTHS:
            p = browser.new_page(viewport={'width': width, 'height': 843}, reduced_motion='reduce')
            check(p)
            p.close()
            print(width, 'OK', len(ROWS), 'districts')
        browser.close()
    if args.report:
        with args.report.open('w', encoding='utf-8-sig', newline='') as fp:
            out = csv.writer(fp, delimiter=';')
            out.writerow(['ОКАТО', 'Район', 'Округ', 'Страница', 'Источник', *WIDTHS])
            for code, name, group in ROWS:
                out.writerow([code, name, group, URL + '#msk-' + code, SOURCE, *['OK'] * len(WIDTHS)])
