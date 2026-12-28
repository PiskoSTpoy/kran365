"""Офлайн-переход из освещения к доку в Люберцах. Без отправки и сетевых запросов."""
from pathlib import Path
import argparse
from urllib.parse import unquote_plus, parse_qs, urlsplit

import check_catalog_order as cat
from playwright.sync_api import sync_playwright

SOURCE = '/uslugi/avtovyshka-dlya-zameny-svetilnikov/'
LINK = '/geo/lyubercy/#okno-rampy'
PRIVATE = 'ВХОД-737'
PHONE = '70000000000'


def test(browser,width):
    ctx = browser.new_context(viewport={'width':width,'height':840}, service_workers='block', reduced_motion='reduce', offline=True)
    ctx.route('**/*',cat.offline)
    ctx.set_default_timeout(6000)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    errors, calls = [], []
    ctx.on('request', lambda r: calls.append((r.method,unquote_plus(r.url))))
    ctx.on('page',lambda p:p.on('pageerror',lambda e:errors.append(str(e))))
    p=ctx.new_page()
    q=p.locator
    p.goto(cat.HOST+SOURCE)
    link=q('#lyubercy-ramp')
    assert link.is_visible() and link.get_attribute('target')=='_blank'
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    q('#f-platform-place').fill('Люберцы')
    q('#f-platform-address').fill(PRIVATE)
    q('#f-phone').fill(PHONE)
    q('#light-add').click()
    q('[data-part=area]').fill(PRIVATE)
    q('[data-part=access]').fill(PRIVATE)
    model=q('#f-platform-class')
    count=q('#f-platform-shifts')
    short=q('#f-platform-short')

    def check(size,days,params,expected=None):
        href=link.get_attribute('href')
        assert href.startswith(LINK+'?') and not urlsplit(href).query,href
        assert parse_qs(href.split('?')[1]) == {k:[v] for k,v in params.items()},href
        with ctx.expect_page() as tab:
            link.click()
        target=tab.value
        target.wait_for_load_state('load')
        r=target.locator
        assert target.url==cat.HOST+LINK,target.url
        assert r('#okno-rampy').evaluate('e=>e.getBoundingClientRect().top<innerHeight && e.getBoundingClientRect().bottom>0')
        assert r('#local-mode').input_value()=='lift'
        assert r('#f-order-area').input_value()=='Люберцы'
        assert r('#local-lift-class').input_value()==size
        assert r('#local-lift-shifts').input_value()==days
        assert not r('#f-phone').input_value() and not r('#f-order-address').input_value()
        r('#okno-rampy + p a[href="#order"]').click()
        assert r('#ramp-slot').is_visible()
        r('#ramp-slot').fill('Док 7, доступ до 16')
        r('#f-phone').fill(PHONE)
        r('#f-consent').check()
        r('#orderForm button[type=submit]').evaluate('e=>e.click()')
        text=target.evaluate('window.draft')
        assert 'Док 7, доступ до 16' in text and PRIVATE not in text and 'Автокран' not in text,text
        price=r('#local-lift-class option:checked').get_attribute('data-price')
        if price and days.isdigit():
            assert str(int(price)*int(days))+'₽' in ''.join(text.split()),text
        else:
            assert '₽' not in text,text
        if expected:
            assert expected in text,text
        if 'review' in params or 'need' in params:
            assert 'Проверить высоту' in text,text
        if 'two' in params:
            assert 'Две вышки одновременно. Срок указан на каждую.' in text,text
        if 'requested' in params:
            assert 'на проверку выбран класс '+params['requested']+' м' in text.lower(),text
        if 'hours' in params and params['hours']!='0':
            assert params['hours']+' час' in text,text
        if size=='':
            assert r('#local-lift-class').is_disabled()
            r('#local-mode').select_option('crane')
            assert not r('#ramp-conditions input').get_attribute('data-lift-detail')
            r('#local-mode').select_option('lift')
            assert r('#ramp-conditions input').get_attribute('data-lift-detail')
            r('#ramp-conditions button').click()
            assert r('#local-lift-class').is_enabled() and not r('#ramp-conditions').count()
            r('#local-lift-class').select_option('28')
            r('#orderForm button[type=submit]').evaluate('e=>e.click()')
            changed=target.evaluate('window.draft')
            assert 'Освещение у рампы' not in changed,changed
            if days.isdigit():
                assert '₽' in changed,changed
        assert target.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert q('#f-platform-address').input_value()==PRIVATE
        target.close()

    for size,days in [('18','1'),('21','2'),('28','3'),('32','60'),('40','2'),('45','4'),('50','2')]:
        model.select_option(size+' м')
        count.fill(days)
        check(size,days,{'height':size,'shifts':days})
    model.select_option('28 м')
    short.check()
    q('#f-platform-duration').select_option(index=3)
    check('28','short',{'height':'28','hours':'3'},'3 часа')
    short.uncheck()
    count.fill('61')
    check('28','long',{'height':'28','shifts':'61'},'смен — 61')
    count.fill('')
    check('28','',{'height':'28'})
    count.fill('2')
    q('[data-part=height]').fill('29')
    check('','2',{'height':'match','shifts':'2','review':'height','requested':'28'})
    q('[data-part=height]').fill('')
    model.select_option(label='22 м по ТЗ')
    check('','2',{'height':'match','shifts':'2','spec':'exact-22'},'именно 22 м')
    model.select_option('28 м')
    q('#f-platform-two').evaluate("el=>el.click()")
    check('','2',{'height':'match','shifts':'2','two':'1','requested':'28'})
    q('#f-platform-place').fill('Химки')
    assert link.get_attribute('href')==LINK
    q('#f-platform-place').fill(PRIVATE)
    assert link.get_attribute('href')==LINK
    for href,params,expected in [
        ('height=28&shifts=2&review=height',{'requested':'28','shifts':'2','review':'height'},'Проверить высоту'),
        ('two=1&hours=3&height=28',{'two':'1','hours':'3','requested':'28'},'3 часа'),
        ('two=1&review=height&hours=5',{'two':'1','hours':'5','review':'height'},'5 часов'),
        ('two=1&hours=3&need=floor-22',{'two':'1','hours':'3','need':'floor-22'},'Высота пола люльки 22 м'),
        ('two=1&hours=0&need=point-22',{'two':'1','hours':'0','need':'point-22'},'Высота рабочей точки 22 м'),
        ('need=point-22&shifts=2',{'need':'point-22','shifts':'2'},'Высота рабочей точки 22 м'),
    ]:
        p.goto('about:blank')
        p.goto(cat.HOST+SOURCE+'#order?'+href)
        q('#f-platform-address').fill(PRIVATE)
        check('',params.get('shifts','short'),{'height':'match',**params},expected)
    q('#f-platform-height').fill('22,31')
    check('','2',{'height':'match','shifts':'2','review':'height'})
    q('#f-platform-height').fill('22')
    check('','2',{'height':'match','shifts':'2','review':'height'})
    for suffix in ('','?height=match&review=22','?height=match&two=2','?height=28&two=1','?height=match&need=point-22&review=height','?height=match&need=floor-23','?height=match&spec=min-29','?height=28&shifts=99999','?height=28&height=32','?height=28&shifts=2&hours=1','?height=28&price=88'):
        p.goto(cat.HOST+SOURCE)
        p.goto(cat.HOST+LINK+suffix)
        assert q('#local-mode').input_value()==''
    assert all(m=='GET' and PRIVATE not in url and PHONE not in url for m,url in calls)
    assert not errors,errors
    print(width,'OK',flush=True)
    ctx.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=cat.ROOT)
    cat.ROOT=parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for size in (320,390,1280):
            test(browser,size)
        browser.close()
