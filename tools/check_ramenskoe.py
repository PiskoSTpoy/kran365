"""Offline Chromium check. No network, system clipboard, form submission or saved personal data."""
import argparse
from pathlib import Path
from urllib.parse import unquote_plus, urlsplit
from playwright.sync_api import sync_playwright


URL = 'https://kran365.ru/geo/ramenskoe/'
TYPES = {'.html':'text/html', '.css':'text/css', '.js':'application/javascript'}


def check(browser, root, width):
    errors = []
    requests = []

    def serve(route):
        req = route.request
        requests.append(req.url)
        url = urlsplit(req.url)
        if req.method != 'GET':
            errors.append(req.method)
            return route.abort()
        f = (root / url.path.lstrip('/')).resolve()
        if url.path.endswith('/'):
            f /= 'index.html'
        if url.hostname != 'kran365.ru' or root not in f.parents or f.suffix not in TYPES or not f.is_file():
            return route.abort()
        route.fulfill(path=f, content_type=TYPES[f.suffix]+'; charset=utf-8')

    ctx = browser.new_context(viewport={'width': width,'height': 850}, reduced_motion='reduce',
                              offline=True, service_workers='block', accept_downloads=False)
    ctx.route('**/*', serve)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    p = ctx.new_page()
    p.on('pageerror', lambda e: errors.append(e.stack[:300]))
    p.set_default_timeout(4500)
    p.goto(URL)
    q = p.locator

    def choose(key, value):
        q('#'+key).select_option([value])

    def fill(key, value):
        field = q('#'+key)
        field.evaluate("e=>{const d=e.closest('details');if(d)d.open=true}")
        field.fill(value)

    def money(expected):
        assert not errors, errors
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        for value in [q('#local-total').inner_text(), q('#local-quote').input_value(), q('#local-subtotal').inner_text()]:
            text = ' '.join(value.split())
            if expected:
                assert expected+' ₽' in text, text
            else:
                assert '₽' not in text, text

    def draft():
        # Exercise the client-side draft builder with a synthetic event. No native submission.
        p.evaluate("""() => {
          window.draft = '';
          document.getElementById('orderForm').dispatchEvent(
            new Event('submit', {bubbles:true,cancelable:true}));
        }""")
        text = p.evaluate('window.draft')
        assert text and text == q('#order-copy-text').input_value(), text
        assert 'Раменское' in text and 'Склад-761' in text, text
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        urls = q('a[href]').evaluate_all('links=>links.map(a=>a.href)')
        for url in [p.url, *urls, *requests]:
            assert not any(v in unquote_plus(url) for v in ('Склад-761','70000000000','Въезд-772','Въезд-773','Штабель-827','32,001','13,74','19,86')), url
        return text

    go = q('[data-truss-open]')
    go.click()
    assert q('#truss-trips').is_visible() and q('#local-crane-class').input_value()=='32'
    assert q('#local-mode').input_value()=='crane' and q('#local-crane-shifts').input_value()=='1'
    assert not q('#truss-last').is_visible()
    money('27 870')
    fill('f-phone','70000000000')
    fill('f-order-address','Склад-761')
    q('#f-consent').evaluate('e=>e.checked=true')
    fill('arrival-time','Въезд-772, 08:00')
    fill('truss-first-length','13,74')
    fill('truss-first-mass','32')
    choose('truss-first-method','На складирование')
    fill('arrival-point','Штабель-827')
    money('27 870')
    assert 'Последний рейс' not in draft()
    choose('truss-trips','Два или больше')
    assert not q('#order-copy-text').input_value()
    fill('truss-last-time','Въезд-773, 16:45')
    fill('truss-last-length','19,86')
    fill('truss-last-mass','31,9')
    choose('truss-last-method','Сразу на монтаж')
    money('27 870')
    text = draft()
    for v in ('Въезд-772','Въезд-773','13,74','19,86','На складирование','Сразу на монтаж','Штабель-827'):
        assert text.count(v)==1, (v,text)
    for key in ('truss-last-mass','truss-first-mass','f-lift-mass'):
        for v in ('32,001','0','32 кг','-1'):
            fill(key,v)
            money('')
            assert not q('#local-crane-card').get_attribute('href')
        fill(key,'24,7')
        money('27 870')
    choose('local-crane-class','pair')
    assert '23 880' in ' '.join(q('#local-total').inner_text().split())
    fill('truss-last-mass','25,1')
    money('')
    choose('local-crane-class','32')
    choose('local-crane-shifts','2')
    choose('local-mode','both')
    choose('local-lift-class','28')
    choose('local-lift-shifts','3')
    choose('local-overnight','Остаётся на объекте')
    choose('truss-lift-stay','Повторный выезд')
    go.click()
    assert q('#local-mode').input_value()=='both'
    money('119 640')
    text=draft()
    assert 'Кран между сменами: Остаётся на объекте' in text and 'Вышка между сменами: Повторный выезд' in text
    fill('truss-last-mass','32,001')
    assert not q('#order-copy-text').input_value()
    text=' '.join(draft().split())
    assert '63 900' in text and '119 640' not in text and '55 740' not in text and 'цена по запросу' in text.lower(), text
    assert not q('#local-crane-card').get_attribute('href') and q('#local-lift-card').get_attribute('href')
    choose('local-mode','lift')
    money('63 900')
    only_lift = draft()
    assert all(v not in only_lift for v in ('Въезд-772','Въезд-773','Штабель-827','Кран между сменами'))
    go.click()
    assert q('#local-mode').input_value()=='both'
    choose('truss-trips','')
    assert not q('#truss-last').is_visible() and not q('#truss-last-mass').input_value()
    money('119 640')
    assert 'Въезд-773' not in draft()
    choose('local-lift-shifts','1')
    assert not q('#truss-lift-stay').is_visible() and 'Вышка между сменами' not in draft()
    money('77 040')
    choose('local-lift-shifts','3')
    assert not q('#truss-lift-stay').input_value()
    choose('local-lift-shifts','short')
    assert 'Общая сумма после уточнения' in draft()
    choose('local-crane-class','50')
    go.click()
    assert q('#local-crane-class').input_value()=='50' and q('#local-crane-shifts').input_value()=='2'
    choose('truss-trips','Два или больше')
    fill('truss-last-mass','51')
    q('#truss-reset').click()
    assert q('#local-crane-class').input_value()=='50' and q('#local-lift-shifts').input_value()=='short'
    text = draft()
    assert not any(v in text for v in ('Въезд-772','Въезд-773','Штабель-827','На складирование','Последний рейс'))
    assert q('#f-lift-mass').input_value()=='24,7'
    q('#orderForm').evaluate('e=>e.reset()')
    assert not q('#local-mode').input_value() and not q('#local-quote').input_value()
    assert not q('#order-copy-text').input_value() and not q('#local-crane-card').get_attribute('href')
    q('[data-local-plan="32,1,28,3"]').click()
    money('91 770')
    go.click()
    money('91 770')
    choose('local-lift-shifts','long')
    assert q('#truss-lift-stay').is_visible()
    choose('local-lift-shifts','')
    assert not q('#truss-lift-stay').is_visible()
    q('#orderForm').evaluate('e=>e.reset()')
    choose('local-mode','lift')
    choose('local-lift-class','21')
    choose('local-lift-shifts','2')
    go.click()
    assert q('#local-mode').input_value()=='both' and not q('#local-crane-class').input_value()
    assert q('#local-lift-class').input_value()=='21' and q('#local-lift-shifts').input_value()=='2'
    assert not errors, errors
    p.goto('about:blank')
    p.goto(URL)
    q('#ram-short-28').click()
    assert q('#local-mode').input_value() == 'lift'
    assert q('#local-lift-class').input_value() == '28'
    assert q('#local-lift-shifts').input_value() == 'short'
    money(None)
    assert not errors, errors
    ctx.close()
    print(width,'OK',flush=True)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--root',type=Path,default=Path.cwd())
    args.add_argument('--widths',type=int,nargs='+',default=[320,390,1280])
    opts=args.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in opts.widths:
            check(browser,opts.root.resolve(),width)
        browser.close()
