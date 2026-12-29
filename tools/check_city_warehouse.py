"""Offline test for warehouse access, pickup and unloading requests."""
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

    for city in ('reutov','korolev'):
        p.goto(cat.HOST + '/geo/' + city + '/')
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        q('a[data-local-mode=crane][data-term=short]').click()
        assert q('#local-crane-class').input_value() == '25'
        assert q('#local-crane-shifts').input_value() == 'short'
        q('#f-order-address').fill('Склад 34')
        q('#clock-from').fill('09:30')
        q('#clock-until').fill('17:00')
        q('#local-receiver').fill('КПП 15, фура к 15:30')
        q('#f-crane-access').evaluate('e=>e.closest("details").open=true')
        q('#f-crane-access').fill('Арка 4,2 м')
        q('#local-pickup').fill('7,4')
        q('#f-lift-reach').fill('10,8')
        text = draft()
        assert all(x in text for x in ['Склад 34','КПП 15','фура к 15:30','Арка 4,2 м','7 ч 30 мин','7,4','10,8']), text
        assert '₽' not in text and 'сравнить короткий выезд' in text
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if city == 'korolev':
            q('[data-local-mode=crane][data-class=pair]').first.click()
            text = draft()
            assert '25 и 32' in text and 'КПП 15' in text and '7 ч 30 мин' not in text, text
        q('#local-mode').select_option(value='lift')
        text = draft()
        assert 'Склад 34' in text
        for value in ('КПП 15', 'Арка 4,2 м', '7 ч 30 мин', '7,4', '10,8'):
            assert value not in text, text
        links = q('a[href]').evaluate_all('a=>a.map(e=>decodeURI(e.href)).join(" ")')
        assert 'КПП 15' not in links and 'Склад 34' not in links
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
