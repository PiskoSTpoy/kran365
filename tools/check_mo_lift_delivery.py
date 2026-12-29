"""Проверка подачи автовышки по МО и переноса двух смет в локальную заявку."""
import argparse
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

import check_catalog_order as cat

URL = cat.HOST + '/avtovyshki/moskovskaya-oblast/#order?' + urlencode(
    {'place': 'Ногинск', 'shifts': '2', 'height': '28'})


def compact(text):
    return ''.join(text.split())


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 840}, offline=True,
                            reduced_motion='reduce', service_workers='block')
    page.context.route('**/*', cat.offline)
    page.set_default_timeout(4500)
    errors, methods = [], set()
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('request', lambda req: methods.add(req.method))
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard',
        {value: {writeText: async msg => { window.draft = msg; }}})""")
    q = page.locator

    def draft():
        text = page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert text and text == q('#order-copy-text').input_value(), text
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        return compact(text)

    def no_totals(text):
        assert all(n not in text for n in ('46600', '47100', '50600')), text

    # В каждом сценарии сначала переносим обе суммы, затем меняем только одно поле.
    page.goto(cat.HOST + '/avtovyshki/moskovskaya-oblast/')
    assert not q('#road-stay').is_visible() and not q('#road-trip').is_visible()
    q('#road-place').fill('Подольск')
    q('#road-shifts').fill('2')
    q('#road-out').fill('18')
    q('#road-back').fill('22')
    assert '80 км' in q('#road-daily').inner_text() and q('#road-apply').is_disabled()
    q('#road-mode').select_option('trip')
    assert q('#road-trip').is_visible() and not q('#road-rate').is_visible() and not q('#road-out').is_visible()
    q('#road-trip').fill('3200,50')
    q('#road-stay').fill('1000')
    assert '49001' in compact(q('#road-daily').inner_text())
    assert '46800,50' in compact(q('#road-once').inner_text())
    q('#road-stay').fill('-1')
    assert q('#road-apply').is_disabled()
    q('#road-stay').fill('0')
    q('#f-platform-short').check()
    assert q('#road-apply').is_disabled() and not q('#road-once').inner_text()
    q('#f-platform-short').uncheck()
    q('#f-platform-terrain').select_option(index=1)
    assert q('#road-apply').is_disabled() and not q('#road-daily').inner_text()

    for change in ('class', 'shifts', 'place'):
        page.goto('about:blank')
        page.goto(URL)
        assert q('#f-platform-class').input_value() == '28 м'
        assert q('#f-platform-place').input_value() == 'Ногинск'
        assert q('#f-platform-shifts').input_value() == '2'
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        for key, value in [('out', '18'), ('back', '22'), ('rate', '100'), ('stay', '0')]:
            q('#road-' + key).fill(value)
        assert '46600' in compact(q('#road-once').inner_text())
        q('#road-stay').fill('500')
        assert '47100' in compact(q('#road-once').inner_text())
        assert '50600' in compact(q('#road-daily').inner_text())
        no_totals(draft())
        q('#road-apply').click()
        text = draft()
        assert all(v in text for v in ('Ногинск', '47100', '50600')), text
        if change == 'class':
            q('#f-platform-class').select_option('50 м')
        elif change == 'shifts':
            q('#f-platform-shifts').fill('3')
        else:
            q('#f-platform-place').fill('Клин')
        text = draft()
        no_totals(text)
        if change == 'place':
            assert 'Клин' in text and 'Ногинск' not in text, text
    assert methods == {'GET'} and not errors, (methods, errors)
    page.close()
    print(f'{width}px OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
