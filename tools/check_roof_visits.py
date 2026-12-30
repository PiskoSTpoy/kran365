"""Автономный расчёт выездов при замене чиллера. Без сети и заявок."""
import argparse
import csv
import io
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat
from roof_access import FILE


def check_pauses(q, draft):
    """Два перерыва без сметы. Часы ожидания не становятся платными автоматически."""
    clocks = [q('#rv-' + key) for key in ('ready', 'start', 'finish', 'truck')]
    ready, start, finish, truck = clocks
    apply = q('#rv-apply-time')
    result = q('#rv-pauses')
    saved = q('#f-rv-time')

    def transferred(total):
        assert f'за день — {total} мин' in result.inner_text()
        apply.click()
        text = draft()
        value = saved.input_value()
        assert value and saved.is_visible() and text.count(value) == 1, text
        assert all(clock.input_value() in value for clock in clocks)
        assert result.inner_text() in value
        assert q('#roof-work').input_value() == q('#f-roof-operation').input_value() == 'Замена оборудования'
        assert 'КПП 889' in text and '₽' not in text and not q('#rv-hours').input_value()
        return value

    def cleared():
        assert saved.is_hidden() and not saved.input_value() and not q('#order-copy-text').input_value()
        text = draft()
        assert 'График замены:' not in text and 'КПП 889' in text

    assert apply.is_disabled()
    for clock, value in zip(clocks, ('08:00', '10:00', '14:00', '16:00')):
        clock.fill(value)
    first = transferred(240)
    assert first.count('120 мин') == 2 and 'повторную подачу' in first
    truck.fill('15:15')
    cleared()
    assert '75 мин' in transferred(195)
    finish.fill('')
    assert apply.is_disabled()
    cleared()
    finish.fill('09:59')
    assert apply.is_disabled()
    finish.fill('14:00')
    ready.fill('10:00')
    truck.fill('13:30')
    transferred(0)
    q('#rv-remove-time').click()
    cleared()
    start.fill('10:15')
    transferred(15)
    start.evaluate("el=>el.value='10:30'")
    assert 'График замены:' not in draft() and not saved.input_value()
    transferred(30)
    q('#roof-work').select_option(label='Спуск оборудования')
    cleared()
    transferred(30)
    q('[data-reset-budget]').click()
    cleared()
    assert apply.is_disabled() and all(not clock.input_value() for clock in clocks)


def check(browser, width, shots):
    page = browser.new_page(viewport={'width':width,'height':870}, reduced_motion='reduce',
                            accept_downloads=True, service_workers='block', offline=True)
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.route('**/*', cat.offline)
    page.add_init_script("Object.defineProperty(navigator, 'clipboard', {value:{writeText:async t=>window.draft=t}})")
    page.goto(cat.HOST + '/' + FILE.removesuffix('index.html'))
    q = page.locator
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('x=>x.checked=true')
    q('#f-order-address').fill('КПП 889')

    def draft():
        q('#orderForm').evaluate("f=>{window.draft=null;f.requestSubmit()}")
        txt = page.evaluate('window.draft')
        assert txt and txt == q('#order-copy-text').input_value()
        return txt.replace(chr(160),' ')

    check_pauses(q, draft)
    q('#f-roof-operation').select_option(label='Подъём оборудования')
    q('#rv-task').click()
    assert q('#roof-work').input_value() == q('#f-roof-operation').input_value() == 'Замена оборудования'
    joint = q('[data-joint-shift]')
    joint.check()
    crane = q('[data-joint-panel] select')
    crane.select_option(label='50 т')
    fields = q('#rv-lines input')
    status = q('#rv-result')
    save = q('#rv-save')

    def fill(hours='1,5', hourly='2 000'):
        for k,v in zip(('one', 'extra', 'hours', 'rate', 'both', 'more'), ('3000','0',hours,hourly,'6000','0')):
            q('#rv-'+k).fill(v)

    def empty():
        assert save.is_hidden() and 'дешевле' not in status.inner_text() and 'Сравнение выездов' not in draft()

    empty()
    fill()
    txt = draft()
    assert '57 950 ₽' in txt and '109 900 ₽' in txt and 'дешевле на 51 950 ₽' in txt, txt
    assert '54 950 ₽' in txt and 'КПП 889' in txt,txt
    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
    if shots:
        q('#roof-visits').screenshot(path=str(shots/f'roof-visits-{width}.png'))
    with page.expect_download() as event:
        save.click()
    data = event.value.path().read_text('utf-8-sig')
    assert not any(v in data for v in ['70000000000','КПП 889'])
    table = list(csv.reader(io.StringIO(data),delimiter=';'))
    assert table[9][1:] == ['57950','109900'] and 'kran365-avtokrany.csv' in data,table
    for bad in ['', '-10', '1.231','1 0', '=2+2', '1e6','100000000']:
        q('#rv-rate').fill('2000')
        assert '57 950 ₽' in draft()
        q('#rv-rate').fill(bad)
        assert not q('#order-copy-text').input_value()
        empty()
    fill('1','54950')
    assert 'расходы равны' in draft()
    q('#rv-rate').fill('54 950,01')
    assert 'Два выезда дешевле на 0,01 ₽' in draft()
    q('#rv-hours').fill('0')
    q('#rv-extra').fill('55000')
    assert 'дешевле даже без ожидания' in draft()
    q('#rv-clear').click()
    empty()
    fill()
    q('#f-lift-mass').fill('50001')
    empty()
    q('#f-lift-mass').fill('')
    assert '57 950 ₽' in draft()
    q('#roof-lift').select_option('28')
    q('#roof-lift-shifts').select_option('1')
    assert '57 950 ₽' in draft() and 'Автовышка' in draft()
    q('#roof-lift').select_option('')
    crane.select_option(label='25 т')
    assert not fields.first.input_value()
    empty()
    joint.uncheck()
    for row in q('#steel-budget [data-stage]').all():
        row.locator('select').select_option(label='25 т')
        row.locator('input').fill('1')
    fill()
    assert '29 880 ₽' in draft()
    q('#steel-budget [data-stage] input').first.fill('2')
    empty()
    q('#steel-budget [data-stage] input').first.fill('1')
    fill()
    q('#f-roof-operation').select_option(label='Спуск оборудования')
    empty()
    q('#rv-task').click()
    fill()
    q('[data-reset-budget]').click()
    empty()
    assert '₽' not in draft() and not errors, errors
    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
    page.close()
    print(width,'OK pauses, draft, replacement, threshold, CSV, mass, duration, task, reset', flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=cat.ROOT)
    parser.add_argument('--shots',type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320,390,1280):
            check(browser,width,args.shots)
        browser.close()
