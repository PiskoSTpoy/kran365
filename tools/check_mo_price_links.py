"""Выбор срока из прайса вышек Московской области. Сеть отключена."""
import argparse
from pathlib import Path
from urllib.parse import unquote

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
import csv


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

    with (cat.ROOT / "kran365-avtovyshki.csv").open(encoding="utf-8-sig") as f:
        prices = {int(row[1].split()[1]): int(row[2] or 0) for row in list(csv.reader(f, delimiter=";"))[1:]}
    region = '/geo/moskovskaya-oblast/'
    assert len(prices) == 7
    for h, rate in prices.items():
        for days in (1, 2):
            visit(region)
            q('#mo-query').fill('Руза')
            q('[data-town="Руза"] [data-mo-pick]').click()
            q('#f-order-address').fill('Въезд 8319')
            assert q('[data-mo-days]').count() == 14
            link = f'[data-mo-size="{h}"][data-mo-days="{days}"]'
            assert unquote(q(link).get_attribute('href')) == f'/avtovyshki/{h}-metrov/#order?place=Руза&shifts={days}'
            shown = ''.join(q(link).text_content().split())
            if h == 28:
                assert rate == 21300 and shown == f'{21300 * days}₽', shown
            else:
                assert shown == (f'от{rate * days}₽' if rate else 'Уточнить'), shown
            follow(link)
            assert q('#f-platform-place').input_value() == 'Руза'
            assert q('#f-platform-class').input_value() == f'{h} м'
            assert q('#f-platform-shifts').input_value() == str(days)
            assert not q('#f-platform-address').input_value()
            msg = draft()
            assert '8319' not in msg and 'Руза' in msg and f'{h} м' in msg, msg
            if rate:
                assert str(rate * days)+'₽' in ''.join(msg.split()), msg
            else:
                assert '₽' not in msg, msg
    visit('/avtovyshki/28-metrov/')
    q('#f-platform-terrain').select_option(index=1)
    q('#f-platform-shifts').fill('4')
    follow('[data-platform-district]')
    q('#mo-query').fill('Руза')
    q('[data-town="Руза"] [data-mo-pick]').click()
    link = '[data-mo-size="21"][data-mo-days="2"]'
    assert '₽' not in q(link).text_content()
    follow(link)
    assert q('#f-platform-shifts').input_value() == '2'
    assert '₽' not in draft()
    assert calls == {'GET'} and not errors, (calls, errors)
    print(width, '14 height and shift combinations, terrain, draft and privacy OK')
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
