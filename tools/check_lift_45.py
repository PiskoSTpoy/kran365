"""Offline test for 45 m lift limits and KAMAZ-43118 inquiries."""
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

    path = '/avtovyshki/45-metrov/'
    p.goto(cat.HOST + path)
    p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
    q('#f-platform-place').fill('Химки')
    q('#f-platform-address').fill('КПП 99')
    q('#f-platform-shifts').fill('2')
    assert '74 840' in draft()
    for key, value in [('offset', '30'), ('load', '410'), ('height', '45,1')]:
        el = q('#f-platform-' + key)
        el.evaluate('e=>e.closest("details").open=true')
        el.fill(value)
        text = draft()
        assert 'Horyong SKY450SQ' in text and '₽' not in text, text
        assert not q('#f-platform-estimate').input_value()
        assert '₽' not in q('#platform-total').inner_text()
        el.fill('')
        assert '74 840' in draft()
    q('#f-platform-offset').fill('29,5')
    q('#f-platform-load').fill('400')
    assert 'диаграмме' in q('#platform-total').inner_text()
    link = q('[data-kamaz45]')
    href = link.get_attribute('href')
    assert 'base=43118' in href and 'height=45' in href and 'access=offroad' in href and 'shifts=2' in href, href
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    link.click()
    p.wait_for_url('**/vezdehod/**')
    assert q('#f-road-base').input_value() == 'КАМАЗ-43118 6×6'
    assert q('#f-platform-class').input_value() == '45 м'
    assert not q('#f-platform-address').input_value()
    q('#f-platform-gate').fill('3,95 м, поворот налево')
    text = draft()
    assert all(x in text for x in ['Химки','45 м','КАМАЗ-43118 6×6','Число смен: 2','поворот налево']), text
    assert '₽' not in text and 'КПП 99' not in text, text
    p.goto(cat.HOST + path + '#order?hours=3')
    q('[data-kamaz45]').click()
    p.wait_for_url('**/vezdehod/**')
    msg = draft()
    assert '3 часа' in msg and '₽' not in msg and 'КАМАЗ-43118' in msg, msg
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
