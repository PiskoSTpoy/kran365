"""Проверка перехода из каталога на автовышку 24 м и запроса двух смет без сети."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


CARD = '/avtovyshki/24-metra/'
SECTION = '#avtovyshka-24-25-m'
COMPARE = 'Сравнить 24 и 25 м'
PRIVATE = ('82817', '39651')


def check(browser, width):
    touch = width < 700
    page = browser.new_page(viewport={'width': width, 'height': 850}, reduced_motion='reduce',
                            is_mobile=touch, has_touch=touch, service_workers='block')
    page.context.route('**/*', catalog.offline)
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard',
        {value:{writeText:async msg=>window.draft=msg}});""")
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))

    def inspect_request(request):
        if request.method != 'GET' or any(token in unquote(request.url) for token in PRIVATE):
            errors.append(request.url)

    page.on('request', inspect_request)
    page.set_default_timeout(7500)
    q = page.locator
    field = q('#f-platform-class')

    def press(el):
        el.tap() if touch else el.click()

    def draft(hours, compare):
        page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
        }""")
        page.wait_for_function('!!window.draft')
        msg = page.evaluate('window.draft')
        assert msg == q('#order-copy-text').input_value(), msg
        assert msg.count(COMPARE) == int(compare), msg
        assert 'Место подачи: Химки' in msg and ('3 часа' if hours else 'Число смен: 2') in msg, msg
        assert '₽' not in msg and not any(token in msg for token in PRIVATE), msg
        assert not q('#f-platform-estimate').input_value() and '₽' not in q('#platform-total').inner_text()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        assert not errors, errors
        return msg

    for mode in ('exact', 'min', 'point', 'floor'):
        page.goto(catalog.HOST + '/avtovyshki/')
        link = q(f'{SECTION} a[href^="{CARD}"]')
        assert link.count() == 1 and link.is_visible()
        q('#f-platform-place').fill('Химки')
        q('#f-platform-address').fill('Въезд ' + PRIVATE[0])
        q('#f-comment').fill('Объект ' + PRIVATE[1])
        field.select_option(label='28 м')
        q('#f-platform-shifts').fill('2')
        assert '₽' in q('#f-platform-estimate').input_value()
        hours = mode in ('min', 'floor')
        if hours:
            q('#f-platform-short').check()
            q('#f-platform-duration').select_option(index=3)
        # Старую отметку с противоположным смыслом нужно сбросить при выборе 24 м.
        previous = 'point-25' if mode == 'floor' else 'floor-25'
        press(q(f'{SECTION} [data-lift-need="{previous}"]'))
        need = mode + '-24'
        press(q(f'{SECTION} [data-lift-need="{need}"]'))
        assert PRIVATE[0] in q('#f-platform-address').input_value()
        assert PRIVATE[1] in q('#f-comment').input_value()
        target = link.evaluate('a=>a.href')
        url = urlsplit(target)
        expected = {'place': ['Химки'], 'hours' if hours else 'shifts': ['3' if hours else '2'],
                    'spec' if mode in ('exact', 'min') else 'need': [need]}
        assert target.split('#')[0] == catalog.HOST + CARD, target
        params = parse_qs(url.fragment.removeprefix('order?'), keep_blank_values=True, strict_parsing=True)
        assert params == expected, unquote(target)
        assert not any(token in unquote(target) for token in PRIVATE), target
        press(link)
        page.wait_for_url(target)
        page.wait_for_load_state()
        assert q('#f-platform-place').input_value() == 'Химки'
        assert q('#f-platform-short').is_checked() == hours
        if hours:
            assert q('#f-platform-duration').evaluate('el=>el.selectedIndex') == 3
        else:
            assert q('#f-platform-shifts').input_value() == '2'
        assert not q('#f-platform-address').input_value()
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        compare = q('select#f-24-compare')
        assert compare.evaluate('el=>el.selectedIndex') == 0
        msg = draft(hours, False)
        if mode in ('exact', 'min'):
            label = ('Именно' if mode == 'exact' else 'От') + ' 24 м по ТЗ'
            assert label in field.input_value() and label in msg, msg
        else:
            assert field.evaluate('el=>el.selectedIndex') == 0 and 'по ТЗ' not in msg, msg
        for kind, name in [('point', 'Высота точки работы (м)'), ('floor', 'Высота пола люльки (м)')]:
            lines = [s for s in msg.splitlines() if s.startswith(name)]
            assert lines == ([f'{name}: 24'] if mode == kind else []), msg
        compare.select_option(index=1)
        draft(hours, True)
        compare.select_option(index=0)
        draft(hours, False)
    page.close()
    print(width, '24 m: four catalog choices, city, shifts, hours, private fields and comparison OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    raw = (catalog.ROOT / 'avtovyshki/index.html').read_text(encoding='utf8')
    section = raw.split(f'id="{SECTION[1:]}"', 1)[1].split('</section>', 1)[0]
    assert section.count(f'href="{CARD}"') == 1, "Нужна одна прямая ссылка на карточку 24 м"
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1366):
            check(browser, width)
        browser.close()
