"""Offline test for off-road lift calculations and enquiry routing."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def run(browser, width):
    errors = []
    ctx = browser.new_context(service_workers='block', offline=True, reduced_motion='reduce',
                              viewport={'width': width, 'height': 890})
    ctx.route('**/*', cat.offline)
    ctx.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draftText=t}});""")
    p = ctx.new_page()
    p.on('request', lambda r: errors.append(r.method) if r.method != 'GET' else None)
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_default_timeout(3500)
    q = p.locator

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        p.evaluate('window.draftText=null')
        q('#orderForm button[type=submit]').evaluate('e=>e.click()')
        text = p.evaluate('window.draftText')
        assert text and text == q('#order-copy-text').input_value()
        return ' '.join(text.split())

    path = '/avtovyshki/vezdehod/'
    def open_page(url):
        p.goto(cat.HOST + url)
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')

    def go():
        q(f'main a[href^="{path}"]').first.click()
        p.wait_for_url('**' + path + '**')
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        assert q('#f-platform-terrain').input_value().startswith('Нужна автовышка-вездеход')
        assert not q('#f-platform-estimate').input_value()
        assert '₽' not in q('#platform-total').inner_text()

    open_page('/geo/solnechnogorsk/')
    q('a[data-allwheel="lift"]').first.click()
    q('#local-lift-shifts').select_option('2')
    go()
    assert q('#f-platform-place').input_value() == 'Солнечногорск', p.url
    assert q('#f-platform-shifts').input_value() == '2', p.url
    for page in ['/avtovyshki/', '/avtovyshki/45-metrov/']:
        open_page(page)
        q('#f-platform-place').fill('Химки')
        q('#f-platform-address').fill('Ворота 3')
        q('#f-platform-shifts').fill('3')
        go()
        assert q('#f-platform-place').input_value() == 'Химки' and q('#f-platform-shifts').input_value() == '3', p.url
        assert not q('#f-platform-address').input_value()
        text = draft()
        assert 'Нужна автовышка-вездеход' in text and '₽' not in text, text
    assert q('#f-platform-class').input_value() == '45 м'
    open_page(path)
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    fields = [q('#road-' + key) for key in ['edge', 'axis', 'side']]
    apply = q('#road-apply')
    result = q('#road-result')
    assert not apply.is_visible()
    for values, expected in [(('0','0','0'),''), (('10,7','0','0'),'10,7'), (('2','1','4'),'5 м'),
                             (('23','0','0'),'обеих моделей'), (('-1','1','4'),''), (('8','2','6'),'11,66')]:
        for field, value in zip(fields,values):
            field.fill(value)
        assert apply.is_visible() == bool(expected) and expected in result.inner_text(), result.inner_text()
    apply.click()
    assert q('#f-platform-offset').input_value() == '11,66'
    assert q('#f-platform-road-distance').input_value() == '8'
    q('#f-road-base').select_option(label='КАМАЗ-43118 6×6')
    q('#f-platform-soil').fill('Грунт 80 м')
    q('#f-platform-class').select_option(label='28 м')
    q('#f-platform-shifts').fill('2')
    text = draft()
    assert all(x in text for x in ['11,66','КАМАЗ-43118 6×6','Грунт 80 м','Сравнить две сметы','28 м']), text
    assert '₽' not in text and not q('#f-platform-estimate').input_value(), text
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    q('a[data-lift-need="offroad"]').first.click()
    text = draft()
    assert 'Нужна автовышка-вездеход' in text and 'Сравнить две сметы' not in text and '₽' not in text, text
    assert not errors, errors
    ctx.close()
    print(width,'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            run(browser,size)
        browser.close()
