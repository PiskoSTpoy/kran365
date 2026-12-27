"""Локальная проверка заявок в Пушкино и Щёлково. Буфер обмена и сеть подменены."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


def check(browser, width):
    p = browser.new_page(viewport={'width': width, 'height': 840},
                         reduced_motion='reduce', service_workers='block')
    p.route('**/*', catalog.offline)
    p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>window.draft=text}})")
    p.set_default_timeout(4500)
    errors, calls = [], set()
    p.on('pageerror', lambda error: errors.append(str(error)))
    p.on('request', lambda req: calls.add(req.method))
    q = p.locator

    def visit(city):
        p.goto(catalog.HOST + '/geo/' + city + '/')
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()

    def draft():
        p.evaluate('window.draft=null')
        q('#orderForm').evaluate('form=>form.requestSubmit()')
        result = p.evaluate('window.draft')
        assert result and result == q('#order-copy-text').input_value(), result
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        return ' '.join(result.split())

    visit('pushkino')
    mode = q('#local-mode')
    crane = q('#local-crane-class')
    drive = q('#f-drive')
    q('a[data-local-offroad]').click()
    assert mode.input_value() == 'crane' and crane.input_value() == '25'
    assert drive.is_visible() and '6×6' in drive.input_value()
    assert q('#local-crane-card').is_hidden() and '₽' not in q('#local-subtotal').inner_text()
    text = draft()
    assert 'Пушкино' in text and '6×6' in text and '₽' not in text, text
    crane.select_option('32')
    assert drive.is_hidden() and not drive.input_value() and not q('#order-copy-text').input_value()
    assert '6×6' not in draft()
    crane.select_option('25')
    assert drive.is_visible() and not drive.input_value()
    assert '23 880 ₽' in draft()
    drive.select_option(index=1)
    mode.select_option('lift')
    assert drive.is_hidden() and '6×6' not in draft()

    visit('shchelkovo')
    p.get_by_role('link', name='Указать число опор и светильников для вышки 18 м').click()
    assert mode.input_value() == 'lift' and q('#local-lift-class').input_value() == '18'
    q('#sh-poles').fill('4')
    q('#sh-lamps').fill('8')
    q('#sh-team').select_option(index=1)
    text = draft()
    assert all(s in text for s in ('Щёлково', '19 110 ₽', 'Опор освещения: 4',
                                    'Светильников к замене: 8', 'Свои электрики')), text
    q('#sh-team').select_option(index=2)
    assert not q('#order-copy-text').input_value()
    text = draft()
    assert 'цену работ электриков отдельно' in text and 'Свои электрики' not in text, text
    mode.select_option('crane')
    assert q('#sh-team').is_hidden()
    text = draft()
    assert not any(s in text for s in ('Опор освещения', 'Светильников к замене', 'электриков')), text
    mode.select_option('both')
    assert 'Светильников к замене: 8' in draft()
    assert not errors and calls == {'GET'}, (errors, calls)
    p.close()
    print(width, 'Pushkino 6x6 and Shchelkovo lighting OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
