"""Регрессия расчётов по стреле, монтажу и передачи города. Сеть отключена."""
import argparse
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
import check_catalog_order as catalog
import build_pages


def test(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 844})
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.route('**/*', catalog.offline)
    page.add_init_script("""
      Object.defineProperty(navigator, 'clipboard', {value: {writeText: async s => window.draft=s}});
      window.stats = [];
      window.ym = (...args) => window.stats.push(JSON.stringify(args));
    """)
    q = page.locator

    def visit(path):
        page.goto(catalog.HOST + path)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), (width, path)
        assert '<a href=' not in q('body').inner_text(), path

    def contact():
        q('#f-phone').fill('70000000000')
        q('#f-order-address').fill('Адрес 222')
        q('#f-order-window').fill('7 января, в 12')
        q('#f-consent').evaluate('e=>e.checked=true')

    def draft():
        page.evaluate('window.draft=null')
        q('#orderForm button[type=submit]').evaluate('e=>e.click()')
        text = page.evaluate('window.draft').replace('\xa0', ' ')
        assert text.count('Адрес 222') == text.count('7 января, в 12') == 1
        stats = page.evaluate("window.stats.filter(s=>s.includes('Аренда техники')).join()")
        assert 'Автокран' in stats and 'Адрес 222' not in stats and '70000000000' not in stats
        return text

    rates = dict(build_pages.AVTOKRAN)
    for m in (60, 70):
        visit(f'/avtokrany/strela-{m}-metrov/')
        contact()
        select = q('#f-crane-model')
        days = q('#f-boom-days')
        need = q('#f-boom-dimension')
        days.select_option(label='2')
        assert '₽' not in draft()
        rows = build_pages.STRELA_DATA[m]['model_examples']
        for (cell, *_), tonnes in zip(rows, build_pages.BOOM_MODEL_CLASSES[m], strict=True):
            name = build_pages.tonnage_model_name(cell)
            q(f'a[data-request-model="{name}"]').first.evaluate('e=>e.click()')
            assert select.input_value() == name
            msg = draft()
            assert 'Число смен: 2' in msg and name in msg
            if rates.get(tonnes):
                total = build_pages.money(rates[tonnes] * 2, estimate=True)
                assert total in msg, (name, total, msg)
            else:
                assert '₽' not in msg, (name, msg)
        select.select_option(label='Grove GMK5250L-1' if m == 70 else 'Grove GMK4100L-2')
        for label in ['Высота крюка', 'Горизонтальный рабочий вылет', 'Нужен подбор по схеме']:
            need.select_option(label=label)
            assert '₽' not in draft() and '₽' not in q('#boom-shift-price').inner_text()
        need.select_option(label='Длина основной стрелы')
        assert '₽' in draft()
        days.select_option(label='Более 10')
        assert '₽' not in draft()
        days.select_option(label='3')
        select.select_option(index=len(rows)+1)
        msg = draft()
        assert 'Сравнить подходящие' in msg and ('₽' in msg) == (m == 60)
        if m == 60:
            days.select_option(label='2')
            q('a[data-boom-compare]').click()
            msg = draft()
            for number in (2*rates[90], 2*rates[100], 2*abs(rates[100]-rates[90])):
                assert f"{number:,} ₽".replace(',', ' ') in msg, msg
            assert 'Нужен один кран' in msg
        q('#f-lift-reach').fill('25')
        q('#f-lift-pickup').fill('10')
        q('a[data-boom-need="Горизонтальный рабочий вылет"]').click()
        assert not q('#order-copy-text').input_value()
        msg = draft()
        assert '₽' not in msg and 'в какой точке нужен вылет' in msg, msg
        assert '25' in msg and '10' in msg and q('#boom-warning').is_visible()
        q('#f-lift-reach').fill(str(m)+',0')
        assert 'Уточнение по схеме' not in draft()
        q('#f-lift-height').fill('28')
        q('a[data-boom-need="Высота крюка"]').click()
        assert 'Уточнить высоту крюка' in draft() and '₽' not in draft()
        q('a[data-boom-need="Длина основной стрелы"]').first.click()
        assert 'Уточнение по схеме' not in draft()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    for path in ['/uslugi/montazh-metallokonstrukciy/', '/blog/montazh-metallokonstrukciy-avtokranom/']:
        visit(path)
        contact()
        q('#f-steel-plan').select_option(label='Сравнить два графика')
        assert 'две отдельные подачи' in draft()
        if path.startswith('/uslugi/'):
            for idx, mass in enumerate((32, 50)):
                stage = q('#steel-budget [data-stage]').nth(idx)
                stage.locator('select').select_option(label=f'{mass} т')
                stage.locator('input').fill('1')
            assert build_pages.money(rates[32]+rates[50], estimate=True) in draft()
        else:
            assert q('#dva-grafika-montazha').count() == 1
            assert q('#kran-v-smete').count() == 1
            q('a[href="#f-steel-element"]').click()
            for field, value in [('steel-element', 'К1-777, 6 м, 2 шт.'), ('steel-route', 'Ворота 482, ряд Б'),
                                 ('lift-pickup', '7,25'), ('lift-reach', '12,75'), ('lift-mass', '2,1')]:
                q('#f-' + field).fill(value)
            message = draft()
            for token in ['К1-777, 6 м, 2 шт.', 'Ворота 482, ряд Б', 'Вылет при заборе (м): 7,25',
                          'Вылет при установке (м): 12,75', 'Масса с оснасткой (т): 2,1']:
                assert message.count(token) == 1, (token, message)
            for value in ['К1-777', 'Ворота 482', '7,25', '12,75']:
                assert value not in unquote(page.url) and value not in page.evaluate('window.stats.join()')
            q('#f-lift-pickup').fill('')
            assert not q('#order-copy-text').input_value()
            assert 'Вылет при заборе' not in draft()

    for slug, anchor, name in [('mytishchi', 'magazin-na-pervom-etazhe', 'Мытищи'),
                               ('krasnogorsk', 'vezd-k-fasadu', 'Красногорск'),
                               ('moskovskaya-oblast', 'fasad-vidnoe', 'Видное')]:
        visit('/geo/' + slug + '/')
        link = q('#' + anchor + ' + p + p a[href*="#order?place="]')
        assert unquote(link.get_attribute('href')).endswith('#order?place='+name)
        link.evaluate('e=>e.click()')
        page.wait_for_url('**/#order?place=**')
        assert q('#f-platform-place').input_value() == name
    visit('/geo/pushkino/')
    assert q('#granitsy-parkinga').count() == 1
    assert not errors, errors
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            test(browser, size)
        browser.close()
