"""Offline test for short lift rental and shift comparison."""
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

    path = '/avtovyshki/na-chas/'
    def visit(url):
        p.goto(cat.HOST + url)
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')

    def index():
        return q('#f-platform-duration').evaluate('e=>e.selectedIndex')

    visit(path)
    assert q('#f-platform-short').is_checked() and q('#f-short-compare').is_checked() and index() == 1
    assert '1 час' in draft()
    visit('/avtovyshki/')
    q('#f-platform-place').fill('Химки')
    q('#f-platform-address').fill('Проверка')
    href = q('a[href^="/avtovyshki/na-chas/"]').first.get_attribute('href')
    assert 'place=' in href and 'address=' not in href
    visit(href)
    assert q('#f-platform-place').input_value() == 'Химки' and index() == 1
    assert not q('#f-platform-address').input_value()
    q('#f-platform-address').fill('КПП 2')
    apply = q('#hour-apply')
    start, end = q('#hour-start'), q('#hour-end')
    detail = q('#f-hour-window')
    assert apply.is_disabled()
    start.fill('09:00')
    end.fill('08:00')
    assert apply.is_disabled()
    end.fill('12:30')
    q('#hour-break').fill('210')
    assert apply.is_disabled()
    q('#hour-break').fill('30')
    q('#hour-minimum').fill('4.5')
    result = q('#hour-result').inner_text()
    assert 'Работа 3 ч.' in result and 'к оплате 4 ч 30 мин' in result, result
    apply.click()
    assert index() == 0 and detail.is_visible()
    text = draft()
    assert all(x in text for x in ['Химки','КПП 2','09:00–12:30','Перерыв 30 мин','Работа 3 ч']), text
    assert '4 ч 30 мин' not in text and '21 300' not in text, text
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    end.fill('12:00')
    assert not detail.input_value()
    apply.click()
    assert index() == 3 and '09:00–12:00' in draft()
    q('#f-platform-duration').select_option(index=2)
    assert not detail.input_value() and '09:00' not in draft()
    visit(path+'#order?hours=2')
    assert index() == 2 and q('#f-short-compare').is_checked()
    visit(path+'#order?shifts=2')
    assert not q('#f-platform-short').is_checked() and q('#f-platform-shifts').input_value() == '2'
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
