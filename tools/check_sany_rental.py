"""Offline test for SANY 30/55/120 t enquiries and the transfer to the 50 t quote."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def run(browser, width):
    errors = []
    ctx = browser.new_context(service_workers='block', offline=True, reduced_motion='reduce',
                              viewport={'width': width, 'height': 890})
    ctx.route('**/*', cat.offline)
    ctx.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.sany=t}});
      window.print=()=>{window.sheet=document.getElementById('shift-sheet').textContent};""")
    p = ctx.new_page()
    p.on('request', lambda r: errors.append(r.method) if r.method != 'GET' else None)
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_default_timeout(3500)
    q = p.locator

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        p.evaluate('window.sany=null')
        q('#orderForm button[type=submit]').evaluate('e=>e.click()')
        text = p.evaluate('window.sany')
        assert text and text == q('#order-copy-text').input_value()
        return ' '.join(text.split())

    for model, link in [('STC300T5', '#autocrane-estimate'), ('STC550T5', '#sany-stc500t5-opory')]:
        p.goto(cat.HOST + '/avtokrany/marki/sany/')
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        select = q('#f-crane-model')
        select.select_option('SANY STC500T5')
        q('#model-shifts').fill('2')
        q('#f-order-area').fill('Химки')
        q('#f-order-address').fill('Тестовый проезд 2')
        cta = q('#model-plan a[href="/avtokrany/50-tonn/#autocrane-estimate"]')
        assert cta.is_visible() and '103 900' in draft()
        q(f'a[data-request-model="SANY {model}"]').first.click()
        assert select.input_value() == 'SANY ' + model
        assert not cta.is_visible()
        text = draft()
        assert model in text and 'Химки' in text and '₽' not in text and 'STC500T5' not in text, text
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        select.select_option('SANY STC500T5')
        target = '/avtokrany/50-tonn/' + link
        (cta if link == '#autocrane-estimate' else q(f'a[href="{target}"]').first).click()
        p.wait_for_url('**' + target)
        assert q('#f-crane-model').input_value() == 'SANY STC500T5'
        assert q('#kk-shifts').input_value() == '2' and q('#f-order-area').input_value() == 'Химки'
        assert not any(q(s).input_value() for s in ('#f-order-address','#f-phone'))
        assert not p.evaluate("sessionStorage.getItem('crane-card-once')")
        assert '103 900' in q('#kk-price').inner_text().replace('\xa0',' ')
        q('#kk-mode').select_option('flat')
        q('#kk-flat').fill('10000')
        q('#kk-request').click()
        text = draft()
        assert all(x in text for x in ['SANY STC500T5', 'Химки', 'смен: 2', '113 900 ₽']), text
    # No price is published for the STC1200T5. Neither path may reuse an earlier quote.
    for url, previous in [('/avtokrany/marki/sany/', 'SANY STC500T5'),
                          ('/avtokrany/strela-70-metrov/', 'Grove GMK5250L-1')]:
        p.goto(cat.HOST + url)
        q('#f-order-address').fill('Ворота 12')
        q('#f-order-window').fill('10–16')
        q('#f-crane-model').select_option(previous)
        assert '₽' in draft()
        q('[data-request-model="SANY STC1200T5"]').last.click()
        q('#f-assembly-plan').select_option(index=2)
        q('#f-assembly-hours').fill('КПП открыт 08–18')
        text = draft()
        assert all(v in text for v in ('SANY STC1200T5', 'Ворота 12', '10–16', 'КПП открыт 08–18',
                                       'Сравнить завоз противовеса накануне')), text
        assert '₽' not in text and previous not in text, text
        q('#f-assembly-plan').select_option(index=1)
        text = draft()
        assert 'сборку и разборку' in text and 'накануне' not in text, text
        q('#f-assembly-plan').select_option(index=0)
        q('#f-assembly-hours').fill('')
        text = draft()
        assert 'сборку и разборку' not in text and 'КПП открыт' not in text, text
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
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
