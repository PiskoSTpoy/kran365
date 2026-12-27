"""Проверка массы для стрел 60 и 70 м. Chromium, без сети и системного буфера."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
import build_pages


def rub(value):
    return f'{value:,} ₽'.replace(',', ' ')


def test(browser, width):
    context = browser.new_context(offline=True, service_workers='block', reduced_motion='reduce',
                                  viewport={'width': width, 'height': 850})
    errors = []
    context.route('**/*', catalog.offline)
    context.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => window.draft = text}});
    """)
    page = context.new_page()
    page.set_default_timeout(4000)
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda req: errors.append(req.method) if req.method != 'GET' else None)
    q = page.locator
    model = q('#f-crane-model')
    mass = q('#f-lift-mass')
    price = q('#boom-shift-price')
    hidden_price = q('#f-boom-price')
    note = q('#f-boom-mass-warning')
    dimension = q('#f-boom-dimension')
    draft_text = q('#order-copy-text')
    rates = dict(build_pages.AVTOKRAN)

    def draft():
        page.evaluate('window.draft = null')
        q('#orderForm button[type=submit]').evaluate('e => e.click()')
        value = page.evaluate('window.draft')
        assert value and value == draft_text.input_value(), value
        assert 'Число смен: 2' in value
        return value.replace('\xa0', ' ')

    def check(raw, *, reason='', total=0):
        mass.fill(raw)
        assert not draft_text.input_value(), raw
        display = price.inner_text().replace('\xa0', ' ')
        saved = hidden_price.input_value().replace('\xa0', ' ')
        warning = note.input_value()
        assert bool(warning) == bool(reason), (raw, display, warning)
        text = draft()
        if raw:
            unit = 'кг' if raw.lower().endswith('кг') else 'т'
            assert f'Масса с оснасткой ({unit}): ' + raw.replace('\xa0', ' ') in text, text
        if reason:
            assert reason in warning and warning in display and warning in text, (raw, display, text)
            assert 'по запросу' in warning, warning
        else:
            assert 'Проверка массы:' not in text, text
        if total:
            assert all(rub(total) in line for line in (display, saved, text)), (raw, display, saved, text)
        else:
            assert not saved and '₽' not in display + text, (raw, display, saved, text)
        return text

    for metres in (60, 70):
        path = f'/avtokrany/strela-{metres}-metrov/'
        page.goto(catalog.HOST + path)
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        q('#f-boom-days').select_option(label='2')
        dimension.select_option(label='Длина основной стрелы')
        classes = build_pages.BOOM_MODEL_CLASSES[metres]
        rows = build_pages.STRELA_DATA[metres]['model_examples']
        for row, tonnes in zip(rows, classes, strict=True):
            name = build_pages.tonnage_model_name(row[0])
            q(f'a[data-request-model="{name}"]').first.evaluate('a => a.click()')
            assert model.input_value() == name
            total = 2 * (rates.get(tonnes) or 0)
            assert name in check('5,5 т', total=total)
            check(f'{tonnes},01', reason=f'класса {tonnes} т')
            check(f'{tonnes} 001 кг', reason=f'класса {tonnes} т')
            check(f'{tonnes}000,0 кг', total=total)
            check(f'{tonnes}.0', total=total)

        label = 'Grove GMK4100L-2' if metres == 60 else 'Grove GMK5250L-1'
        model.select_option(label=label)
        limit = 100 if metres == 60 else 250
        total = rates[limit] * 2
        for raw in ('0', '0,0 кг', '-1', '12,', '12..5', '1 2', '2 к', '5 т + стропы'):
            check(raw, reason='Уточните массу')
        check('2,5 тонны', total=total)
        check('9.75 т', total=total)
        check('7\u00a0500 КГ', total=total)
        check(str(limit + 1), reason=f'класса {limit} т')
        page.emulate_media(media='print')
        assert '₽' not in q('#orderForm').inner_text() + draft_text.input_value()
        page.emulate_media(media='screen')
        check('300', reason=f'класса {limit} т')
        check('8,5', total=total)
        # Пустое необязательное поле оставляет ориентир, без вывода о пригодности крана.
        check('', total=total)

        if metres == 60:
            q('a[data-boom-compare]').click()
            msg = check('90 000 кг', total=2 * rates[90])
            assert rub(2 * rates[100]) in msg and rub(2 * (rates[100] - rates[90])) in msg
            check('90 000,1 кг', reason='класса 90 т')
            check('100,01 т', reason='классов 90, 100 т')
            check('89.5', total=2 * rates[90])
            # Смена модели при неизменной массе должна обновлять расчёт.
            check('95', reason='класса 90 т')
            model.select_option(label=label)
            assert not draft_text.input_value() and rub(total) in draft()
        else:
            model.select_option(index=len(classes) + 1)
            check('120,1', reason='класса 120 т')
            check('235000 кг', reason='классов 120, 200, 230 т')
            check('251', reason='классов 120, 200, 230, 250 т')
            check('110')
            model.select_option(label=label)
        for kind, field, warning in [
            ('Высота крюка', '#f-lift-height', 'Уточнить высоту крюка'),
            ('Горизонтальный рабочий вылет', '#f-lift-reach', 'в какой точке нужен вылет'),
        ]:
            dimension.select_option(label=kind)
            q(field).fill('25')
            assert warning in check('301', reason=f'класса {limit} т')
            assert warning in check('5,5')
            q(field).fill(str(metres))
            assert warning not in draft()
        dimension.select_option(label='Длина основной стрелы')
        assert rub(total) in draft()
        check('303', reason=f'класса {limit} т')
        q('#orderForm').evaluate('form => form.reset()')
        assert not any(el.input_value() for el in (draft_text, hidden_price, note))
        assert '₽' not in price.inner_text()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors, errors
    context.close()
    print(width, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 1280):
            test(browser, size)
        browser.close()
