"""Проверка географии в заявках по маркам. Браузер работает только с локальной копией."""
from pathlib import Path
import argparse
from urllib.parse import urlsplit, parse_qs

from playwright.sync_api import sync_playwright

import brand_routes
import check_catalog_order as cat


def test(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 795}, reduced_motion='reduce')
    page.route('**/*', cat.offline)
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}});
        window.print=()=>window.printed=document.getElementById('shift-sheet').textContent;""")
    q = page.locator

    def submit():
        q('#f-phone').fill('79000000000')
        q('#f-consent').evaluate('x=>x.checked=true')
        return page.evaluate("()=>{window.draft='';document.getElementById('orderForm').requestSubmit();return window.draft}")

    def photo(name, selector):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if shots:
            q(selector).first.evaluate('e=>window.scrollBy(0,e.getBoundingClientRect().top-80)')
            page.wait_for_timeout(170)
            page.screenshot(path=str(shots/f'{name}61-{width}.png'))

    for city in [*brand_routes.PROJECTS,'moskva','moskovskaya-oblast']:
        for idx in range(2):
            page.goto(f'{cat.HOST}/geo/{city}/')
            if city=='moskva':
                q('[data-msk-name="Арбат"]').evaluate('x=>x.click()')
            if city=='moskovskaya-oblast':
                q('[data-mo-pick]').first.evaluate('x=>x.click()')
            area=q('#f-order-area')
            place=area.input_value()
            assert place,city
            item=q('[data-brand-route]').nth(idx)
            model=item.get_attribute('data-brand-route')
            if city=='himki' and not idx:
                photo('himki','#model-po-proektu')
            area.fill('Только в комментарии')
            assert 'place=' not in item.get_attribute('href')
            area.fill(place)
            q('#f-order-address').fill('Скрытый адрес')
            q('#f-phone').fill('79000000000')
            url=item.evaluate("e=>e.href")
            params=parse_qs(urlsplit(url).fragment.split('?')[-1])
            assert params.get('place')==[place] and set(params)<={'place','model'},(city,url)
            item.evaluate('x=>x.click()')
            page.wait_for_url(url,timeout=5500)
            assert area.input_value()==place and not q('#f-order-address').input_value()
            assert q('#f-crane-model').input_value()==model,(city,model)
            msg=submit()
            assert place in msg and model in msg and 'Скрытый адрес' not in msg,(city,msg)
            assert ('Галичанин' if 'galichanin' in url else 'Liebherr') in msg
            if '55721' in model or '55713-5В' in model:
                assert '₽' not in msg,msg
            if city=='ramenskoe' and idx:
                photo('model','#f-crane-model')
            q('#f-order-address').fill('Улица 888')
            area.fill('Ногинск')
            area.blur()
            assert not q('#f-order-address').input_value()
    page.goto(cat.HOST+'/avtokrany/marki/liebherr/#order?place=999&model=999')
    assert not q('#f-order-area').input_value() and not q('#f-crane-model').input_value()
    page.goto(cat.HOST+'/avtokrany/')
    for tn in ['35','80','180']:
        q('[data-class="'+tn+'"]').first.evaluate('e=>e.click()')
        msg=submit()
        assert tn+' т' in msg and '₽' not in msg,msg
        q('#kk-print').evaluate('e=>e.click()')
        assert tn+' т' in page.evaluate('window.printed')
        page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    q('#kk-type').select_option('/avtokrany/25-tonn/')
    assert '180 т' not in submit() and 'Другой класс' in q('#kk-type option[value="/avtokrany/"]').text_content()
    assert not errors,errors
    print(width,'16 source links, places and models, address privacy and special classes OK')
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
