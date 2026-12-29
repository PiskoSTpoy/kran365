"""Offline test for competing estimates in hire requests."""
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

    for path in ["/avtokrany/16-tonn/","/avtokrany/","/avtokrany/60-tonn/","/avtokrany/25-tonn/","/avtovyshki/28-metrov/","/avtovyshki/"]:
        p.goto(cat.HOST + path)
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        box = q('#f-other-quote')
        assert box.count()==1 and 'Другая смета' not in draft(), path
        entry = '29419, 8 ч на объекте с подачей'
        box.fill(entry)
        t = draft()
        assert t.count(entry)==1 and 'предложить дешевле' in t, (path,t[:420])
        assert '29419' not in p.url
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'), path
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
