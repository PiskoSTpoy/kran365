"""Проверить расчёт 18/21 м и передачу размеров для 18 и 50 м без отправки заявки."""
from argparse import ArgumentParser
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def check(browser, width, shots):
    ctx = browser.new_context(service_workers='block', offline=True, reduced_motion='reduce',
                              viewport={'width': width, 'height': 880})
    ctx.route('**/*', cat.offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: errors.append(r.url) if r.method != 'GET' else None)
    page.set_default_timeout(5000)
    q = page.locator

    def draft():
        page.evaluate("window.draft=null;document.querySelector('#orderForm').requestSubmit()")
        page.wait_for_function('!!window.draft')
        txt = page.evaluate('window.draft')
        assert q('#order-copy-text').input_value() == txt
        return ' '.join(txt.split())

    for h in (18, 50):
        page.goto(f'{cat.HOST}/avtovyshki/{h}-metrov/')
        page.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        table = q(f'#opory-{h} ~ .ptable-wrap').first
        table.scroll_into_view_if_needed()
        if shots:
            table.screenshot(path=str(shots / f'platform{h}-{width}.png'))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        q('#f-platform-shifts').fill('2')
        if h == 18:
            q('[data-pair-request="18-21"]').click()
            msg = draft()
            assert all(x in msg for x in ('38 220', '39 800', '1 580', 'перестановки')), msg
        else:
            assert '₽' not in draft()
        q('[data-lift-need="footprint"]').click()
        gate, pads = q('#f-platform-gate'), q('#f-platform-pads')
        assert q('#f-footprint').is_checked() and gate.is_visible() and pads.is_visible()
        assert not q('#f-platform-compact').is_checked()
        gate.fill('Арка 3,7 × 4,1')
        pads.fill('Проезд у стены 7 × 11')
        msg = draft()
        assert all(x in msg for x in ('Арка 3,7', 'Проезд у стены', 'Проверить габариты')), msg
        assert '₽' not in msg and not q('#f-platform-estimate').input_value(), msg
        assert not any('Арка' in unquote(x) or 'Проезд' in unquote(x)
                       for x in page.locator('a[href]').evaluate_all('links=>links.map(x=>x.href)'))
        q('#f-footprint').uncheck()
        assert not gate.is_visible() and not pads.is_visible()
        msg = draft()
        assert 'Арка 3,7' not in msg and 'Проезд у стены' not in msg
        assert ('1 580' in msg if h == 18 else '₽' not in msg), msg
        assert not errors, errors
    ctx.close()
    print(width, 'OK')


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for w in (320, 390, 1280):
            check(chromium, w, args.shots)
        chromium.close()
