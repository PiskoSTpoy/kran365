"""Проверка переноса высоты рабочей точки и пола люльки в три услуги без сети."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from check_lift_links import SERVICES


def run(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 855},
                            reduced_motion='reduce', service_workers='block')
    page.route('**/*', catalog.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    q = page.locator
    point, floor = q('#f-platform-height'), q('#f-platform-floor')
    shifts, address = q('#f-platform-shifts'), q('#f-platform-address')

    def check_draft(need):
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        text = page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert text and text == q('#order-copy-text').input_value(), (page.url, text)
        lines = text.splitlines()
        label = 'Высота точки работы (м)' if need == 'point-22' else 'Высота пола люльки (м)'
        heights = [s for s in lines if s.startswith(('Высота точки работы', 'Высота пола люльки'))]
        assert heights == [label + ': 22'], text
        assert 'Число смен: 3' in lines and 'Место подачи: Химки' in lines, text
        assert 'Въезд 717' not in text and 'Адрес и въезд:' not in text and '₽' not in text, text

    def check_links(need=None):
        expected = {'place': ['Химки'], 'shifts': ['3']}
        if need:
            expected['need'] = [need]
        urls = q('a[href^="/uslugi/avtovyshka-"]').evaluate_all('links => links.map(a => a.href)')
        assert {urlsplit(url).path for url in urls} == SERVICES, urls
        for url in urls:
            parts = urlsplit(url)
            params = parse_qs(parts.fragment.removeprefix('order?'), keep_blank_values=True)
            assert not parts.query and params == expected, (unquote(url), expected)

    for key, need, field, other in [('point', 'point-22', point, floor),
                                    ('floor-22', 'floor-22', floor, point)]:
        for service in sorted(SERVICES):
            page.goto(catalog.HOST + '/avtovyshki/')
            q('#f-platform-place').fill('Химки')
            address.fill('Въезд 717')
            shifts.fill('3')
            preset = q(f'#avtovyshka-22-m [data-lift-need="{key}"]')
            preset.click()
            assert field.input_value() == '22' and not other.input_value(), key
            assert address.input_value() == 'Въезд 717'
            check_links(need)
            field.fill('23.5')
            check_links()
            preset.click()
            check_links(need)
            q(f'a[href^="{service}"]').first.click()
            page.wait_for_url(catalog.HOST + service + '#*')
            assert field.input_value() == '22' and not other.input_value(), page.url
            assert shifts.input_value() == '3' and not q('#f-platform-short').is_checked(), page.url
            assert q('#f-platform-place').input_value() == 'Химки', page.url
            assert not address.input_value(), page.url
            check_draft(need)

            # Вернуться по ссылке из услуги, без восстановления браузером прежнего состояния.
            back = q('a[href^="/avtovyshki/#place="]')
            assert back.count(), (page.url, 'нет обратной ссылки')
            address.fill('Точный адрес из услуги 271')
            for url in back.evaluate_all('links => links.map(a => a.href)'):
                parts = urlsplit(url)
                assert not parts.query and parse_qs(parts.fragment) == {
                    'place': ['Химки'], 'shifts': ['3'], 'need': [need]
                }, unquote(url)
            back.first.click()
            page.wait_for_url(catalog.HOST + '/avtovyshki/#*')
            assert field.input_value() == '22' and not other.input_value(), page.url
            assert q('#f-platform-class').input_value() == 'Подобрать по задаче'
            assert not address.input_value()
            check_links(need)
            check_draft(need)

    for extra in ('need=point-21', 'need=floor-23.5', 'need=point-22&height=21',
                  'need=floor-22&spec=exact-22'):
        page.goto('about:blank')
        page.goto(catalog.HOST + '/avtovyshki/#' + extra)
        assert not point.input_value() and not floor.input_value(), page.url

    assert not errors, errors
    page.close()
    print(width, '2 height presets x 3 round trips, manual edits, copied drafts and address privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (320, 1280):
            run(chromium, size)
        chromium.close()
