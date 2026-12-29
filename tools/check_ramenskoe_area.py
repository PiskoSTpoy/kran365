"""Расчёт обшивки в Раменском и перенос в местную заявку. Chromium без сети."""
import argparse
from pathlib import Path
import re

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def check(browser, width):
    mobile = width < 700
    ctx = browser.new_context(viewport={'width': width, 'height': 844},
                              is_mobile=mobile, has_touch=mobile, reduced_motion='reduce',
                              service_workers='block', offline=True, accept_downloads=False)
    ctx.route('**/*', cat.offline)
    errors = []
    ctx.on('request', lambda r: errors.append(r.method) if r.method != 'GET' else None)
    ctx.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async s => window.draft = s}});
    """)
    page = ctx.new_page()
    page.set_default_timeout(5500)
    page.on('pageerror', lambda e: errors.append(str(e)))
    q = page.locator
    area, free, busy = (q('#ram-' + key) for key in ('area', 'free', 'busy'))
    mode, lift, days, crane, crane_days = (q('#local-' + key) for key in
        ('mode', 'lift-class', 'lift-shifts', 'crane-class', 'crane-shifts'))
    town = q('#f-order-area')

    def layout():
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width

    def start():
        page.goto(cat.HOST + '/geo/ramenskoe/')
        for field in (area, free, busy):
            assert field.input_value() == ''
        assert town.input_value() == 'Раменское'
        results(None, None)

    def results(first, second):
        for key, shifts in (('free', first), ('busy', second)):
            output = q('#ram-' + key + '-result')
            button = q('#ram-' + key + '-use')
            assert output.count() == button.count() == 1, (width, key)
            text = ' '.join(output.inner_text().split())
            if shifts is None:
                assert button.is_hidden() and '₽' not in text, (width, key, text)
            else:
                assert output.is_visible() and button.is_visible() and button.is_enabled(), (width, key, text)
                assert f'{21300 * shifts:,} ₽'.replace(',', ' ') in text, (width, key, text)
                assert re.search(rf'\b{shifts}\s+смен|смен\w*\s*[:—–-]?\s*{shifts}\b', text, re.I), text
        layout()

    def fill(surface, unblocked, blocked):
        area.fill(surface)
        free.fill(unblocked)
        busy.fill(blocked)

    def use(key):
        previous_town = town.input_value()
        button = q('#ram-' + key + '-use')
        button.tap() if mobile else button.click()
        assert town.input_value() == previous_town
        assert lift.input_value() == '28'
        assert days.input_value() == ('3' if key == 'busy' else '2')
        layout()

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('el => el.checked = true')
        page.evaluate("window.draft = ''; document.getElementById('orderForm').requestSubmit()")
        page.wait_for_function('Boolean(window.draft)')
        text = page.evaluate('window.draft')
        assert text == q('#order-copy-text').input_value()
        assert town.input_value() in text and '28 м' in text, text
        layout()
        return ' '.join(text.split())

    try:
        start()
        fill('300', '150', '100')
        results(2, 3)
        area.fill('301')
        results(3, 4)
        # При отбрасывании десятых для занятого въезда получилось бы три смены.
        fill('300,5', '150,3', '100,1')
        results(2, 4)
        area.fill('')
        results(None, None)
        fill('6100', '150', '100')
        results(41, None)
        area.fill('9001')
        results(None, None)

        fill('300', '150', '100')
        results(2, 3)
        use('busy')
        assert mode.input_value() == 'lift'
        text = draft()
        assert '300 м²' in text and '100 м²' in text and '63 900 ₽' in text, text
        days.select_option('2')
        text = draft()
        assert '300 м²' not in text and '100 м²' not in text and '42 600 ₽' in text, text

        page.goto('about:blank')
        start()
        mode.select_option('crane')
        crane.select_option('32')
        crane_days.select_option('4')
        fill('300', '150', '100')
        use('free')
        assert mode.input_value() == 'both'
        assert crane.input_value() == '32' and crane_days.input_value() == '4'
        text = draft()
        assert '32 т' in text and '300 м²' in text and '150 м²' in text, text
        print(width, 'OK: area, rounding, limits, both estimates, draft reset and retained crane')
    finally:
        ctx.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(chromium, size)
        chromium.close()
