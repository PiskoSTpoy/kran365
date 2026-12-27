"""Места подачи за пределами центров округов МО. Проверка на локальной копии без отправки форм."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from mo_locations import AREAS


REGION = '/geo/moskovskaya-oblast/'
CRANE = '/avtokrany/25-tonn/'
LIFT = '/avtovyshki/50-metrov/'
PLACES = [(code, name) for rows in AREAS.values() for code, _, _, _, names in rows for name in names]
MARKER = 'PRIVATE7409'


def inspect_names(page):
    """Выбрать каждое дополнительное название и повторить ввод с клавиатуры."""
    return page.evaluate(r"""() => {
      const byId = id => document.getElementById(id);
      const area = byId('f-order-area');
      const query = byId('mo-query');
      const input = (el, text) => {
        el.value = text;
        el.dispatchEvent(new Event('input', {bubbles: true}));
      };
      const result = [];
      for (const button of document.querySelectorAll('.mo-town__alias button')) {
        const row = button.closest('[data-mo-item]');
        const name = button.textContent;
        const typed = name.toLowerCase().replace(/ё/g, 'е').replace(/[.,]/g, '')
          .replace(/-(?!\d)/g, ' ').replace(/ /g, '  ');
        input(query, typed);
        if (!button.getClientRects().length) throw Error(row.id + ' ' + name);
        button.click();
        if (area.value !== name || !row.classList.contains('is-selected'))
          throw Error(row.id + ' ' + name + ' выбрано неверно');
        const crane = byId('kk-details').href;
        const lift = byId('mo-lift').href;
        input(area, typed);
        result.push([row.id.slice(3), name, crane, lift, byId('kk-details').href, byId('mo-lift').href]);
      }
      return result;
    }""")


def check_link(url, path, place, shifts):
    parts = urlsplit(url)
    assert parts.path == path and not parts.query, url
    params = parse_qs(parts.fragment.split('?')[-1], keep_blank_values=True)
    assert params == {'place': [place], 'shifts': [shifts]}, (place, unquote_plus(url))


def setup(page):
    page.goto(catalog.HOST + REGION + '#mo-50m?shifts=2')
    page.locator('#mo-both').click()
    page.locator('#mo-tonnes').select_option(CRANE)
    page.locator('#mo-days').fill('3')


def run(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 860}, reduced_motion='reduce',
                            service_workers='block', has_touch=width < 700, is_mobile=width < 700)
    page.context.route('**/*', catalog.offline)
    page.set_default_timeout(6500)
    errors, calls = [], []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.context.on('request', lambda req: calls.append((req.method, unquote_plus(req.url))))
    q = page.locator

    def check_list(selector):
        names = q(selector + ' option').evaluate_all('os=>os.map(o=>o.value)')
        assert len(names) == len(set(names)) and {n for _, n in PLACES} <= set(names)

    def follow(selector):
        link = q(selector).first
        url = link.evaluate('a=>a.href')
        assert MARKER not in unquote_plus(url)
        link.click()
        page.wait_for_url(url)
        page.wait_for_load_state()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url

    setup(page)
    check_list('#mo-route-towns')
    data = inspect_names(page)
    assert len(PLACES) == 206 and [(code, name) for code, name, *_ in data] == PLACES
    for code, town, crane, lift, typed_crane, typed_lift in data:
        for url in (crane, typed_crane):
            check_link(url, CRANE, town, '3')
        for url in (lift, typed_lift):
            check_link(url, LIFT, town, '2')
    q('#mo-query').fill('Верея')
    candidates = [(code, name) for code, name in PLACES if 'Верея' in name]
    assert len(candidates) == q('[data-mo-item]:visible').count() == 3
    for code, town in candidates:
        q('#mo-query').fill('Верея')
        q('#mo-' + code).get_by_role('button', name=town, exact=True).click()
        typed = town.replace('.', '').replace(',', '').replace('-', ' ')
        q('#f-order-area').fill(typed)
        q('#f-order-address').fill(MARKER)
        check_link(q('#kk-details').get_attribute('href'), CRANE, town, '3')
        follow('#kk-details')
        check_list('#mo-route-towns')
        assert q('#f-order-area').input_value() == town
        assert not q('#f-order-address').input_value()
        assert q('#kk-shifts').input_value() == '3'
        follow(f'a[href^="{REGION}#mo-25t"]')
        assert q('#f-order-area').input_value() == town
        assert q('#mo-' + code + '.is-selected').count() == 1
        setup(page)
    area = q('#f-order-area')
    for name in ['Верея', 'д. Верея', 'Лесной', 'пгт Лесной, дом 1', 'Жилино, 1',
                 'пгт Лесной, Пушкинский округ, д. 7', 'Ликино-Дулёво, ' + MARKER]:
        area.fill(name)
        area.press('Tab')
        for selector in ('#kk-details', '#mo-lift', '#mo-gate'):
            link = q(selector).get_attribute('href')
            assert 'place=' not in link and MARKER not in unquote_plus(link), (name, link)
    area.fill('Жилино-1')
    for selector, path, shifts in [('#kk-details', CRANE, '3'), ('#mo-lift', LIFT, '2'),
                                   ('#mo-gate', '/avtovyshki/22-metra/', '2')]:
        check_link(q(selector).get_attribute('href'), path, 'Жилино-1', shifts)
    area.fill('Ликино Дулево')
    q('#f-order-address').fill(MARKER)
    follow('#mo-lift')
    check_list('#platform-towns')
    page.wait_for_function("document.getElementById('f-platform-place').value === 'Ликино-Дулёво'")
    assert q('#f-platform-class').input_value() == '50 м'
    assert q('#f-platform-shifts').input_value() == '2'
    assert not q('#f-platform-address').input_value()
    assert '₽' not in q('#f-platform-estimate').input_value()
    assert '₽' not in q('#platform-total').inner_text()
    follow('[data-platform-district]')
    assert q('#f-order-area').input_value() == 'Ликино-Дулёво'
    assert q('#mo-metres').input_value() == '50'
    assert q('#mo-period').input_value() == '2'
    assert all(method == 'GET' and MARKER not in url for method, url in calls)
    assert not errors, errors
    page.close()
    print(width, len(data), 'places, crane and lift links, three distinct Vereya routes and privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for width in (360, 1366):
            run(chromium, width)
        chromium.close()
