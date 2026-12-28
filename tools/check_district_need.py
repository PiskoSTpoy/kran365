"""Возврат из справочника Подмосковья с высотой точки, пола люльки или классом по ТЗ."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from mo_locations import AREAS


CENTRES = {f'mo-{code}': town for group in AREAS.values() for code, _, town, _, _ in group}
REGION = '/geo/moskovskaya-oblast/'
CATALOG = '/avtovyshki/'
CARD = '/avtovyshki/22-metra/'
CASES = (
    ('point', 'need', 'point-22', 'Точка работы на 22 м'),
    ('floor-22', 'need', 'floor-22', 'Пол люльки на 22 м'),
    ('exact', 'spec', 'exact-22', 'Именно 22 м по ТЗ'),
    ('min-22', 'spec', 'min-22', 'От 22 м по ТЗ'),
)
MARKER = 'ENTRY7322'
PHONE = '70000000000'


def params(url, path, anchor):
    parts = urlsplit(url)
    assert parts.path == path and not parts.query, url
    assert parts.fragment.startswith(anchor + '?'), url
    return parse_qs(parts.fragment.split('?', 1)[1], keep_blank_values=True)


def district_links(page):
    """Открыть каждую группу через поиск и нажать на её населённый пункт."""
    return page.evaluate("""() => {
        const query = document.getElementById('mo-query');
        return [...document.querySelectorAll('[data-mo-item]')].map(row => {
            query.value = row.dataset.town;
            query.dispatchEvent(new Event('input', {bubbles:true}));
            const link = row.querySelector('[data-mo-pick]');
            if (!link.getClientRects().length) throw Error(row.id);
            link.click();
            return [row.id, document.getElementById('f-order-area').value,
                    document.getElementById('mo-lift').href];
        });
    }""")


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 850}, reduced_motion='reduce',
                            service_workers='block', is_mobile=width < 700, has_touch=width < 700)
    page.context.route('**/*', catalog.offline)
    page.set_default_timeout(6000)
    page.add_init_script("addEventListener('pageshow', () => setTimeout(() => window.ready73 = true, 0))")
    requests, errors = [], []
    page.context.on('request', lambda req: requests.append((req.method, unquote_plus(req.url))))
    page.on('pageerror', lambda err: errors.append(str(err)))
    q = page.locator

    def follow(selector):
        link = q(selector).first
        url = link.evaluate('a => a.href')
        assert MARKER not in url and PHONE not in url
        link.click()
        page.wait_for_url(url)
        page.wait_for_function('window.ready73 === true')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), url
        assert not q('#f-phone').input_value()
        return url

    assert len(CENTRES) == 56
    for origin in (CATALOG, CARD):
        hourly = origin == CARD
        term = {'hours': ['4']} if hourly else {'shifts': ['3']}
        for key, field, value, label in CASES:
            page.goto(catalog.HOST + origin)
            page.wait_for_function('window.ready73 === true')
            q('#f-platform-place').fill('Химки')
            q('#f-phone').fill(PHONE)
            q('#f-platform-address').fill(MARKER)
            if hourly:
                q('#f-platform-short').check()
                q('#f-platform-duration').select_option(index=4)
            else:
                q('#f-platform-shifts').fill('3')
            q(f'[data-lift-need="{key}"]').first.click()
            expected = {field: [value], **term}
            url = follow('[data-platform-district]')
            assert params(url, REGION, 'okruga') == dict(expected, place=['Химки']), url
            assert q('#f-order-area').input_value() == 'Химки'
            assert not q('#f-order-address').input_value()
            text = q('#mo-height').inner_text()
            assert label in text and '₽' not in text, text
            rows = district_links(page)
            assert len(rows) == len(CENTRES) and {code: town for code, town, _ in rows} == CENTRES
            for code, town, url in rows:
                assert params(url, CATALOG, 'order') == dict(expected, place=[town]), (code, url)
            q('#mo-both').click()
            assert q('#mo-metres').input_value() == value
            draft = q('#mo-pair-text').input_value()
            duration = 'часов: 4' if hourly else 'смен: 3'
            assert label in draft and duration in draft and '₽' not in q('#mo-height').inner_text(), draft
            assert not q('[data-mo-height][href*="need="],[data-mo-days][href*="need="]').count()
            q('#mo-access').fill(MARKER)
            q('#f-order-address').fill(MARKER)
            q('#f-phone').fill(PHONE)
            town = rows[-1][1]
            transfer = dict(expected, place=[town])
            assert params(q('#mo-gate').get_attribute('href'), CARD, 'proezd-22') == transfer
            for action, path, anchor in [('#mo-lift', CATALOG, 'order'), ('#mo-gate', CARD, 'proezd-22')]:
                if action == '#mo-gate':
                    back = follow('[data-platform-district]')
                    assert params(back, REGION, 'okruga') == transfer, back
                url = follow(action)
                assert params(url, path, anchor) == transfer, url
                assert q('#f-platform-place').input_value() == town
                assert not q('#f-platform-address').input_value()
                assert q('#f-platform-short').is_checked() == hourly
                if hourly:
                    assert q('#f-platform-duration').evaluate('e=>e.selectedIndex') == 4
                else:
                    assert q('#f-platform-shifts').input_value() == '3'
                assert not q('#f-platform-estimate').input_value()
                cls = q('#f-platform-class').input_value()
                assert ('Подобрать по задаче' == cls if field == 'need' else label in cls), cls
                assert q('#f-platform-height').input_value() == ('22' if value == 'point-22' else '')
                assert q('#f-platform-floor').input_value() == ('22' if value == 'floor-22' else '')
            if field == 'need':
                changed = '#f-platform-height' if key == 'point' else '#f-platform-floor'
                q(changed).fill('23.5')
                href = q('[data-platform-district]').first.get_attribute('href')
                assert params(href, REGION, 'okruga') == dict(term, place=[town], review=['height']), href

    page.goto(catalog.HOST + REGION + '#okruga?need=point-22&shifts=3')
    q('#mo-both').click()
    page.get_by_role('button', name='Снять особые требования к вышке').click()
    assert params(q('#mo-lift').get_attribute('href'), CATALOG, 'order') == {'shifts': ['3']}
    q('#mo-metres').select_option('28')
    assert params(q('#mo-lift').get_attribute('href'), '/avtovyshki/28-metrov/', 'order') == {'shifts': ['3']}
    assert params(q('#mo-gate').get_attribute('href'), CARD, 'proezd-22') == {'shifts': ['3']}
    page.goto(catalog.HOST + REGION + '#okruga?need=point-999&shifts=3')
    page.wait_for_function("document.getElementById('mo-metres').value === ''")
    assert params(q('#mo-lift').get_attribute('href'), CATALOG, 'order') == {'shifts': ['3']}
    assert all(m == 'GET' and MARKER not in url and PHONE not in url for m, url in requests)
    assert not errors, errors
    page.close()
    print(width, len(CENTRES), 'districts x', len(CASES), 'requests, catalog and 22 m gate, terms and privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (360, 1366):
            check(chromium, size)
        chromium.close()
