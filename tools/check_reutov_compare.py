"""Реутов. Сравнение двух классов одной вышки. Только локальная копия."""
import argparse
from pathlib import Path
from urllib.parse import unquote

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def check(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 830}, reduced_motion='reduce')
    page.route('**/*', cat.offline)
    errors, methods = [], set()
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda req: methods.add(req.method))
    page.set_default_timeout(4500)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    page.goto(cat.HOST + '/geo/reutov/#kozyrek-21-28')
    q = page.locator
    apply = q('#rt-apply')
    selected = q('#rt-selected')
    mode = q('#local-mode')
    size = q('#local-lift-class')
    shifts = q('#local-lift-shifts')
    point = q('#f-local-height')
    compact = lambda text: ''.join(text.split())

    def draft():
        return page.evaluate("""()=>{
            window.draft='';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")

    def photo(name, selector):
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if shots:
            q(selector).first.evaluate("e=>window.scrollBy(0,e.getBoundingClientRect().top-90)")
            page.screenshot(path=str(shots / f'reutov-{name}-{width}.png'))

    photo('compare', '#kozyrek-21-28')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    q('#f-order-address').fill('Витрина 1717')
    apply.click()
    assert mode.input_value() == 'lift' and not size.input_value() and selected.is_visible()
    assert point.is_visible()
    q('#f-local-distance').fill('6,5')
    q('#f-local-obstacle').fill('Козырёк 1234')
    point.fill('19,5')
    msg = draft()
    assert all(w in msg for w in ['Витрина 1717', 'Козырёк 1234', '6,5', 'Сравните 21 и 28 м']), msg
    assert all(w in compact(msg) for w in ['19900₽', '21300₽', '1400₽'])
    assert not any('1234' in href or '1717' in href for href in q('a[href]').evaluate_all('a=>a.map(x=>x.href)'))
    photo('applied', '#local-lift')
    shifts.select_option('2')
    assert not q('#order-copy-text').input_value()
    assert all(w in compact(draft()) for w in ['39800₽', '42600₽', '2800₽'])
    shifts.select_option('short')
    assert '₽' not in selected.inner_text() and 'Сравните 21 и 28 м' in draft()
    shifts.select_option('1')
    for value in ('22', '38', 'нет'):
        point.fill(value)
        assert 'отложено' in draft() and '₽' not in selected.inner_text()
    point.fill('18')
    assert 'Сравните 21 и 28 м' in draft()
    q('#rt-selected button').click()
    assert selected.is_hidden() and 'Сравните 21 и 28 м' not in draft()
    mode.select_option('both')
    q('#local-crane-class').select_option('32')
    size.select_option('28')
    shifts.select_option('3')
    apply.click()
    assert mode.input_value() == 'both' and q('#local-crane-class').input_value() == '32'
    assert shifts.input_value() == '3' and '4200₽' in compact(draft())
    size.select_option('21')
    assert selected.is_hidden() and 'Сравните 21 и 28 м' not in draft()
    apply.click()
    mode.select_option('crane')
    assert selected.is_hidden() and 'Сравните 21 и 28 м' not in draft()
    apply.click()
    q('#f-order-area').fill('Балашиха')
    assert selected.is_hidden() and 'Сравните 21 и 28 м' not in draft()
    mode.select_option('both')
    q('#local-crane-class').select_option('32')
    timer = q('#rt-send')
    assert timer.is_hidden()
    for name, time in zip('abcd', ('08:00', '11:00', '13:00', '16:00')):
        q('#rt-' + name).fill(time)
    summary = q('#rt-summary')
    assert 'Ровно 8 часов' in summary.inner_text() and '2 ч 0 мин' in summary.inner_text()
    photo('timing', '#rt-timing')
    timer.click()
    assert mode.input_value() == 'both' and q('#local-crane-class').input_value() == '32'
    assert shifts.input_value() == '1' and '08:00–11:00' in draft()
    q('#rt-c').fill('10:00')
    assert timer.is_hidden() and '08:00–11:00' not in draft()
    q('#rt-c').fill('11:00')
    assert timer.is_hidden() and 'нет' in summary.inner_text()
    q('#rt-c').fill('13:00')
    q('#rt-d').fill('16:30')
    assert 'Сверх восьми часов — 0 ч 30 мин' in summary.inner_text()
    timer.click()
    assert not shifts.input_value() and '13:00–16:30' in draft()
    when = q('#local-lift-when')
    when.fill('Свой график')
    q('#rt-d').fill('15:00')
    assert timer.is_hidden() and 'Свой график' in draft()
    when.fill('')
    timer.click()
    assert '13:00–15:00' in draft()
    q('#f-order-area').fill('Реутов')
    assert '13:00–15:00' not in draft()
    mode.select_option('lift')
    size.select_option('28')
    shifts.select_option('2')
    comparison = q('a[href^="/avtovyshki/28-metrov/#smena-28"]').first
    suffix = '?place=Реутов&shifts=2'
    assert unquote(q('#local-lift-card').get_attribute('href')).endswith('#order' + suffix)
    assert unquote(comparison.get_attribute('href')) == '/avtovyshki/28-metrov/#smena-28' + suffix
    q('#f-order-area').fill('Витрина 1717')
    assert comparison.get_attribute('href').endswith('#smena-28?shifts=2')
    q('#f-order-area').fill('Реутов')
    comparison.click()
    page.wait_for_load_state('load')
    assert q('#f-platform-place').input_value() == 'Реутов'
    assert q('#f-platform-shifts').input_value() == '2'
    assert '42600₽' in compact(q('#platform-total').inner_text())
    assert q('#smena-28').evaluate('e=>Math.abs(e.getBoundingClientRect().top)<innerHeight/2')
    page.goto(cat.HOST + '/geo/reutov/#dopusk-v-reutove')
    q('#local-mode').select_option('lift')
    q('#local-lift-shifts').select_option('2')
    plan = q('a[data-lift-plan][href^="/uslugi/avtovyshka-dlya-montazha-vyvesok/"]')
    q('#f-order-area').fill('Королёв')
    assert unquote(plan.get_attribute('href')).endswith('#order?place=Королёв&hours=2&two=1')
    q('#f-order-area').fill('Реутов')
    plan.click()
    page.wait_for_load_state('load')
    assert q('#f-platform-place').input_value() == 'Реутов'
    assert q('#f-platform-two').is_checked() and q('#f-platform-short').is_checked()
    assert q('#f-platform-duration').evaluate('e=>e.selectedIndex') == 2
    assert '₽' not in q('#platform-total').inner_text()
    assert not errors and methods == {'GET'}, (errors, methods)
    print(width, 'Reutov, comparison, terms, height, reset and privacy OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(browser, size, args.shots)
        browser.close()
