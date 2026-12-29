"""Проверка ограничений расчёта и двух вариантов заказа в Одинцове. Только локальные ответы."""
import argparse
from urllib.parse import urlsplit
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def test(browser, width, shots):
    page = browser.new_page(viewport={'width':width,'height':860}, reduced_motion='reduce')
    q = page.locator
    page.set_default_timeout(5000)
    events, errors = [], []
    page.on('request',lambda r:events.append(r.method))
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',cat.offline)
    page.add_init_script("""
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>window.draft=s}});
      window.print=()=>{window.sheet=document.getElementById('shift-sheet').textContent};
    """)

    def visit(path):
        page.goto(cat.HOST+'/'+path+'/')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), path
        q('#f-phone').fill('79000000000')
        q('#f-consent').evaluate("el=>el.checked=true")

    def copy():
        return page.evaluate("""()=>{
          window.draft='';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""").replace(chr(160),' ')

    def shot(name, selector):
        if shots:
            q(selector).first.evaluate("el=>window.scrollBy(0,el.getBoundingClientRect().top-86)")
            page.screenshot(path=str(shots/f'{name}53-{width}.png'))

    visit('geo/odincovo')
    shot('west','#odincovo-50-60')
    q('[data-west="pair"]').click()
    q('#local-crane-shifts').select_option('2')
    q('#f-move-distance').fill('33')
    assert not q('#f-lift-reach').input_value()
    q('#local-pickup').fill('8')
    q('#f-lift-reach').fill('26')
    q('#f-lift-mass').fill('1,5')
    s = copy()
    assert all(k in s for k in ('50 и 60 т','103 900 ₽','135 740 ₽','31 840 ₽','точками (м): 33','заборе (м): 8','установке (м): 26')),s
    q('#f-lift-mass').fill('51')
    assert '₽' not in copy() and 'подбор' in copy()
    q('#local-crane-class').select_option('60')
    assert '135 740' in copy()
    q('#f-lift-mass').fill('67')
    assert '₽' not in copy() and '67' in copy()
    q('[data-west="basket"]').click()
    assert 'поворотная' in copy() and 'полный привод' in copy() and '₽' not in copy()
    assert 'точками' not in copy()
    q('[data-west="minimum"]').click()
    assert 'От 36 м по ТЗ' in copy() and '₽' not in copy()
    q('#local-lift-class').select_option('28')
    assert '21 300' in copy() and 'От 36 м' not in copy()
    q('#west-lift').select_option(index=1)
    assert '₽' not in copy() and not q('#local-lift-class').input_value()
    shot('options','#local-lift')
    visit('avtokrany/60-tonn')
    for selector in ('#f-required-boom','#f-move-distance'):
        q(f'[data-move-link][href="{selector}"]:not([data-boom-minimum])').click()
        q(selector+':focus').wait_for(state='visible')
        assert 63 < q(selector).bounding_box()['y'] < 790, (selector,q(selector).bounding_box())
    q('#f-move-distance').fill('33')
    q('#kk-shifts').fill('2')
    q('#kk-mode').select_option('flat')
    q('#kk-flat').fill('10000')
    assert '145 740' in copy(),copy()

    def held(text):
        msg=copy()
        assert text in msg and '₽' not in msg, msg
        if q('#kk-delivery').count():
            assert q('#kk-total').is_hidden() and not q('#f-delivery').input_value()
        else:
            assert urlsplit(page.url).path in ('/avtokrany/16-tonn/', '/avtokrany/35-tonn/', '/avtokrany/200-tonn/')
            assert not q('#f-delivery').count()
        assert q('#kk-print').is_disabled() and q('#kk-price').is_hidden()
        page.evaluate("()=>{window.sheet='';document.getElementById('kk-print').dispatchEvent(new Event('click'))}")
        assert not page.evaluate('window.sheet')
    mass=q('#f-lift-mass')
    mass.fill('67')
    held('превышает класс')
    mass.fill('17,5 т')
    assert '145 740' in copy()
    q('#f-crane-model').select_option(label='«Галичанин» КС-65721')
    q('#f-required-boom').fill('Основная стрела от 48 м')
    held('42 м')
    shot('warning','#crane-review')
    q('#f-required-boom').fill('42')
    q('#f-lift-reach').fill('42')
    held('34 м')
    q('#f-lift-reach').fill('21')
    q('#f-lift-pickup').fill('35')
    held('34 м')
    q('#f-lift-pickup').fill('10')
    assert '145 740' in copy(),copy()
    assert q('#kk-print').is_enabled()
    q('#kk-print').click()
    assert '145 740' in page.evaluate('window.sheet').replace(chr(160),' ')
    page.evaluate("()=>window.dispatchEvent(new Event('afterprint'))")
    q('#f-crane-model').select_option(label='SANY STC600T5')
    q('#f-required-boom').fill('48 м')
    held('46 м')

    for folder in ['avtokrany','geo/moskovskaya-oblast'] + ['avtokrany/'+p.name for p in (cat.ROOT/'avtokrany').glob('*-tonn')]:
        visit(folder)
        if q('#kk-type option').count()>1:
            q('#kk-type').select_option('/avtokrany/60-tonn/')
        mass.fill('300')
        held('превышает класс')
        mass.fill('1')
        assert q('#crane-review').is_hidden()
        assert q('#kk-price').is_visible(),folder
    assert not errors and set(events)=={'GET'},errors
    print(width,'Odintsovo, 13 classes, region, catalog, totals, print OK')
    page.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=cat.ROOT)
    parser.add_argument('--shots',type=Path)
    args=parser.parse_args()
    cat.ROOT=args.root.resolve()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in (320,390,1280):
            test(browser,width,args.shots)
        browser.close()
