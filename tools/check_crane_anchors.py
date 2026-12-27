"""Город → раздел карточки автокрана → текст заявки. Playwright без внешней сети."""
import argparse
from pathlib import Path
import re
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


BOOM = 'strela-31-m'
SHORT = 'avtokran-na-2-ili-4-chasa'
CARD = '/avtokrany/25-tonn/'
LINK = re.compile(r'<a [^>]*href="(/avtokrany/\d+-tonn/)#([a-z][a-z0-9-]*)"')
PRIVATE = 'КПП-WEST-2208'


def cases():
    for file in sorted((cat.ROOT / 'geo').glob('*/index.html')):
        source = file.read_text(encoding='utf-8')
        if 'local-rental.js' not in source:
            continue
        hits = {}
        for path, anchor in LINK.findall(source):
            n = hits.get((path, anchor), 0)
            hits[path, anchor] = n + 1
            yield '/geo/' + file.parent.name + '/', path, anchor, n


def check(browser, width, links):
    p = browser.new_page(viewport={'width': width, 'height': 820}, reduced_motion='reduce',
                         service_workers='block')
    p.route('**/*', cat.offline)
    p.set_default_timeout(5000)
    errors, calls = [], []
    p.on('pageerror', lambda err: errors.append(str(err)))
    p.on('request', lambda r: calls.append((r.method, unquote(r.url))))
    p.add_init_script("""Object.defineProperty(navigator, 'clipboard',
        {value: {writeText: async text => window.draft = text}})""")
    q = p.locator

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        q('#orderForm button[type=submit]').click()
        text = p.evaluate('window.draft')
        assert text and text == q('#order-copy-text').input_value()
        assert PRIVATE not in text and '?' not in text.split('Страница: ')[-1], text
        return text

    for i, (city, path, anchor, nth) in enumerate(links):
        p.goto(cat.HOST + city)
        q('.local-start [data-local-mode="crane"]').first.click()
        area = q('#f-order-area')
        if city == '/geo/moskva/':
            area.fill('Москва, ЦАО, район Арбат')
        if anchor == BOOM and width == 1280:
            area.fill('Дедовск')
        town = area.input_value()
        assert town
        shifts, night = [('1', ''), ('2', 'stay'), ('4', 'return'), ('60', '')][i % 4]
        if anchor == BOOM:
            shifts, night = ('2', 'return') if width == 320 else ('4', 'stay')
        if anchor == SHORT and q('#local-crane-shifts option[value=short]').count():
            shifts, night = 'short', ''
        q('#local-crane-shifts').select_option(shifts)
        if night:
            q('#local-overnight').select_option(index=1 if night == 'stay' else 2)
        q('#f-order-address').fill(PRIVATE)
        q('#f-phone').fill('70000000000')
        link = q(f'a[href^="{path}#{anchor}"]').nth(nth)
        url = urlsplit(link.get_attribute('href'))
        expected = {'place': [town]}
        if shifts != 'short':
            expected['shifts'] = [shifts]
        if night:
            expected['night'] = [night]
        section, sep, data = url.fragment.partition('?')
        assert url.path == path and not url.query and section == anchor and sep, (city, url)
        assert parse_qs(data, keep_blank_values=True) == expected, (city, url, expected)
        assert PRIVATE not in unquote(p.evaluate('Array.from(document.links, a => a.href).join()'))
        link.click()
        p.wait_for_load_state()
        assert urlsplit(p.url).path == path
        p.wait_for_function("""id => {
            const rect = document.getElementById(id).getBoundingClientRect();
            return rect.top >= 60 && rect.bottom < innerHeight;
        }""", arg=anchor)
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert q('#f-order-area').input_value() == town
        assert not q('#f-order-address').input_value() and not q('#f-phone').input_value()
        assert q('#kk-shifts').input_value() == ('1' if shifts == 'short' else shifts)
        assert q('#kk-overnight').input_value() == night
        if anchor == BOOM:
            q('[data-boom-minimum="31"]').first.click()
        elif anchor == SHORT:
            q('a[href="#f-lift-window"]').first.click()
            q('#f-lift-window').fill('4 часа')
        else:
            q('#kk-request').click()
        text = draft()
        assert town in text and 'Автокран ' + path.split('/')[2].split('-')[0] + ' т' in text, text
        if shifts == 'short':
            assert '4 часа' in text and 'смен:' not in text, text
        else:
            assert f'смен: {shifts}' in text, text
        if night:
            assert ('Остаётся' if night == 'stay' else 'возвращается') in text, text
        if anchor == BOOM:
            assert 'основная стрела от 31 м' in text

    # Не передаём свободное место подачи и неизвестные сроки. Якорь остаётся рабочим.
    p.goto(cat.HOST + '/geo/istra/')
    q('.local-start [data-local-mode="crane"]').first.click()
    q('#f-order-area').fill(PRIVATE)
    q('#local-crane-shifts').select_option('long')
    link = q(f'a[href^="{CARD}#{BOOM}"]').first
    assert link.get_attribute('href') == CARD + '#' + BOOM
    q('#local-crane-shifts').select_option('2')
    assert link.get_attribute('href') == CARD + '#' + BOOM + '?shifts=2'

    # Проверяем разбор фрагмента и прежний вариант #rent на чистой странице.
    for anchor, days, night, result in [
        (BOOM, '61', 'stay', '1'), (BOOM, '0', 'return', '1'),
        (BOOM, '1', 'stay', '1'), (BOOM, '60', 'other', '60'),
        ('f-phone', '2', 'stay', '1'), ('rent', '3', 'return', '3'),
    ]:
        p.goto('about:blank')
        town = 'Истра' if anchor == 'rent' else PRIVATE
        p.goto(cat.HOST + f'{CARD}#{anchor}?place={town}&shifts={days}&night={night}')
        assert q('#kk-shifts').input_value() == result
        assert q('#kk-overnight').input_value() == ('return' if anchor == 'rent' else '')
        assert q('#f-order-area').input_value() == ('Истра' if anchor == 'rent' else '')
        if anchor == 'rent':
            q('#kk-request').click()
            text = draft()
            assert 'Истра' in text and 'смен: 3' in text and 'возвращается' in text
    assert not errors, errors
    assert all(method == 'GET' and PRIVATE not in url.split('#')[0] for method, url in calls)
    print(width, len(links), 'city links, validation and #rent OK', flush=True)
    p.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    links = list(cases())
    assert {BOOM, SHORT}.issubset({link[2] for link in links})
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 1280):
            check(browser, width, links)
        browser.close()
