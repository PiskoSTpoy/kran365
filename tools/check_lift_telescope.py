"""Offline test for telescopic lift estimates and enquiry routing."""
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

    path = '/avtovyshki/teleskopicheskaya/'
    def open_page(url):
        p.goto(cat.HOST + url)
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')

    for page in ['/avtovyshki/', '/avtovyshki/28-metrov/', '/avtovyshki/22-metra/']:
        open_page(page)
        q('#f-platform-place').fill('Химки')
        q('#f-platform-address').fill('Ворота 3')
        q('#f-platform-shifts').fill('3')
        q(f'main a[href^="{path}"]').first.click()
        p.wait_for_url('**' + path + '**')
        assert q('#f-platform-place').input_value() == 'Химки' and q('#f-platform-shifts').input_value() == '3', p.url
        assert not q('#f-platform-address').input_value()
        assert q('#f-platform-boom').input_value() == 'Телескопическая', p.url
        assert not q('#f-platform-estimate').input_value()
        assert '₽' not in q('#platform-total').inner_text()
        text = draft()
        assert 'Телескопическая' in text and '₽' not in text, text
    open_page(path)
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    q('#f-platform-class').select_option(label='28 м')
    q('#f-platform-boom').select_option(index=0)
    q('a[data-lift-need="scope"]').first.click()
    text = draft()
    assert 'Телескопическая' in text and '₽' not in text, text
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
