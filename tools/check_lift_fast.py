"""Мобильный расчёт на первом экране. Все обращения перехватываются локально."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat
from build_pages import VYSHKI


def check(browser, width, screen, shots):
    page = browser.new_page(viewport={'width': width, 'height': screen}, reduced_motion='reduce')
    page.route('**/*', cat.offline)
    page.set_default_timeout(4800)
    errors, calls = [], set()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: calls.add(r.method))
    page.add_init_script("Object.defineProperty(navigator, 'clipboard', {value:{writeText:async s=>window.draft=s}})")
    q = page.locator
    cls, term = q('#lift-fast-class'), q('#lift-fast-period')
    result = q('#lift-fast-output')
    cta = q('.lift-panel .btn--primary')

    def digits(field):
        return ''.join(field.text_content().split())

    def copy():
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('el=>el.checked=true')
        return page.evaluate("""() => {
          window.draft='';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""").replace(chr(160), ' ')

    for n, rate in [(None, 0), *VYSHKI]:
        page.goto(cat.HOST + ('/avtovyshki/' if n is None else f'/avtovyshki/{n}-metrov/'))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert cta.evaluate("""a=>{
          const r=a.getBoundingClientRect();
          return r.top>0 && r.bottom<innerHeight && [r.top+6,r.bottom-6].every(y=>a.contains(document.elementFromPoint(r.x+r.width/2,y)));
        }"""), (width, n, cta.bounding_box())
        key = q('.lift-panel-top a').get_attribute('href')
        assert q(key).count()==1, key
        if shots and n is None:
            page.screenshot(path=str(shots / f'lift-catalog-{width}.png'))
        if n:
            assert cls.evaluate('el=>el.selectedOptions[0].textContent') == f'{n} м'
        if rate:
            assert str(rate) in digits(result)
        elif n:
            assert '₽' not in digits(result)
        else:
            cls.select_option(label='28 м')
            n, rate = 28, dict(VYSHKI)[28]
        term.select_option('3')
        assert q('#f-platform-shifts').input_value()=='3'
        assert q('#f-platform-class').input_value()==f'{n} м'
        expected = f'{3*rate:,} ₽'.replace(',',' ') if rate else ''
        if rate:
            assert str(rate*3) in digits(result)
        if n == 28:
            assert 'от ' not in result.inner_text() and '8 ч' in result.inner_text()
        cta.click()
        msg = copy()
        assert f'{n} м' in msg and 'Число смен: 3' in msg
        assert expected in msg if rate else '₽' not in msg
        term.select_option('h3')
        assert '₽' not in digits(result)
        assert not q('#order-copy-text').input_value()
        msg = copy()
        assert '3 часа' in msg and '₽' not in msg and 'Число смен:' not in msg
        term.select_option('2')
        cls.select_option(label='20 м по ТЗ')
        assert '₽' not in digits(result) and '₽' not in copy()
        cls.select_option(label='21 м')
        assert '39800' in digits(result)
        q('#f-platform-terrain').select_option(index=1)
        assert '₽' not in digits(result)
        q('#f-platform-terrain').select_option(index=0)
        q('#f-platform-shifts').fill('11')
        assert term.input_value()=='11' and '218900' in digits(result)
        q('#f-platform-shifts').fill('0')
        assert '₽' not in digits(result)
        q('#f-platform-shifts').fill('1')
        assert '19900' in digits(result)
        q('#f-platform-class').select_option(label='Нужен подбор')
        assert '₽' not in digits(result)
    page.goto(cat.HOST + '/avtovyshki/28-metrov/#order?place=Истра&shifts=3&compact=1')
    assert term.input_value()=='3' and '₽' not in digits(result)
    assert 'Истра' in copy() and '₽' not in copy()
    assert not errors and calls=={'GET'}, (errors, calls)
    print(width, '8 pages, main CTA, price, inquiry, hourly, draft, incoming place OK')
    page.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in [(320,568), (360,740), (1280,800)]:
            check(browser, *size, args.shots)
        browser.close()
