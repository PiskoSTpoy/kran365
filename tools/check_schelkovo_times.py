"""Щёлково. Пересечение двух интервалов у ворот. Только локальная копия."""
import argparse
from pathlib import Path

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
    page.goto(cat.HOST + '/geo/shchelkovo/#okna-u-vezda')
    q = page.locator
    fields = q('#sh-times input').all()
    apply = q('#sh-apply')
    result = q('#sh-result')
    selected = q('#sh-selected')

    def set_times(s):
        for f, value in zip(fields, s.split(), strict=True):
            f.fill(value)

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
            page.screenshot(path=str(shots / f'shchelkovo-{name}-{width}.png'))

    assert len(fields) == 4 and apply.is_disabled()
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    q('#local-mode').select_option('both')
    q('#local-crane-class').select_option('32')
    q('#local-lift-class').select_option('18')
    q('#local-lift-shifts').select_option('2')
    q('#f-order-address').fill('Ворота 1717')
    price = q('#local-total').text_content()
    for s in ['10:00 10:00 11:00 12:00', '22:30 01:00 12:00 16:00', '09:30 10:20 21:00 20:00']:
        set_times(s)
        assert apply.is_disabled() and 'позже' in result.inner_text()
    for s, text in [
        ('09:00 10:20 10:20 11:30', 'без перерыва'),
        ('12:00 16:00 09:00 11:50', 'Перерыв — 10 мин'),
        ('00:00 09:30 12:00 16:00', 'Перерыв — 150 мин'),
        ('08:30 12:30 09:30 10:20', '09:30 до 10:20 — 50 мин'),
        ('09:30 10:00 09:30 10:00', '09:30 до 10:00 — 30 мин'),
        ('12:00 16:00 08:40 12:01', '12:00 до 12:01 — 1 мин'),
        ('09:00 11:30 11:00 13:00', '11:00 до 11:30 — 30 мин'),
    ]:
        set_times(s)
        assert text in result.inner_text(), (s, result.inner_text())
        assert not apply.is_disabled() and selected.is_hidden()
    photo('times', '#sh-times')
    apply.click()
    assert selected.is_visible() and q('#local-total').text_content() == price
    assert q('#local-lift-shifts').input_value() == '2'
    msg = draft()
    assert all(word in msg for word in ['Ворота 1717', 'Фура и разгрузка 09:00–11:30', '11:00–13:00', '30 мин'])
    assert not any('11:30' in href or '1717' in href for href in q('a[href]').evaluate_all('a=>a.map(x=>x.href)'))
    photo('applied', '#local-summary')
    fields[0].fill('09:10')
    assert selected.is_hidden() and not q('#order-copy-text').input_value()
    assert 'Общие ворота' not in draft()
    apply.click()
    q('#sh-selected button').click()
    assert selected.is_hidden() and 'Общие ворота' not in draft()
    apply.click()
    q('#local-mode').select_option('lift')
    assert selected.is_hidden() and 'Общие ворота' not in draft()
    apply.click()
    assert q('#local-mode').input_value() == 'both'
    q('#f-order-area').fill('Монино')
    assert selected.is_hidden() and apply.is_disabled() and not fields[0].input_value()
    assert 'Общие ворота' not in draft()
    q('#local-mode').select_option('crane')
    q('[data-order-town="Фрязино"]').click()
    assert q('#f-order-area').input_value() == 'Фрязино'
    assert q('#local-crane-class').input_value() == '25'
    assert q('#local-crane-shifts').input_value() == '1'
    estimate = draft().replace(chr(160), ' ')
    assert all(term in estimate for term in ['Фрязино', 'Автокран 25 т', '23 880']), estimate
    for town in ('Фряново', 'Лосино-Петровский', 'Щёлково'):
        q('.local-near summary').click()
        q(f'[data-local-town="{town}"]').click()
        assert q('#f-order-area').input_value() == town
    q('#smena-u-vorot ~ p a[data-class="28"]').first.click()
    assert q('#local-lift-class').input_value() == '28'
    estimate = draft().replace(chr(160), ' ')
    assert '21 300' in estimate and 'Щёлково' in estimate and 'Фрязино' not in estimate
    assert not errors and methods == {'GET'}, (errors, methods)
    print(width, 'Shchelkovo, intervals, transfer, reset and privacy OK')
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
