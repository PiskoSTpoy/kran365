"""Кашира → заявка на освещение нескольких участков. Без сети и системного буфера."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


CITY = '/geo/kashira/'
SERVICE = '/uslugi/avtovyshka-dlya-zameny-svetilnikov/'
PRIVATE = 'Въезд-КШ-481'


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 840}, reduced_motion='reduce',
                            service_workers='block')
    page.set_default_timeout(4500)
    page.route('**/*', cat.offline)
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard',
        {value: {writeText: async text => window.draft = text}})""")
    errors, calls = [], []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('request', lambda r: calls.append((r.method, unquote(r.url))))
    q = page.locator

    def no_private_links():
        urls = unquote(page.evaluate('Array.from(document.links, a => a.href).join()'))
        assert PRIVATE not in urls and '70000000000' not in urls
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')

    for place, height, term in [('Кашира', '21', '2'), ('Ожерелье', '28', 'short')]:
        page.goto(cat.HOST + CITY)
        assert q('#kashira-svet').is_visible()
        link = q(f'#kashira-svet + p + p + p a[href^="{SERVICE}"]')
        assert unquote(link.get_attribute('href')) == SERVICE + '#order?place=Кашира'
        q('.local-start [data-local-mode=lift]').click()
        if place != 'Кашира':
            q('.local-near summary').click()
            q(f'[data-local-town="{place}"]').click()
        q('#local-lift-class').select_option(height)
        q('#local-lift-shifts').select_option(term)
        q('#f-phone').fill('70000000000')
        q('#f-order-address').fill(PRIVATE)
        no_private_links()

        expected = {'place': [place], 'height': [height]}
        if term == 'short':
            expected['hours'] = ['0']
        else:
            expected['shifts'] = [term]
        url = urlsplit(link.get_attribute('href'))
        assert url.path == SERVICE and not url.query and url.fragment.startswith('order?')
        assert parse_qs(url.fragment[6:], keep_blank_values=True) == expected, url

        link.click()
        page.wait_for_load_state()
        assert urlsplit(page.url).path == SERVICE and PRIVATE not in unquote(page.url)
        assert q('#order').evaluate('el => el.getBoundingClientRect().top < innerHeight')
        assert q('#f-platform-place').input_value() == place
        assert q('#f-platform-class').input_value() == height + ' м'
        assert q('#f-platform-short').is_checked() == (term == 'short')
        if term != 'short':
            assert q('#f-platform-shifts').input_value() == term
        assert not q('#f-platform-address').input_value() and not q('#f-phone').input_value()

        for zone in [('До поворота, опоры 1–2', '4', '9', '3', 'До 10 утра'),
                     ('После поворота, опора 3', '1', '8', '4', 'После 12')]:
            q('#light-add').click()
            row = q('#light-rows fieldset').last
            for key, value in zip(('area', 'count', 'height', 'offset', 'access'), zone):
                row.locator(f'[data-part={key}]').fill(value)
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        q('#orderForm button[type=submit]').click()
        text = page.evaluate('window.draft')
        assert text and text == q('#order-copy-text').input_value()
        assert all(part in text for part in (
            place, 'Класс автовышки: ' + height + ' м', 'Зон в заявке — 2',
            'Указано светильников — 5', 'До поворота, опоры 1–2', 'После поворота, опора 3',
            'высота — 9 м', 'отступ — 4 м', 'До 10 утра', 'После 12', cat.HOST + SERVICE,
        )), text
        if term == 'short':
            assert 'Несколько часов' in text and 'Число смен' not in text and '₽' not in text
        else:
            assert 'Число смен: 2' in text
        assert PRIVATE not in text
        no_private_links()

    assert not errors, errors
    assert all(method == 'GET' and PRIVATE not in url for method, url in calls)
    page.close()
    print(width, 'Kashira, Ozherelye, 2 zones OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
