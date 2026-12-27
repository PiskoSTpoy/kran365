"""Проверка расчёта для нескольких зон или домов. Локальные файлы и подменённый буфер."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


def check(page, slug, prefix, height_part, reach_part, title):
    page.goto(catalog.HOST + '/uslugi/avtovyshka-dlya-' + slug + '/')
    q = page.locator
    q('#f-phone').fill('70000000000')
    q('#f-consent').check()
    size = q('#f-platform-class')
    size.select_option('21 м')
    q('#f-platform-shifts').fill('2')
    total = q('#platform-total')
    estimate = q('#f-platform-estimate')
    warning = q('#platform-check')

    def copy():
        page.evaluate("window.draft = null")
        q('#orderForm').evaluate('form => form.requestSubmit()')
        draft = page.evaluate('window.draft')
        assert draft and draft == q('#order-copy-text').input_value()
        return draft

    def priced():
        rate = int(q('#f-platform-class option:checked').get_attribute('data-rate'))
        assert warning.evaluate('el => el.hidden') and total.get_attribute('data-review') is None
        assert str(rate * 2) + '₽' in ''.join(total.text_content().split())
        assert estimate.input_value() == total.text_content()
        assert total.text_content() in copy()

    def blocked(cause, value):
        message = total.text_content()
        assert message.startswith(title + '.') and cause in message and '₽' not in message, message
        assert not warning.evaluate('el => el.hidden') and warning.text_content() == message
        assert total.get_attribute('data-review') is not None and not estimate.input_value()
        assert not q('#order-copy-text').input_value()
        draft = copy()
        assert '₽' not in draft and 'Расчёт смен' not in draft and 'на проверку' in draft, draft
        assert title in draft and value in draft, draft

    add = q('#' + prefix + '-add')
    heights = q(f'[data-part="{height_part}"]')
    reaches = q(f'[data-part="{reach_part}"]')
    add.click()
    heights.first.fill('9')
    add.click()
    priced()
    heights.last.fill('32')
    blocked('высоту', '32')
    heights.last.fill('21')
    priced()
    reaches.last.fill('18')
    blocked('Multitel MX 210', '18')
    reaches.last.fill('9,8')
    priced()
    reaches.last.fill('9.81')
    blocked('отступ', '9.81')
    size.select_option('28 м')
    priced()
    reaches.last.fill('18,9')
    blocked('PALFINGER P 280 CK', '18,9')
    size.select_option('32 м')
    reaches.last.fill('24,7')
    priced()
    q('#f-platform-load').evaluate("el => el.closest('details').open = true")
    q('#f-platform-load').fill('280')
    blocked('Multitel MJ 320', '24,7')
    reaches.last.fill('23')
    priced()
    reaches.last.fill('')
    heights.last.fill('19')
    size.select_option('18 м')
    blocked('высоту', '19')
    q('.' + prefix + '-remove').last.click()
    assert not q('#order-copy-text').input_value() and heights.count() == 1
    priced()
    assert title not in page.evaluate('window.draft')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (390, 1366):
            page = browser.new_page(viewport={'width': width, 'height': 860}, service_workers='block',
                                    reduced_motion='reduce')
            page.set_default_timeout(5000)
            page.route('**/*', catalog.offline)
            page.add_init_script("""
                Object.defineProperty(navigator, 'clipboard', {value: {writeText: async msg => window.draft = msg}});
            """)
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            check(page, 'zameny-svetilnikov', 'light', 'height', 'offset', 'Зона 2')
            check(page, 'ochistki-krysh-ot-snega', 'winter', 'высота, м', 'отступ, м', 'Дом 3')
            assert not errors, errors
            page.close()
            print(f'OK: light + winter, {width}px')
        browser.close()


if __name__ == '__main__':
    main()
