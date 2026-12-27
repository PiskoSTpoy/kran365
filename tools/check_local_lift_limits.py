"""Сопоставление расчётов на городских страницах и в карточках вышек. Сеть отключена."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 840}, reduced_motion='reduce',
                            service_workers='block')
    page.set_default_timeout(4000)
    page.route('**/*', cat.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    q = page.locator

    def visit(slug):
        page.goto(cat.HOST + '/geo/' + slug + '/')
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        q('#f-order-address').fill('Ворота 409')

    def draft():
        text = page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert text and text == q('#order-copy-text').input_value(), text
        return text.replace('\xa0', ' ')

    def params(link):
        return parse_qs(urlsplit(link.get_attribute('href')).fragment.split('?', 1)[-1])

    cases = [
        ('pushkino', 21, '9,8 м', '200 кг', '18', '150', 'по вылету'),
        ('shchelkovo', 28, '18.8', '300', '10', '400', 'по нагрузке'),
        ('balashiha', 32, '24,7', '279', '24', '280', 'по вылету'),
    ]
    model = q('#local-lift-class')
    shifts = q('#local-lift-shifts')
    distance, load = q('#f-local-distance'), q('#f-local-load')
    card = q('#local-lift-card')
    service = q('a[href^="/uslugi/avtovyshka-"]').first
    note = q('#local-lift-check')
    for slug, size, good_dist, good_load, bad_dist, bad_load, reason in cases:
        visit(slug)
        q('#local-mode').select_option('lift')
        model.select_option(str(size))
        shifts.select_option('2')
        q('#f-local-height').evaluate("e=>e.closest('details').open=true")
        q('#f-local-height').fill('10')
        city = q('#f-order-area').input_value()
        safe = {'place': [city], 'shifts': ['2']}
        distance.fill(good_dist)
        load.fill(good_load)
        assert note.is_hidden() and params(card) == safe and '₽' in draft()
        url = card.evaluate('e=>e.href')
        distance.fill(bad_dist)
        load.fill(bad_load)
        assert note.is_visible() and reason in note.inner_text()
        assert card.is_hidden() and not card.get_attribute('href')
        assert params(service) == safe, service.get_attribute('href')
        assert not q('#order-copy-text').input_value()
        for selector in ('#local-total', '#local-subtotal'):
            assert '₽' not in q(selector).inner_text()
        text = draft()
        assert '₽' not in text and all(s in text for s in (reason, bad_dist, bad_load, city, 'смен — 2')), text
        shifts.select_option('short')
        assert params(service) == {'place': [city], 'hours': ['0']}
        assert '₽' not in draft()
        shifts.select_option('2')
        q('#local-mode').select_option('both')
        q('#local-crane-class').select_option('25')
        q('#local-crane-shifts').select_option('1')
        assert '23 880 ₽' in draft() and q('#local-crane-card').is_visible()
        assert '₽' not in q('#local-subtotal').inner_text()
        q('#local-mode').select_option('lift')
        load.fill('не знаю')
        assert 'килограммах' in note.inner_text() and '₽' not in draft()
        distance.fill(good_dist)
        load.fill(good_load)
        assert note.is_hidden() and '₽' in draft()
        assert params(service) == dict(safe, height=[str(size)])
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.goto(url)
        for field, value in [('height', '10'), ('offset', good_dist), ('load', good_load),
                             ('offset', bad_dist), ('load', bad_load)]:
            loc = q('#f-platform-' + field)
            loc.evaluate("e=>{if(e.closest('details'))e.closest('details').open=true}")
            loc.fill(value)
            if value == good_load:
                assert '₽' in q('#platform-total').inner_text()
        assert '₽' not in q('#platform-total').inner_text()
    visit('reutov')
    q('#rt-apply').click()
    shifts.select_option('2')
    assert '39 800' in draft()
    distance.fill('18')
    assert 'отложено' in draft() and '₽' not in draft()
    distance.fill('9,8')
    load.fill('201')
    assert 'отложено' in draft() and '₽' not in draft()
    load.fill('200')
    assert '39 800' in draft() and '42 600' in draft()
    assert not errors, errors
    page.close()
    print(width, 'local lift limits, transfers, draft, dual orders, Reutov and card parity OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (390, 1280):
            check(browser, width)
        browser.close()
