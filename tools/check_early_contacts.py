"""Заявки, маскирование и ранние нажатия без выхода в сеть и реальных обращений."""
from pathlib import Path
import argparse
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
from order_privacy import protect

ARTICLES = (
    'kran-u-lep-ohrannaya-zona',
    'opasnaya-zona-raboty-krana-raschet-ograzhdenie',
    'kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita',
    'arenda-krana-bez-ekipazha',
    'paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora',
    'montazh-metallokonstrukciy-avtokranom',
)
PAIR = 'Автокран и автовышка'


class Inputs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = []
        self.forms = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'form' and attributes.get('id') == 'orderForm':
            self.forms += 1
        if tag not in ('input', 'textarea') or attributes.get('type') in ('checkbox','radio','button','submit'):
            return
        classes = attributes.get('class', '').split()
        assert 'ym-disable-keys' in classes and 'ym-record-keys' not in classes, attributes.get('id')
        self.fields.append(attributes.get('id'))


def check_pages(root):
    count = fields = 0
    without_order = {
        'politika-obrabotki-personalnyh-dannyh',
        'soglasie-na-obrabotku-personalnyh-dannyh',
        'video/arenda-avtokrana-25-tonn-na-dve-smeny',
        'video/kak-vybrat-avtovyshku-dlya-fasada',
        'video/kak-opredelit-vylet-avtokrana',
    }
    for node in ET.parse(root / 'sitemap.xml').findall('{*}url'):
        path = urlsplit(node.findtext('{*}loc')).path.strip('/')
        file = root / path / 'index.html'
        raw = file.read_text('utf8')
        p = Inputs()
        p.feed(raw)
        if path in without_order:
            assert not p.forms, path
            without_order.remove(path)
            continue
        assert p.forms == 1 and protect(raw) == raw, file
        assert 'f-phone' in p.fields and 'order-copy-text' in p.fields, file
        count += 1
        fields += len(p.fields)
    assert not without_order and count >= 329, (without_order, count)
    print(count, 'forms and', fields, 'masked fields')


def check(browser, width):
    page = browser.new_page(viewport={'width':width,'height':854}, service_workers='block',
                            reduced_motion='reduce')
    page.set_default_timeout(5500)
    pending, errors = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def intercept(route):
        url = urlsplit(route.request.url)
        if route.request.resource_type == 'document' and url.hostname == 'kran365.ru':
            file = cat.ROOT / url.path.strip('/') / 'index.html'
            raw = file.read_text('utf8').replace('</body>', '<img src="/delay.jpg" alt=""></body>')
            route.fulfill(body=raw, content_type='text/html; charset=utf-8')
        elif url.hostname == 'kran365.ru' and url.path == '/delay.jpg':
            pending.append(route)
        else:
            cat.offline(route)

    page.route('**/*', intercept)
    page.add_init_script("""
        window.addEventListener('click', e=>e.preventDefault(),true);
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}});
    """)
    q = page.locator
    probe = """selector=>{
        document.querySelector(selector).click();
        return window.ym?.a?.map(item=>Array.from(item)) || [];
    }"""
    for path, label in [
        ('/avtokrany/25-tonn/', 'Автокран'),
        ('/avtovyshki/28-metrov/', 'Автовышка'),
        ('/geo/moskovskaya-oblast/', PAIR),
        *[(f'/blog/{s}/','Автокран' if s.startswith('montazh-') else 'Статья') for s in ARTICLES]
    ]:
        page.goto(cat.HOST + path, wait_until='domcontentloaded')
        if label == PAIR:
            q('[data-mo-plan="25,1,21,1"]').evaluate('a=>a.click()')
            assert q('#mo-pair-on').is_checked()
        assert page.evaluate("document.readyState==='interactive' && !window.__ymBooted"), path
        assert not page.evaluate(probe, 'a[href="/kontakty/"]'), path
        events = page.evaluate(probe, 'a[href="tel:+79055535869"]')
        assert len(events) == 2 and events[0][:2] == [111188532, 'init'], (path,events)
        assert events[1] == [111188532,'params',{'Аренда техники':{label:'Нажатие на телефон'}}], events
        assert len(pending) == 1, path
        pending.pop().abort()
        page.wait_for_load_state('load')
        events = page.evaluate(probe,'a[href="https://t.me/usdctrc2o"]')
        assert len(events) == 3 and events[2][2] == {'Аренда техники':{label:'Переход в Telegram'}}, events
        if path.startswith('/blog/'):
            for key, value in [('phone','70000000000'),('order-address','Въезд 861'),('order-window','В 13 часов'),
                               ('lift-mass','9,62'),('lift-height','18,3'),('lift-reach','10,2')]:
                q('#f-'+key).evaluate("(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}",value)
            if label == 'Статья':
                q('#f-site-detail').fill('Уточнить 593')
            q('#f-consent').evaluate('e=>e.checked=true')
            page.evaluate("document.getElementById('orderForm').requestSubmit()")
            page.wait_for_function('!!window.draft')
            draft = page.evaluate('window.draft')
            assert all(s in draft for s in ['Въезд 861','В 13 часов','9,62','18,3','10,2',path]),path
            assert label != 'Статья' or draft.count('Уточнить 593') == 1
            params = page.evaluate("window.ym.a.map(item=>Array.from(item)).slice(1)")
            assert len(params) == 3 and params[-1][2] == {'Аренда техники':{label:'Заявка скопирована'}}
            assert not any(s in str(params) for s in ['861','13 часов','593','000000','9,62',path])
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),path
    print(width, '9 early actions and 6 article drafts OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    check_pages(cat.ROOT)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320,390,1280):
            check(browser,size)
        browser.close()
