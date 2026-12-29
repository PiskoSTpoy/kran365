"""Проверка возврата из справочника МО и перехода от двух машин к вышке. Сеть отключена."""
import argparse
from pathlib import Path
from urllib.parse import unquote

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 840},
                            reduced_motion='reduce', service_workers='block')
    page.route('**/*', cat.offline)
    page.set_default_timeout(4500)
    errors, calls = [], set()
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('request', lambda req: calls.add(req.method))
    page.add_init_script("""Object.defineProperty(navigator,'clipboard',
        {value:{writeText:async msg => window.draft=msg}})""")
    q = page.locator

    def visit(path):
        page.goto(cat.HOST + path)

    def follow(selector):
        link = q(selector).first
        url = link.evaluate('e=>e.href')
        assert '8319' not in unquote(url), url
        link.evaluate('e=>e.click()')
        page.wait_for_url(url)
        page.wait_for_load_state()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), url

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('e=>e.checked=true')
        return page.evaluate("""() => {
            window.draft='';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""").replace(chr(160), ' ')

    def no_price():
        assert not q('#f-platform-estimate').input_value()
        assert '₽' not in q('#platform-total').text_content()
        msg = draft()
        assert '₽' not in msg and '8319' not in msg and 'Истра' in msg, msg
        return msg

    region = '/geo/moskovskaya-oblast/'
    visit('/avtovyshki/28-metrov/')
    q('#f-platform-shifts').fill('3')
    q('#f-platform-address').fill('Въезд 8319')
    q('#f-platform-terrain').select_option(index=1)
    q('#f-platform-compact').check()
    follow('[data-platform-district]')
    q('#mo-query').fill('Истра')
    q('[data-town="Истра"] [data-mo-pick]').click()
    assert '₽' not in q('#mo-height').text_content()
    q('#mo-both').click()
    msg = draft()
    assert 'вездеход' in msg and 'компактная' in msg and '63 900' not in msg, msg
    q('#mo-access').fill('Комментарий 8319')
    follow('#mo-lift')
    assert q('#f-platform-class').input_value() == '28 м'
    assert q('#f-platform-shifts').input_value() == '3'
    assert q('#f-platform-compact').is_checked()
    assert q('#f-platform-terrain').evaluate('e=>e.selectedIndex') == 1
    no_price()

    visit(region)
    q('#f-order-area').fill('Истра')
    q('#mo-both').click()
    q('#mo-metres').select_option('32')
    q('#mo-period').fill('4')
    assert '95 520' in draft()
    q('#mo-period').fill('0')
    assert 'shifts=' not in q('#mo-lift').get_attribute('href')
    q('#mo-period').fill('4')
    follow('#mo-lift')
    assert q('#f-platform-shifts').input_value() == '4'
    assert q('#f-platform-class').input_value() == '32 м'
    assert '95 520' in draft()

    q('#f-platform-terrain').select_option(index=2)
    q('#f-platform-two').check()
    q('#f-platform-boom').select_option(index=2)
    follow('[data-platform-district]')
    q('#mo-pair-on').check()
    assert '95 520' not in draft()
    assert 'две вышки' in draft() and 'коленчатая' in draft()
    q('#mo-hourly').check()
    q('#mo-hours').select_option('4')
    follow('[data-mo-height="21"]')
    assert q('#f-platform-class').input_value() == '21 м'
    assert q('#f-platform-terrain').evaluate('e=>e.selectedIndex') == 2
    assert q('#f-platform-two').is_checked()
    assert q('#f-platform-boom').evaluate('e=>e.selectedIndex') == 2
    assert q('#f-platform-duration').evaluate('e=>e.selectedIndex') == 4
    no_price()

    visit(region + '#okruga?shifts=0&spec=exact-999&compact=0&boom=4&two=2&access=x&place=8319')
    assert q('#mo-lift').get_attribute('href') == '/avtovyshki/'
    for size in (15, 16, 20, 22, 24, 25, 30, 60, 70):
        for mode, word in [('exact', 'Именно'), ('min', 'От')]:
            visit('/avtovyshki/')
            opt = q(f'#f-platform-class [data-spec="{mode}"][data-metres="{size}"]')
            label = f'{word} {size} м по ТЗ'
            q('#f-platform-class').select_option(opt.get_attribute('value'))
            q('#f-platform-place').fill('Истра')
            q('#f-platform-shifts').fill('2')
            follow('[data-platform-district]')
            assert label in q('#mo-height').text_content()
            q('#mo-both').click()
            assert label in draft() and '₽' not in q('#mo-sum').text_content()
            follow('#mo-lift')
            msg = no_price()
            assert label in msg and 'Число смен: 2' in msg, msg

    assert calls == {'GET'} and not errors, (calls, errors)
    print(width, '18 specifications, class and term, compact, terrain, boom, two platforms, privacy OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 1280):
            check(browser, width)
        browser.close()
