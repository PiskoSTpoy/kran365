"""Проверка переходов к вышке с люлькой и черновика заявки без сети."""
import argparse
from pathlib import Path
from urllib.parse import unquote_plus, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


BASKET = '/avtovyshki/s-lyulkoy/'
SOURCES = ('/avtovyshki/', '/avtovyshki/28-metrov/',
           '/avtovyshki/32-metrov/', '/avtovyshki/50-metrov/')
PRIVATE = 'КПП-BASKET-725'
SIZE = '3 × 0,9 м'


def run(browser, width):
    errors = []
    ctx = browser.new_context(offline=True, service_workers='block', reduced_motion='reduce',
                              viewport={'width': width, 'height': 890})
    ctx.route('**/*', cat.offline)
    ctx.on('request', lambda req: errors.append(req.url) if req.method != 'GET' or
           PRIVATE in unquote_plus(req.url) else None)
    ctx.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async t => window.draft = t}});
        addEventListener('pageshow', () => setTimeout(() => window.basketReady = true, 0));
    """)
    page = ctx.new_page()
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.set_default_timeout(5000)
    q = page.locator
    place, address, shifts, cls = (q('#f-platform-' + field)
                                   for field in ('place', 'address', 'shifts', 'class'))

    def ready():
        page.wait_for_function('window.basketReady === true')
        page.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        assert not errors, errors

    def unpriced():
        assert not q('#f-platform-estimate').input_value(), page.url
        for output in q('#platform-total, #lift-fast-output:visible').all():
            assert '₽' not in output.inner_text(), (page.url, output.inner_text())

    def draft(term):
        page.evaluate("window.draft = null; document.getElementById('orderForm').requestSubmit()")
        page.wait_for_function('Boolean(window.draft)')
        text = page.evaluate('window.draft')
        assert text == q('#order-copy-text').input_value(), text
        assert 'Химки' in text and 'Число смен: ' + term in text, text
        assert PRIVATE not in text and '₽' not in text, text
        unpriced()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, page.url)
        return text

    try:
        for n, source in enumerate(SOURCES, 2):
            term = str(n)
            page.goto(cat.HOST + source)
            ready()
            place.fill('Химки')
            address.fill(PRIVATE)
            shifts.fill(term)
            link = q(f'main a[href^="{BASKET}"]:visible').first
            href = link.evaluate('a => a.href')
            assert urlsplit(href).path == BASKET and PRIVATE not in unquote_plus(href), href
            link.click()
            page.wait_for_url('**' + BASKET + '**')
            ready()
            assert place.input_value() == 'Химки' and shifts.input_value() == term, (source, page.url)
            assert not address.input_value() and PRIVATE not in unquote_plus(page.url), page.url
            unpriced()
            q('#f-phone').fill('70000000000')
            q('#f-consent').check()
            draft(term)
            cls.select_option(label='28 м')
            baseline = draft(term)
            assert '28 м' in baseline, baseline
            size, turn = q('#f-basket-size'), q('#f-basket-turn')
            for field in (size, turn):
                field.evaluate("el => {for (let p = el.parentElement; p; p = p.parentElement) "
                               "if (p.tagName === 'DETAILS') p.open = true;}")
            assert not size.input_value() and not turn.is_checked()
            size.fill(SIZE)
            sized = draft(term)
            assert SIZE in sized, sized
            turn.check()
            rotated = draft(term)
            # Текст услуги может и сам упоминать поворот. Проверяем вклад именно флажка.
            assert SIZE in rotated and rotated.casefold().count('поворот') > sized.casefold().count('поворот'), rotated
            turn.uncheck()
            assert draft(term) == sized
            size.fill('')
            assert draft(term) == baseline
            assert not errors, errors
        print(width, 'OK: 4 входа, город и срок, 28 м по запросу, размеры и поворот люльки')
    finally:
        ctx.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            run(browser, width)
        browser.close()
