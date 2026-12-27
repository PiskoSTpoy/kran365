"""Сравнение двух кранов и переход к другому тоннажу без передачи контактов."""
import argparse
from pathlib import Path
from urllib.parse import unquote, parse_qs, urlsplit

from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def run(browser, width, shots):
    page = browser.new_page(viewport={'width':width,'height':860}, reduced_motion='reduce')
    page.set_default_timeout(5100)
    q = page.locator
    page.route('**/*', cat.offline)
    requests, errors = [], []
    page.on('request', lambda r: requests.append((r.method,r.url)))
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.add_init_script("""
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async msg=>window.draft=msg}});
      window.events=[]; window.ym=(...args)=>window.events.push(args);
    """)
    def copy():
        return page.evaluate("""()=>{
          window.draft='';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""").replace(chr(160),' ')

    def shot(name, selector):
        if shots:
            q(selector).first.evaluate('el=>window.scrollBy(0,el.getBoundingClientRect().top-84)')
            page.screenshot(path=str(shots/f'{name}52-{width}.png'))

    def secure():
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        urls = q('a[href]').evaluate_all('aa=>aa.map(a=>a.href)')
        urls += [r[1] for r in requests]+[page.url,page.evaluate('JSON.stringify(events)')]
        assert not any(value in unquote(url) for url in urls
                       for value in ('9005017922','КПП101Тест','Второй222','Груз999')), page.url

    def carry(href, area):
        data = parse_qs(urlsplit(href).fragment.split('?',1)[-1])
        assert data == dict(place=[area], shifts=['3'], night=['stay']), (href,area)

    cities = sorted(p.parent.name for p in (cat.ROOT/'geo').glob('*/index.html')
                    if 'local-rental.js?' in p.read_text('utf8'))
    from check_city_lifts import CITIES
    assert cities == sorted([*CITIES, 'moskva']), cities
    calc = 0
    for slug in cities:
        page.goto(cat.HOST+'/geo/'+slug+'/')
        q('#f-phone').fill('79005017922')
        q('#f-consent').evaluate('e=>e.checked=true')
        model = q('#local-crane-class')
        if slug in ('balashiha','podolsk'):
            if slug=='balashiha':
                shot('hero','.page-hero')
                q('.local-start a[href="#kran-25-32"]').click()
                assert q('h2#kran-25-32').count() == 1
                shot('comparison','#kran-25-32')
            q('[data-city-pair]').click()
        else:
            q('#local-mode').select_option('crane')
            model.select_option('pair')
        assert model.input_value()=='pair',slug
        q('#local-crane-shifts').select_option('3')
        q('#local-overnight').select_option(index=1)
        q('#f-lift-mass').evaluate("e=>e.closest('details').open=true")
        q('#f-lift-mass').fill('7')
        q('#f-lift-height').fill('15')
        q('#f-lift-reach').fill('11')
        q('#local-crane-when').fill('С 9 до 17')
        q('#f-order-address').fill('КПП101Тест')
        if slug=='balashiha':
            q('#local-rig').fill('Груз999')
            assert 'Груз999' in copy()
        if slug=='podolsk':
            q('[data-second-job]').click()
            q('#trip-address').fill('Второй222')
            q('#trip-time').fill('С 14 до 16')
            q('#trip-job').fill('Груз999')
            assert all(t in copy() for t in ('Второй222','Груз999','С 14 до 16','КПП101Тест','переезда'))
            shot('second','label[for="local-trip"]')
            q('#local-trip').select_option(index=0)
            assert 'Второй222' not in copy() and 'Груз999' not in copy()
            q('#local-trip').select_option(index=1)
        msg = copy()
        assert all(t in msg for t in ('71 640 ₽','83 610 ₽','11 970 ₽','С 9 до 17','КПП101Тест','25 и 32 т','11','15')), (slug,msg)
        assert q('#local-crane-card').is_hidden() and '155 250' not in msg
        if slug=='podolsk':shot('total','#local-total')
        q('#local-mode').select_option('lift')
        assert '25 и 32 т' not in copy() and 'Груз999' not in copy() and 'Второй222' not in copy()
        q('#local-mode').select_option('both')
        q('#local-lift-class').select_option('28')
        q('#local-lift-shifts').select_option('2')
        assert all(t in copy() for t in ('71 640 ₽','83 610 ₽','42 600 ₽','отдельно'))
        q('#local-crane-shifts').select_option('long')
        assert '71 640' not in copy() and 'Больше 60'.lower() in copy()
        q('#local-mode').select_option('crane')
        q('#local-crane-shifts').select_option('3')
        q('#local-overnight').select_option(index=1)
        model.select_option('25')
        assert '71 640' in copy() and '83 610' not in copy()
        secure()
        if not q('#kk-details').count():
            continue
        calc += 1
        area = q('#f-order-area').input_value()
        q('#kk-type').select_option('/avtokrany/25-tonn/')
        q('#kk-shifts').fill('3')
        q('#kk-overnight').select_option('stay')
        carry(q('#kk-details').get_attribute('href'),area)
        carry(q('#local-crane-card').get_attribute('href'),area)
        if slug not in ('balashiha','podolsk'):
            continue
        q('#kk-details' if slug=='podolsk' else '#local-crane-card').click()
        for step,n in enumerate((25,32,25)):
            assert urlsplit(page.url).path==f'/avtokrany/{n}-tonn/',page.url
            assert q('#f-order-area').input_value()==area
            assert q('#kk-shifts').input_value()=='3' and q('#kk-overnight').input_value()=='stay'
            secure()
            if step==2:
                break
            target = 32 if n==25 else 25
            link=q(f'a[href^="/avtokrany/{target}-tonn/"]').first
            carry(link.get_attribute('href'),area)
            link.click()
        q('#f-order-area').fill('КПП101Тест')
        q('#kk-shifts').fill('1')
        secure()
        assert not q('a[href*="-tonn/#rent?place="]').count()
    assert calc==6,calc
    assert not errors and all(r[0]=='GET' for r in requests),errors
    print(width, len(cities), 'cities,', calc, 'calculators, both directions OK')
    page.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=cat.ROOT)
    parser.add_argument('--shots',type=Path)
    args=parser.parse_args()
    cat.ROOT=args.root.resolve()
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        for width in (320,390,1280):
            run(b,width,args.shots)
        b.close()
