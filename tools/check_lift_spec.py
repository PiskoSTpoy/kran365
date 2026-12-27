"""Проверка классов и высоты автовышки без внешних запросов."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat
from build_pages import VYSHKI


def check(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 850}, reduced_motion='reduce')
    page.set_default_timeout(4800)
    errors, calls = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: calls.append(r.method))
    page.route('**/*', cat.offline)
    page.add_init_script("""
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async msg=>window.draft=msg}});
    """)
    q = page.locator

    def visit(path):
        page.goto(cat.HOST + '/' + path + '/')
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('el=>el.checked=true')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), path

    def shot(name, selector):
        if shots:
            q(selector).first.evaluate("el=>window.scrollBy(0, el.getBoundingClientRect().top - 84)")
            page.screenshot(path=str(shots / f'{name}51-{width}.png'))

    def draft():
        return page.evaluate("""() => {
          window.draft='';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""").replace(chr(160),' ')

    def unpriced(phrase):
        msg = draft()
        assert msg and phrase in msg and '₽' not in msg and 'Расчёт смен:' not in msg, (path,msg)
        assert not q('#f-platform-estimate').input_value()
        assert '₽' not in q('#platform-total').inner_text()

    lifts = ['avtovyshki'] + [f'avtovyshki/{h}-metrov' for h, _ in VYSHKI]
    tasks = ['uslugi/avtovyshka-dlya-' + name for name in
             ['montazha-vyvesok', 'zameny-svetilnikov', 'ochistki-krysh-ot-snega']]
    for path in lifts + tasks:
        visit(path)
        cls = q('#f-platform-class')
        cls.select_option(label='21 м')
        q('#f-platform-shifts').fill('2')
        assert '39 800 ₽' in draft(), path
        point = q('#f-platform-height')
        point.evaluate("e=>e.closest('details').open=true")
        point.fill('22')
        assert not q('#order-copy-text').input_value(), path
        unpriced('Высота точки работы (м): 22')
        assert q('#platform-check').is_visible()
        point.fill('21,5 м')
        unpriced('21,5 м')
        point.fill('20')
        assert '39 800 ₽' in draft()
        q('#f-platform-floor').fill('21')
        unpriced('Высота пола люльки (м): 21')
        q('#f-platform-floor').fill('')
        point.fill('')
        q('#f-platform-boom').select_option(index=1)
        unpriced('Телескопическая')
        q('#f-platform-two').check()
        unpriced('Две вышки одновременно')
        q('#f-platform-two').uncheck()
        q('#f-platform-boom').select_option(index=0)
        assert '39 800 ₽' in draft()
        cls.select_option(label='28 м')
        point.fill('30')
        unpriced('Высота точки работы (м): 30')
        assert q('#platform-check').is_visible()
        cls.select_option(label='30 м по ТЗ')
        unpriced('Именно 30 м по ТЗ')
        assert q('#platform-check').is_hidden()
        point.fill('31')
        unpriced('Именно 30 м по ТЗ')
        assert q('#platform-check').is_visible()
        cls.select_option(label='От 30 м по ТЗ')
        unpriced('От 30 м по ТЗ')
        assert q('#platform-check').is_hidden()
        point.fill('')
        if path in ('avtovyshki','avtovyshki/28-metrov','avtovyshki/32-metrov'):
            if path == 'avtovyshki':
                shot('thirty', '#avtovyshka-30-m')
            q('[data-lift-need="point-30"]').click()
            unpriced('Высота точки работы (м): 30')
            assert cls.input_value() == 'Подобрать по задаче'
            q('[data-lift-need="exact-30"]').click()
            unpriced('Именно 30 м по ТЗ')
            assert point.input_value() == ''
            point.fill('27')
            q('[data-lift-need="min-30"]').click()
            unpriced('От 30 м по ТЗ')
            assert point.input_value() == '27' and 'Число смен: 2' in draft()
            point.fill('')
        cls.select_option(label='От 22 м по ТЗ')
        unpriced('От 22 м по ТЗ')
        if path in ('avtovyshki','avtovyshki/21-metrov','avtovyshki/28-metrov'):
            if path == 'avtovyshki':
                q('.page-hero a[href="#avtovyshka-22-m"]').click()
                for link in q('.lift-spec-links a').all():
                    assert link.evaluate('e=>getComputedStyle(e).color') == 'rgb(255, 255, 255)'
                shot('scope','#avtovyshka-22-m')
                q('#f-platform-place').fill('Подольск')
                q('[data-lift-need="scope"]').click()
                q('[data-lift-need="two"]').click()
                unpriced('Две вышки одновременно')
                msg = draft()
                assert all(word in msg for word in ('Подольск','Телескопическая','От 22 м по ТЗ','Число смен: 2')),msg
                shot('request','.platform-plan')
                q('#f-platform-short').check()
                unpriced('Несколько часов')
                q('#f-platform-short').uncheck()
            if '21-metrov' not in path:
                q('[data-lift-need="exact"]').click()
                unpriced('Именно 22 м по ТЗ')
                assert not point.input_value()
            if '28-metrov' not in path:
                q('[data-lift-need="point"]').click()
                unpriced('Высота точки работы (м): 22')
                assert 'Именно 22 м' not in draft()
    cities = sorted(p.parent.name for p in (cat.ROOT/'geo').glob('*/index.html')
                    if 'local-rental.js?' in p.read_text('utf8'))
    assert len(cities) >= 15, cities
    for slug in cities:
        path = 'geo/'+slug
        visit(path)
        q('#local-mode').select_option('lift')
        q('#local-lift-class').select_option('21')
        q('#local-lift-shifts').select_option('2')
        assert '39 800 ₽' in draft(), (path,draft())
        point = q('#f-local-height')
        point.evaluate("e=>e.closest('details').open=true")
        point.fill('22')
        assert q('#local-lift-check').is_visible()
        msg = draft()
        assert 'нужен подбор по высоте' in msg and '₽' not in msg and '22' in msg, (path, msg)
        q('#local-mode').select_option('both')
        q('#local-crane-class').select_option('25')
        q('#local-crane-shifts').select_option('1')
        msg = draft()
        assert '23 880 ₽' in msg and '39 800' not in msg and '63 680' not in msg, (path,msg)
        point.fill('20')
        assert '63 680 ₽' in draft(),path
    assert set(calls)=={'GET'} and not errors, errors
    print(width, len(lifts), 'catalog pages,', len(tasks), 'services,', len(cities), 'locations OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width, args.shots)
        browser.close()
