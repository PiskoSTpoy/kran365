"""Автовышки 24 и 25 м по заданию. Только локальные файлы и имитация копирования."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from check_lift_links import SERVICES


def check(browser, width):
    touch = width < 700
    page = browser.new_page(viewport={'width': width, 'height': 850}, reduced_motion='reduce',
                            is_mobile=touch, has_touch=touch, service_workers='block')
    page.context.route('**/*', catalog.offline)
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard',
        {value:{writeText:async msg=>window.draft=msg}});""")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: errors.append(r.url) if r.method != 'GET' or '82817' in unquote(r.url) else None)
    page.set_default_timeout(7500)
    q = page.locator
    field = q('#f-platform-class')

    def choose(need):
        el = q(f'#avtovyshka-24-25-m [data-lift-need="{need}"]')
        el.tap() if touch else el.click()

    def draft(mode, size, hours):
        assert q('#f-platform-place').input_value() == 'Химки'
        assert q('#f-platform-short').is_checked() == hours
        if hours:
            assert q('#f-platform-duration').evaluate('e=>e.selectedIndex') == 3
        else:
            assert q('#f-platform-shifts').input_value() == '2'
        assert not q('#f-platform-estimate').input_value() and '₽' not in q('#platform-total').inner_text()
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        msg = page.evaluate("""() => {
            window.draft='';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert msg and msg == q('#order-copy-text').input_value() and '₽' not in msg, msg
        assert 'Место подачи: Химки' in msg and ('3 часа' if hours else 'Число смен: 2') in msg, msg
        if mode in ('exact', 'min'):
            label = ('Именно' if mode == 'exact' else 'От') + f' {size} м по ТЗ'
            assert label in msg and label in field.input_value(), msg
        else:
            assert 'по ТЗ' not in msg and field.evaluate('e=>e.selectedIndex') == 0, msg
        for key, name in [('point', 'Высота точки работы (м)'), ('floor', 'Высота пола люльки (м)')]:
            lines = [s for s in msg.splitlines() if s.startswith(name)]
            assert lines == ([f'{name}: {size}'] if mode == key else []), msg
        assert not errors and page.evaluate('document.documentElement.scrollWidth <= innerWidth'), errors
        return msg

    for size in (24, 25):
        for idx, mode in enumerate(('exact', 'min', 'point', 'floor')):
            page.goto(catalog.HOST + '/avtovyshki/')
            q('#f-platform-place').fill('Химки')
            q('#f-platform-address').fill('Въезд 82817')
            field.select_option(label='28 м')
            q('#f-platform-shifts').fill('2')
            assert '₽' in q('#f-platform-estimate').input_value()
            hours = mode in ('min', 'floor')
            if hours:
                q('#f-platform-short').check()
                q('#f-platform-duration').select_option(index=3)
            choose(('floor-' if mode != 'floor' else 'point-') + str(49 - size))
            need = f'{mode}-{size}'
            choose(need)
            expected = {'place': ['Химки'], 'hours' if hours else 'shifts': ['3' if hours else '2'],
                        'spec' if mode in ('exact', 'min') else 'need': [need]}
            urls = q('a[href^="/uslugi/avtovyshka-"]').evaluate_all('links => links.map(a=>a.href)')
            assert {urlsplit(url).path for url in urls} == SERVICES
            for url in urls:
                assert parse_qs(urlsplit(url).fragment.removeprefix('order?')) == expected, unquote(url)
            assert '82817' in draft(mode, size, hours)
            if size == 25:
                dest = q('a[href^="/avtovyshki/25-metrov/"]').first.evaluate('a=>a.href')
                assert parse_qs(urlsplit(dest).fragment) == expected, unquote(dest)
                page.goto(dest)
                assert '82817' not in draft(mode, size, hours)
                back = q('a[href^="/avtovyshki/#avtovyshka-24-25-m"]').evaluate('a=>a.href')
                page.goto(back)
                assert '82817' not in draft(mode, size, hours)
            url = next(url for url in urls if urlsplit(url).path == sorted(SERVICES)[(size + idx) % 3])
            page.goto(url)
            assert '82817' not in draft(mode, size, hours)
    page.goto(catalog.HOST + '/uslugi/avtovyshka-dlya-montazha-vyvesok/')
    q('#f-platform-place').fill('Химки')
    q('#f-platform-address').fill('Склад 82817')
    q('#f-platform-class').select_option(label='28 м')
    q('#f-platform-shifts').fill('2')
    link = q('a[href^="/avtovyshki/#avtovyshka-24-25-m"]')
    target = link.evaluate('a=>a.href')
    assert '82817' not in unquote(target) and 'Химки' in unquote(target)
    link.click()
    page.wait_for_url(target)
    page.wait_for_load_state()
    assert q('#avtovyshka-24-25-m').evaluate('e=>e.getBoundingClientRect().top < innerHeight')
    choose('floor-25')
    assert '82817' not in draft('floor',25,False)
    page.goto(catalog.HOST + '/avtovyshki/25-metrov/')
    assert 'Именно 25 м по ТЗ' in field.input_value()
    assert q('#bill25').is_visible()
    result = q('#bill25-result')
    def calc(**terms):
        for name, value in terms.items():
            q('#bill25-' + name).fill(str(value))
        return ''.join(result.inner_text().split())

    assert 'Почасоваяоплатадешевлена3000₽' in calc(time=3, rate=2000, min=4, trip=1000, base=12000, included=7, travel=0)
    assert '₽' not in calc(time=8)
    assert 'Сменадешевлена2500₽' in calc(extra=2500)
    assert 'Стоимостьодинакова' in calc(extra=5000)
    assert '₽' not in calc(rate=-1)
    assert '₽' not in calc(rate=2000,time=2.5)
    assert '₽' in calc(time=3, base=82817)
    q('#f-platform-place').fill('Химки')
    q('#f-platform-shifts').fill('2')
    assert '82817' not in draft('exact', 25, False)
    for mode in ('min','point','floor','exact'):
        q(f'[data-lift-need="{mode}-25"]').click()
        assert '82817' not in draft(mode, 25, False)
    q('#bill25 button[type=reset]').click()
    assert '₽' not in calc() and not q('#bill25-time').input_value()
    assert not errors
    print(width, '25 m hourly vs shift, overtime, reset and draft separation OK')
    print(width, '24 and 25 m, eight choices, shifts and hours, draft, links, no previous rate OK', flush=True)
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1366):
            check(browser, width)
        browser.close()
