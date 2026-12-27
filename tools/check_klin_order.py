"""Въезд на склад в Клину, только локальная копия и перехват копирования."""
import argparse
from pathlib import Path
from urllib.parse import unquote_plus

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def check(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 820}, reduced_motion='reduce')
    page.route('**/*', cat.offline)
    page.set_default_timeout(5000)
    q = page.locator
    calls, errors = set(), []
    page.on('request', lambda r: calls.add(r.method))
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("Object.defineProperty(navigator, 'clipboard', {value:{writeText:async v=>window.draft=v}})")
    page.goto(cat.HOST + '/geo/moskovskaya-oblast/#klin-vorota')
    park = q('#klin-park')
    pair = q('#mo-pair-on')
    area = q('#f-order-area')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    assert q('#klin-entry input.ym-disable-keys').count() == 5
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    def draft():
        text = page.evaluate("""() => {
            window.draft='';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert text, 'Заявка не подготовлена'
        return text.replace(chr(160), ' ')

    park.select_option(label='Клин 1')
    site = {'building':'Склад 881', 'side':'Фасад С', 'gate':'КПП 778', 'ramp':'Выступ 3,7 м', 'slot':'Среда 09–13'}
    for field, value in site.items():
        q('#klin-' + field).fill(value)
    park.select_option(label='Клин 2')
    assert all(not q('#klin-' + key).input_value() for key in site)
    q('#klin-gate').fill('Ворота 672')
    park.select_option(label='Клин 1')
    if shots:
        q('#klin-vorota').evaluate('e=>window.scrollBy(0,e.getBoundingClientRect().top-80)')
        page.screenshot(path=str(shots/f'klin64-{width}.png'))
    q('[data-mo-plan][data-order-area="Клин"]').click()
    assert pair.is_checked() and area.input_value() == 'Клин'
    msg = draft()
    assert all(x in msg for x in [*site.values(), 'Клин 1', 'Автокран 25 т', 'Автовышка 21 м', '43 780 ₽']), msg
    assert 'Ворота 672' not in msg
    assert q('#klin-attached').is_visible()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    pair.uncheck()
    assert 'Склад 881' not in draft() and q('#klin-attached').is_hidden()
    q('#mo-both').click()
    assert q('#klin-attached').is_visible() and 'Склад 881' in draft()
    q('#mo-tonnes').select_option('/avtokrany/32-tonn/')
    q('#mo-days').fill('2')
    q('#mo-metres').select_option('28')
    q('#mo-hourly').check()
    q('#mo-hours').select_option('4')
    q('#mo-when').fill('Утром')
    q('#f-order-address').fill('Дом 472')
    park.select_option(label='Клин 2')
    assert not q('#order-copy-text').input_value()
    q('#klin-add').click()
    msg = draft()
    assert all(x in msg for x in ['Клин 2','Ворота 672','Автокран 32 т, смен: 2','Автовышка 28 м, часов: 4','Утром','Дом 472']),msg
    assert 'Склад 881' not in msg
    urls = [unquote_plus(u) for u in page.evaluate('()=>[location.href,...Array.from(document.links,a=>a.href)]')]
    assert not any(x in u for u in urls for x in [*site.values(),'Ворота 672','Дом 472','70000000000'])
    area.fill('Истра')
    area.blur()
    assert not park.input_value() and not q('#klin-gate').input_value()
    assert 'Ворота 672' not in draft() and 'Клин 2' not in draft()
    park.select_option(label='Клин 1')
    assert not q('#klin-building').input_value()
    park.select_option(label='Другой объект')
    q('#klin-gate').fill('Въезд 633')
    q('#klin-add').click()
    assert area.input_value() == 'Клин' and 'Въезд 633' in draft() and 'Другой объект' in draft()
    q('#klin-attached button').click()
    assert 'Въезд 633' not in draft() and 'Другой объект' not in draft()
    assert calls == {'GET'} and not errors, (calls, errors)
    print(width, 'Klin warehouses, paired order, local privacy, place and term changes OK')
    page.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for screen in (320,390,1280):
            check(browser, screen, args.shots)
        browser.close()
