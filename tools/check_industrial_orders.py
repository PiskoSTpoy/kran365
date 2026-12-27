"""Сергиев Посад и Ногинск. Заполняем формы без передачи данных в сеть."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def check(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 850}, reduced_motion='reduce')
    q = page.locator
    page.set_default_timeout(5000)
    page.route('**/*', cat.offline)
    page.add_init_script("""
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>window.text=s}});
        window.metrics=[]; window.ym=(...args)=>window.metrics.push(args);
    """)
    errors, methods = [], set()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: methods.add(r.method))

    def start(path, link):
        page.goto(cat.HOST + path)
        q('a[href="' + link + '"]').first.click()
        page.wait_for_url(cat.HOST + link)
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('e=>e.checked=true')

    def photo(name, target):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if shots:
            q(target).first.evaluate("el=>window.scrollBy(0,el.getBoundingClientRect().top-88)")
            page.wait_for_timeout(240)
            page.screenshot(path=str(shots / f'{name}60-{width}.png'))

    def draft(*terms, exclude=()):
        msg = page.evaluate("""()=>{
          window.text=''; document.getElementById('orderForm').requestSubmit();return window.text;
        }""").replace(chr(160),' ')
        assert msg and all(token in msg for token in terms), (terms,msg)
        assert not any(token in msg for token in exclude), (exclude,msg)
        assert 'TEST804' not in page.evaluate("JSON.stringify(metrics)+Array.from(document.links,a=>a.href).join()")
        return msg

    start('/geo/pushkino/', '/geo/sergiev-posad/#sekcii')
    photo('posad', '.page-hero')
    q('[data-site-job="2"]').click()
    q('#section-order').fill('TEST804, три секции')
    draft('Пересвет', 'Автокран 50 т', '103 900', 'Повторный подъём', 'три секции',exclude=['Автовышка 28 м'])
    q('[data-local-plan="50,2,28,1"]').click()
    q('#site-ready').fill('после монтажа')
    draft('125 200', 'Повторный подъём','после монтажа')
    q('[data-local-plan="50,1,28,1"]').click()
    draft('73 250', 'Сразу с машины',exclude=['Повторный подъём'])
    q('[data-order-area="Хотьково"][data-local-mode="lift"]').click()
    draft('Хотьково','Автовышка 28 м','21 300',exclude=['TEST804','Сразу с машины'])
    start('/geo/balashiha/', '/geo/noginsk/#doki')
    photo('noginsk','.page-hero')
    q('[data-site-job="2"]').click()
    q('#dock-first').fill('TEST804, ворота 4')
    q('#dock-next').fill('ворота 9')
    draft('Обухово','ворота 4','ворота 9','Доки в разные дни','42 600')
    photo('docks','#local-lift')
    q('[data-site-job="1"]').click()
    draft('Оба дока в один день','21 300',exclude=['42 600'])
    q('#site-job').select_option(index=2)
    assert q('#local-lift-shifts').input_value()=='2'
    draft('Доки в разные дни','42 600')
    q('#local-lift-shifts').select_option('1')
    draft('21 300',exclude=['Доки в разные дни'])
    q('[data-local-plan="32,1,28,2"]').click()
    q('#site-receiver').fill('корпус А')
    draft('70 470','корпус А','ворота 4')
    q('#local-mode').select_option('crane')
    draft('27 870','корпус А',exclude=['ворота 4','ворота 9','Доки в разные дни'])
    assert not errors and methods == {'GET'}, (errors,methods)
    print(width,'Posad, Peresvet, Khotkovo, Noginsk, Obukhovo OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320,390,1280):
            check(browser,size,args.shots)
        browser.close()
