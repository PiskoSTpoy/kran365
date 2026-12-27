"""Проверка длины стрелы, вылета и копии расчёта на две смены для автокранов 25 т. Сеть отключена."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


def check(page, model, limit, over, *, check_reach=False):
    page.goto(catalog.HOST + '/avtokrany/25-tonn/')
    q = page.locator
    q('#f-phone').fill('70000000000')
    q('#f-consent').check()
    q('#f-crane-model').select_option(label=model)
    q('#kk-shifts').fill('2')
    # С подачей в копию попадает полная сумма. Проверяем, что она исчезает и возвращается.
    q('#kk-mode').select_option('flat')
    q('#kk-flat').fill('5000')
    q('#kk-request').click()
    rate = int(q('#kk-type option:checked').get_attribute('data-rate'))
    total = f'{2 * rate + 5000}₽'
    boom = q('#f-required-boom')
    review = q('#crane-review')
    copied = q('#order-copy-text')

    def copy():
        assert not copied.input_value(), (model, 'Не сброшена старая копия')
        page.evaluate('window.draft = null')
        q('#orderForm').evaluate('form => form.requestSubmit()')
        draft = page.evaluate('window.draft')
        assert draft and draft == copied.input_value(), model
        assert model in draft and 'смен: 2' in draft and boom.input_value() in draft, draft
        return draft

    def priced():
        assert review.is_hidden() and q('#kk-print').is_enabled(), model
        assert q('#kk-price').is_visible() and q('#kk-total').is_visible(), model
        draft = copy()
        assert total in ''.join(draft.split()) and 'по запросу' not in draft.lower(), draft

    def on_request():
        draft = copy()
        assert '₽' not in draft and 'по запросу' in draft.lower(), draft
        assert review.is_visible() and review.inner_text() in draft, draft
        assert q('#kk-price').is_hidden() and q('#kk-total').is_hidden(), model
        assert q('#kk-print').is_disabled() and not q('#f-delivery').input_value(), model
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), model

    valid_boom = f'основная стрела от {limit} м'
    boom.fill(valid_boom)
    priced()
    for value in ('основная стрела от 31 м', over):
        boom.fill(value)
        on_request()
        boom.fill(valid_boom)
        priced()

    if check_reach:
        points = (q('#f-lift-pickup'), q('#f-lift-reach'))
        for point in points:
            point.fill('26')
        priced()
        for point in points:
            point.fill('26,1')
            on_request()
            point.fill('26')
            priced()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={'width': width, 'height': 900},
                                    service_workers='block', reduced_motion='reduce')
            page.set_default_timeout(5000)
            page.route('**/*', catalog.offline)
            page.add_init_script("""
                Object.defineProperty(navigator, 'clipboard', {value: {writeText: async msg => window.draft = msg}});
            """)
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            check(page, 'Ивановец КС-45717К-1В', '21', '21,1 м')
            check(page, 'Ивановец КС-45717К-1Р', '30,7', '30.8 м', check_reach=True)
            assert not errors, errors
            page.close()
            print(f'{width}px OK')
        browser.close()


if __name__ == '__main__':
    main()
