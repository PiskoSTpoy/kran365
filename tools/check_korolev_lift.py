"""Две смены в Королёве. Проверка локальной копии, заявки не отправляются."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
from build_pages import VYSHKI


def test(browser, width, shots):
    p = browser.new_page(viewport={'width': width, 'height': 830}, reduced_motion='reduce')
    p.route('**/*', cat.offline)
    errors, calls = [], set()
    p.on('pageerror', lambda exc: errors.append(str(exc)))
    p.on('request', lambda req: calls.add(req.method))
    p.set_default_timeout(4500)
    p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    p.goto(cat.HOST + '/geo/korolev/')
    q = p.locator
    first, night, again = [q('#kl-' + key) for key in ['first', 'night', 'again']]
    output = q('#kl-result')
    plan = q('#kl-plan')
    apply = q('#kl-apply')
    note = q('#kl-applied')
    total = dict(VYSHKI)[28] * 2
    def rub(n):
        return f'{n:,} ₽'.replace(',', ' ')

    def result():
        return output.inner_text().replace(chr(160), ' ')

    def draft():
        return p.evaluate("""()=>{
            window.draft='';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""").replace(chr(160), ' ')

    def check_screen(name, node):
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if shots:
            node.evaluate('e=>window.scrollBy(0,e.getBoundingClientRect().top-90)')
            p.screenshot(path=str(shots/f'korolev-{name}-{width}.png'))

    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    assert '₽' not in result()
    apply.click()
    assert q('#local-lift-class').input_value() == '28' and q('#local-lift-shifts').input_value() == '2'
    text = draft()
    assert 'Сравнить оба варианта' in text and 'Первая подача — уточнить' in text
    first.fill('3 100')
    assert not q('#order-copy-text').input_value() and note.is_hidden()
    night.fill('0')
    assert rub(total + 3100) in result() and 'дешевле' not in result()
    for bad in ('-1', '45.1', '2 00', '1e2'):
        again.fill(bad)
        assert apply.is_disabled() and '₽' not in result()
    again.fill('2700')
    assert 'дешевле на 2 700 ₽' in result()
    night.fill('2700')
    assert 'одинакова' in result()
    night.fill('3129')
    assert 'С повторной подачей дешевле на 429 ₽' in result()
    check_screen('compare', q('#kl-compare'))
    apply.click()
    assert note.is_visible()
    text = draft()
    assert rub(total + 5800) in text and rub(total + 6229) in text and rub(429) in text
    assert not any('3129' in s for s in q('a[href]').evaluate_all('a=>a.map(l=>l.href)'))
    check_screen('order', note)
    plan.select_option(index=1)
    apply.click()
    assert 'Повторная подача' not in draft() and rub(total + 6229) in draft()
    plan.select_option(index=2)
    apply.click()
    assert 'Ночная стоянка' not in draft() and rub(total + 5800) in draft()
    q('#kl-applied button').click()
    assert note.is_hidden() and 'Автовышка между сменами' not in draft()
    for key, value in [('local-lift-class','32'),('local-lift-shifts','1'),('local-mode','crane'),('f-order-area','Мытищи')]:
        first.fill('4500')
        apply.click()
        assert note.is_visible()
        if key == 'f-order-area':
            q('#'+key).fill(value)
        else:
            q('#'+key).select_option(value)
        assert note.is_hidden() and not first.input_value()
        assert 'Автовышка между сменами' not in draft()
    q('#local-mode').select_option('both')
    q('#local-crane-class').select_option('25')
    apply.click()
    assert q('#local-mode').input_value() == 'both' and 'Автокран 25 т' in draft()
    point = q('#f-local-height')
    point.evaluate("e=>e.closest('details').open=true")
    point.fill('30')
    assert note.is_hidden()
    apply.click()
    assert note.is_hidden() and 'Автовышка между сменами' not in draft()
    assert not errors and calls == {'GET'}, (errors, calls)
    print(width,'Korolev: unknown, agreed fees, two plans, changes, draft and privacy OK')
    p.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            test(browser, width, args.shots)
        browser.close()
