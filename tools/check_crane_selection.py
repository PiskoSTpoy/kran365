"""Проверка каталога, заявок и разового переноса расчёта в карточку без сети."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
import check_catalog_order as cat
from model_plan import OFFROAD_25


def check(browser, width, shots):
    page = browser.new_page(viewport=dict(width=width, height=802), reduced_motion="reduce")
    page.set_default_timeout(4000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route("**/*", cat.offline)
    page.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async msg=>window.draft=msg}});
        window.print=()=>window.sheet=document.getElementById('shift-sheet').textContent;""")
    q = page.locator

    def submit():
        q('#f-phone').fill('79000000000')
        q('#f-consent').evaluate('x=>x.checked=true')
        return page.evaluate("""()=>{window.draft='';document.getElementById('orderForm').requestSubmit();
            return window.draft}""").replace(chr(160), ' ')

    def sheet():
        return page.evaluate("""()=>{window.sheet='';document.getElementById('kk-print').click();
            window.dispatchEvent(new Event('afterprint'));return window.sheet}""").replace(chr(160), ' ')

    def catalog():
        page.goto(cat.HOST+'/avtokrany/')

    def choose(label):
        q('[data-class="25"][data-order-crane="'+label+'"]').evaluate('e=>e.click()')

    def inquiry(label):
        assert q('#kk-delivery').is_hidden() and q('#kk-total').is_hidden(),label
        assert q('#kk-price').inner_text()=='По запросу',label
        assert not q('#f-delivery').input_value()
        for text in [submit(), sheet()]:
            assert label in text and '6×6' in text and '₽' not in text,(label,text)
        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')

    def route():
        q('#kk-shifts').fill('2')
        q('#kk-overnight').select_option('stay')
        q('#kk-mode').select_option('flat')
        q('#kk-flat').fill('5000')
        assert '52 760' in submit() and '52 760' in sheet()

    def details():
        q('#kk-details').evaluate('e=>e.click()')
        page.wait_for_url('**/*-tonn/#autocrane-estimate')
        assert not page.evaluate("sessionStorage.getItem('crane-card-once')")
        assert q('#kk-shifts').input_value()=='2' and q('#kk-overnight').input_value()=='stay'

    if shots:
        page.goto(cat.HOST+'/')
        page.wait_for_timeout(790)
        page.screenshot(path=str(shots/f'home57-{width}.png'))
    catalog()
    labels = q('[data-class="25"][data-chassis="6×6"]').evaluate_all('els=>els.map(e=>e.dataset.orderCrane)')
    assert len(labels)==7 and all(any(m.endswith(k) for m in labels) for k in OFFROAD_25)
    for label in labels:
        catalog()
        q('#kk-type').select_option('/avtokrany/25-tonn/')
        route()
        choose(label)
        inquiry(label)
        details()
        inquiry(label)
        q('#f-drive').select_option(index=1)
        assert q('#f-crane-model').input_value()==label
        inquiry(label)
        q('#f-crane-model').select_option(index=1)
        assert not q('#f-drive').input_value() and q('#kk-delivery').is_visible()
        assert '47 760' in sheet()
        q('#f-drive').select_option(index=1)
        assert not q('#f-crane-model').input_value()
        inquiry('25 т')
        q('#f-crane-model').select_option(label=label)
        assert q('#f-drive').input_value()
        inquiry(label)
    catalog()
    choose('SANY STC250T5-8')
    route()
    q('#f-order-address').fill('Адрес не переносить')
    details()
    assert '52 760' in submit() and 'SANY STC250T5-8' in sheet()
    assert not q('#f-order-address').input_value()
    catalog()
    q('[data-order-crane*="ГРАФИТ"][data-chassis="6×6"]').evaluate('e=>e.click()')
    inquiry('ГРАФИТ')
    for tn in (14,160,500):
        for rule in ('min','exact'):
            q('#kk-type').select_option(f'/avtokrany/#tz-{tn}-{rule}')
            for text in [submit(), sheet()]:
                assert str(tn)+' т' in text and '₽' not in text and '6×6' not in text,text
    catalog()
    choose('SANY STC250T5-8')
    route()
    q('#f-order-address').fill('Руза')
    for key, label in [('exact','ровно 14 т'), ('min','не менее 14 т'), ('cargo','Груз без оснастки 14 т')]:
        q(f'[data-tz14="{key}"]').click()
        assert q('#kk-type').input_value() == '/avtokrany/#tz-14-' + key
        assert q('#kk-details').get_attribute('href') == '#avtokran-14-tonn'
        assert q('#kk-shifts').input_value() == '2' and q('#kk-overnight').input_value() == 'stay'
        assert q('#kk-delivery').is_hidden() and q('#kk-price').inner_text() == 'По запросу'
        assert not q('#f-crane-model').input_value() and not q('#f-delivery').input_value()
        q('#kk-request').click()
        draft = submit()
        assert 'Руза' in draft and 'смен: 2' in draft,draft
        for text in [draft, sheet()]:
            assert label in text and '₽' not in text and 'SANY' not in text,text
        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
    q('#f-lift-mass').fill('13')
    assert q('#kk-print').is_disabled() and 'меньше' in q('#crane-review').inner_text()
    q('#f-lift-mass').fill('14,4')
    assert q('#kk-print').is_enabled()
    q('[data-tz14="exact"]').click()
    assert q('#kk-print').is_disabled() and 'превышает' in q('#crane-review').inner_text()
    q('[data-tz14="min"]').click()
    assert q('#kk-print').is_enabled() and 'не менее 14 т' in submit()
    catalog()
    q('[data-class="40"][data-order-crane*="65719-3К"]').evaluate('e=>e.click()')
    q('#kk-shifts').fill('2')
    q('#kk-overnight').select_option('stay')
    q('#kk-mode').select_option('km')
    for key,value in [('out','15'),('back','10'),('trips','1'),('rate','100')]:
        q('#kk-'+key).fill(value)
    details()
    assert '65719-3К' in submit() and '92 860' in sheet()
    assert not errors,errors
    print(width, '7 offroad models, both selection orders, print, drafts, two transfer modes, 14/160/500 and cargo OK')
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
            check(browser,width,args.shots)
        browser.close()
