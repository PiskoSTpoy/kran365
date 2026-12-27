"""Проверяем подбор в Москве и переход к карточкам без передачи свободного текста."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
import moscow_districts


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 835}, reduced_motion='reduce')
    page.route('**/*', cat.offline)
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    q = page.locator
    page.goto(cat.HOST + '/geo/moskva/')
    q('#local-mode').select_option('both')
    q('#local-lift-class').select_option('32')
    q('#local-lift-shifts').select_option('3')
    q('#local-crane-class').select_option('50')
    q('#local-crane-shifts').select_option('2')
    q('#local-overnight').select_option(index=2)
    names = [moscow_districts.location(name, group['district'])
             for group in moscow_districts.DISTRICTS for _, name in group['areas']]
    assert len(set(names)) == 132
    failed = page.evaluate("""names => {
      const links = [...document.querySelectorAll('[data-msk-name]')];
      return names.filter((place, i) => {
        links[i].click();
        return ['lift', 'crane'].some(key => {
          const card = document.getElementById('local-' + key + '-card');
          const params = new URLSearchParams(card.hash.split('?')[1]);
          return card.hidden || params.get('place') !== place ||
            params.get('shifts') !== (key === 'lift' ? '3' : '2');
        });
      });
    }""", names)
    assert not failed, failed

    def route(key, path, **expected):
        card = q('#local-' + key + '-card')
        assert card.is_visible()
        url = card.get_attribute('href')
        parts = urlsplit(url)
        assert parts.path == path and not parts.query, url
        assert parse_qs(parts.fragment.split('?')[1]) == {k: [v] for k, v in expected.items()}, url
        return url

    q('#msk-query').fill('Арбат')
    q('[data-msk-name="Арбат"]').click()
    place = 'Москва, ЦАО, район Арбат'
    q('#f-order-address').fill('Въезд 913')
    q('#f-comment').fill('Тестовая пометка')
    q('#f-phone').fill('70000000000')
    crane = route('crane', '/avtokrany/50-tonn/', place=place, shifts='2', night='return')
    q('#local-mode').select_option('lift')
    assert q('#local-crane-card').is_hidden()
    lift = route('lift', '/avtovyshki/32-metrov/', place=place, shifts='3')
    for value, valid in [('33', False), ('31', True), ('нет данных', False), ('', True)]:
        q('#f-local-height').evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", value)
        assert bool(q('#local-lift-card').get_attribute('href')) == valid
    q('#local-lift-shifts').select_option('short')
    short = route('lift', '/avtovyshki/32-metrov/', place=place, hours='0')
    q('#local-lift-shifts').select_option('long')
    assert not q('#local-lift-card').get_attribute('href')
    q('#local-lift-shifts').select_option('3')
    q('#f-order-area').fill(place + ', дом 731')
    route('lift', '/avtovyshki/32-metrov/', shifts='3')
    hrefs = q('a[href]').evaluate_all('a=>a.map(l=>l.href)')
    assert not any(s in unquote_plus(href) for href in hrefs
                   for s in ('Въезд 913', 'Тестовая пометка', '70000000000', 'дом 731'))
    q('#f-order-area').fill(place)
    q('#local-lift-card').click()
    page.wait_for_url(cat.HOST + lift)
    assert q('#f-platform-place').input_value() == place
    assert q('#f-platform-class').input_value() == '32 м'
    assert q('#f-platform-shifts').input_value() == '3'
    assert '71640' in ''.join(q('#f-platform-estimate').input_value().split())
    assert not q('#f-platform-address').input_value()
    assert set(names) <= set(q('#platform-towns option').evaluate_all('a=>a.map(o=>o.value)'))
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.goto(cat.HOST + '/geo/moskva/')
    page.goto(cat.HOST + short)
    assert q('#f-platform-place').input_value() == place and q('#f-platform-short').is_checked()
    page.goto(cat.HOST + crane)
    assert set(names) <= set(q('#mo-route-towns option').evaluate_all('a=>a.map(o=>o.value)'))
    assert q('#f-order-area').input_value() == place
    assert q('#kk-shifts').input_value() == '2' and q('#kk-overnight').input_value() == 'return'
    assert not q('#f-order-address').input_value()
    assert not errors, errors
    page.close()
    print(width, '132 districts, lift, hourly trip, crane, privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
