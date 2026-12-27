"""Сохраняем выбор места и двух разных сроков при переходах с городских страниц."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, urlsplit, unquote

from playwright.sync_api import sync_playwright
import check_catalog_order as catalog
from mo_locations import AREAS


DESTINATIONS = {
    'volokolamsk': 'Чисмена',
    'mozhaysk': 'Уваровка',
    'serpuhov': 'Пущино',
    'kashira': 'Ожерелье',
    'elektrostal': 'Фрязево',
    'pavlovskiy-posad': 'Электрогорск',
    'kolomna': 'Озёры', 'zhukovskiy': 'Жуковский',
    'chekhov': 'Новосёлки, Чехов', 'solnechnogorsk': 'Есипово', 'stupino': 'Шматово',
    'sergiev-posad': 'Пересвет', 'noginsk': 'Обухово',
    'dmitrov': 'Белый Раст', 'kotelniki': 'Котельники',
    'istra': 'Дедовск', 'vidnoe': 'Апаринки',
    'balashiha': 'Балашиха, мкр. Железнодорожный', 'mytishchi': 'Грибки',
    'domodedovo': 'Белые Столбы', 'pushkino': 'Софрино', 'podolsk': 'Климовск',
    'himki': 'Подрезково', 'lyubercy': 'Малаховка', 'krasnogorsk': 'Путилково',
    'odincovo': 'Немчиновка', 'ramenskoe': 'Игумново', 'reutov': 'Реутов',
    'korolev': 'Болшево', 'shchelkovo': 'Монино',
}


def test(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 850}, reduced_motion='reduce')
    page.route("**/*", catalog.offline)
    page.set_default_timeout(3500)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    q = page.locator

    def params(url):
        return {k: v[0] for k, v in parse_qs(urlsplit(url).fragment.split('?')[-1]).items()}

    def open_url(href):
        page.goto(catalog.HOST + href)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), href

    def link(key):
        return q('#local-' + key + '-card').get_attribute('href')

    tested = set()
    expected = {n for group in AREAS.values() for _, _, town, _, aliases in group for n in [town, *aliases]}
    for slug, selected in DESTINATIONS.items():
        open_url('/geo/' + slug + '/')
        assert q('.local-rates tbody tr').count() == 7
        assert set(q('#local-towns option').evaluate_all("a=>a.map(o=>o.value)")) == expected
        q('[data-local-mode="both"]').first.click()
        q('#local-crane-class').select_option('32')
        q('#local-crane-shifts').select_option('3')
        q('#local-overnight').select_option(index=2)
        q('#local-lift-class').select_option('21')
        q('#local-lift-shifts').select_option('2')
        def set_value(field, value):
            q(field).evaluate("(el, value) => {el.value=value; el.dispatchEvent(new Event('input',{bubbles:true}));}", value)

        set_value('#f-local-height', '22 м')
        assert not link('lift') and link('crane'), slug
        set_value('#f-local-height', '20')
        assert link('lift'), slug
        set_value('#f-local-height', '')
        if q('#f-lift-mass').count():
            set_value('#f-lift-mass', '33')
            assert not link('crane') and link('lift'), slug
            set_value('#f-lift-mass', '')
            assert link('crane'), slug
        place = q('#f-order-area')
        home = place.input_value()
        for button in q('[data-local-town]').all():
            name = button.get_attribute('data-local-town')
            button.evaluate('e=>e.click()')
            assert name == place.input_value() == params(link('lift'))['place'] == params(link('crane'))['place']
            tested.add((slug, name))
        if home != selected:
            q('.local-near summary').click()
            q(f'[data-local-town="{selected}"]').click()
        else:
            tested.add((slug, home))
        assert place.input_value() == selected
        q('#f-phone').fill('70000000000')
        q('#f-order-address').fill('Въезд 117')
        q('#f-consent').evaluate('el=>el.checked=true')
        q('[data-local-pick="28"][data-shifts="2"]').evaluate('el=>el.click()')
        assert q('#local-mode').input_value() == 'both'
        draft = page.evaluate("()=>{document.getElementById('orderForm').requestSubmit();return window.draft}")
        assert all(item in draft for item in (selected, 'Автокран 32 т', 'Автовышка 28 м', 'Въезд 117'))
        crane, lift = link('crane'), link('lift')
        assert params(crane) == {'place':selected, 'shifts':'3', 'night':'return'}
        assert params(lift) == {'place':selected, 'shifts':'2'}
        assert params(q('[data-local-pick="21"][data-shifts="1"]').get_attribute('href')) == {'place':selected,'shifts':'1'}
        for a in q('a[href^="/avtovyshki/"], a[href^="/uslugi/avtovyshka-"]').all():
            url = a.get_attribute('href')
            if 'place=' in url:
                assert params(url)['place'] == selected, url
        q('#local-lift-shifts').select_option('short')
        short = link('lift')
        assert params(short) == {'place': selected, 'hours': '0'}
        q('#local-crane-shifts').select_option('1')
        assert 'night' not in link('crane')
        q('#local-crane-shifts').select_option('long')
        assert q('#local-crane-card').is_hidden() and not link('crane')
        q('#local-mode').select_option('lift')
        place.fill('Лобня')
        assert params(link('lift'))['place'] == 'Лобня'
        place.fill('Улица 445')
        place.press('Tab')
        assert not q('#f-order-address').input_value()
        assert not q('#order-copy-text').input_value()
        links = [unquote(h) for h in q('a[href]').evaluate_all('a=>a.map(o=>o.href)')]
        assert not any(s in href for href in links for s in ('Въезд 117','70000000000','Улица 445'))
        assert all('place=' not in a for a in links if '/avtovyshki/' in a or '/uslugi/avtovyshka-' in a)
        open_url(crane)
        assert q('#f-order-area').input_value() == selected
        assert q('#kk-shifts').input_value() == '3' and q('#kk-overnight').input_value() == 'return'
        open_url(lift)
        assert q('#f-platform-place').input_value() == selected
        assert q('#f-platform-shifts').input_value() == '2' and q('#f-platform-class').input_value() == '28 м'
        open_url(short)
        assert q('#f-platform-place').input_value() == selected and q('#f-platform-short').is_checked()
    assert not errors, errors
    page.close()
    print(width, len(DESTINATIONS), 'cities,', len(tested), 'local choices,', len(expected), 'names OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default=catalog.ROOT, type=Path)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (360, 1280):
            test(browser, size)
        browser.close()
