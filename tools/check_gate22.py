"""Офлайн-проверка проезда и заявки на автовышку 22 м по ТЗ."""
import argparse
from pathlib import Path
from urllib.parse import unquote_plus

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 850},
                            reduced_motion='reduce', service_workers='block')
    page.context.route('**/*', catalog.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    page.set_default_timeout(4500)
    errors, requests = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.context.on('request', lambda req: requests.append((req.method, req.url)))
    page.goto(catalog.HOST + '/avtovyshki/22-metra/')
    q = page.locator
    fields = [q('#g22-' + name) for name in ('width', 'height', 'mass')]
    result, copy = q('#g22-result'), q('#order-copy-text')
    detail = q('#orderForm #g22-detail')
    exact = 'Именно 22 м по ТЗ, ставка по запросу'

    def check_layout():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width

    def check_private():
        urls = q('a[href]').evaluate_all('links => links.map(a => a.href)')
        urls.extend(url for _, url in requests)
        urls.append(page.url)
        stored = page.evaluate('JSON.stringify([localStorage, sessionStorage])')
        for value in urls + [stored]:
            decoded = unquote_plus(value).replace('.', ',')
            assert all(s not in decoded for s in ('GATE717', '70000000000', '2,87', '3,4', '9,17')), value

    def draft():
        text = page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert text and text == copy.input_value(), text
        assert all(s in text for s in (exact, 'Место подачи: Химки', 'Число смен: 2', 'GATE717')), text
        assert '₽' not in text and 'Расчёт смен:' not in text, text
        assert not q('#f-platform-estimate').input_value() and '₽' not in q('#platform-total').inner_text()
        check_layout()
        check_private()
        return text

    check_layout()
    assert q('#f-platform-class').input_value() == exact
    assert q('#f-platform-class option:checked').get_attribute('data-rate') is None
    assert 'ПСС-131.22Э' in q('#proezd-22 + p').inner_text()
    q('#f-platform-place').fill('Химки')
    q('#f-platform-shifts').fill('2')
    q('#f-platform-address').fill('Въезд GATE717')
    q('#f-phone').fill('70000000000')
    q('#f-consent').check()
    baseline = draft()

    for field, limit in zip(fields, ('2,5', '3,5', '8,4')):
        field.fill(limit)
    assert result.inner_text().count('совпадает') == 3, result.inner_text()
    fields[2].fill('8.6')
    assert 'выше 8,4 т, но ниже 8,7 т' in result.inner_text(), result.inner_text()
    fields[2].fill('8,7')
    assert 'совпадает с 8,7 т' in result.inner_text(), result.inner_text()
    for field, low, warning, high in zip(
        fields, ('2,4', '3,4', '8,3'),
        ('Ширина проезда меньше на 0,1 м', 'Высота проезда меньше на 0,1 м', 'Лимит полной массы ниже'),
        ('2,87', '3,8', '9,17')
    ):
        field.fill(low)
        message = result.inner_text().replace('\xa0', ' ')
        assert warning in message and 'Проезд не подтверждён' in message, message
        field.fill(high)
        assert warning not in result.inner_text(), result.inner_text()

    fields[1].fill('3,4')
    assert 'Высота проезда меньше на 0,1 м' in result.inner_text().replace('\xa0', ' ')
    check_layout()
    assert draft() == baseline
    q('#g22-apply').click()
    assert not copy.input_value()
    assert q('#g22-next a').is_visible()
    text = draft()
    assert all(s in text for s in ('2,87 м', '3,4 м', '9,17 т')), text
    fields[1].fill('3,8')
    assert not copy.input_value() and not detail.input_value()
    assert q('#g22-next').is_hidden()
    assert draft() == baseline
    q('#g22-apply').click()
    updated = draft()
    assert '3,8 м' in updated and '3,4 м' not in updated, updated
    q('#g22-clear').click()
    assert not copy.input_value() and not detail.input_value()
    assert all(not field.input_value() for field in fields)
    assert draft() == baseline
    assert {method for method, _ in requests} == {'GET'} and not errors, (requests, errors)
    page.close()
    print(width, '22 m, gate limits, draft, privacy, reset and layout OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (320, 390, 1280):
            check(chromium, size)
        chromium.close()
