"""Офлайн-проверка переходов из Истры к проезду вышки 22 м и очистке крыши."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 850},
                            reduced_motion='reduce', service_workers='block')
    page.context.route('**/*', catalog.offline)
    page.set_default_timeout(4500)
    errors, requests = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.context.on('request', lambda req: requests.append((req.method, req.url)))
    q = page.locator
    page.goto(catalog.HOST + '/geo/istra/')
    q('#local-mode').select_option('lift')
    q('#f-order-area').fill('Химки')
    q('#local-lift-shifts').select_option('3')
    marker = 'ISTRA22047'
    address = f'Частный въезд {marker}'
    q('#f-order-address').fill(address)
    assert q('#f-order-address').input_value() == address

    def check_page():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, page.url)
        links = q('a[href]').evaluate_all('links => links.map(a => a.href)')
        for url in [page.url, *links]:
            assert marker not in unquote_plus(url), url

    check_page()
    terms = {'place': ['Химки'], 'shifts': ['3']}
    for path, prefix, expected in (
        ('/avtovyshki/22-metra/', 'proezd-22?', terms),
        ('/uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/', '', dict(terms, spec=['exact-22'])),
    ):
        link = q(f'a[href^="{path}"]')
        url = link.evaluate('a => a.href')
        parts = urlsplit(url)
        assert not parts.query and parts.path == path and parts.fragment.startswith(prefix), url
        params = parts.fragment.removeprefix(prefix or 'order?')
        assert parse_qs(params, keep_blank_values=True) == expected, unquote_plus(url)
        link.click()
        page.wait_for_url(url)
        assert q('#f-platform-place').input_value() == 'Химки', url
        assert q('#f-platform-shifts').input_value() == '3', url
        assert not q('#f-platform-short').is_checked(), url
        assert not q('#f-platform-address').input_value(), url
        values = q('#orderForm').evaluate('f => [...f.elements].map(e => e.value || "")')
        assert all(marker not in value for value in values), url
        check_page()

    assert all(method == 'GET' and marker not in unquote_plus(url) for method, url in requests)
    assert not errors, errors
    page.close()
    print(width, 'Istra -> 22 m -> roof cleaning, town, shifts and privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (390, 1280):
            check(chromium, size)
        chromium.close()
