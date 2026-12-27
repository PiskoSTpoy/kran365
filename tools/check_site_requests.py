"""Дмитров, Котельники и Реутов. Заполняем формы без передачи данных в сеть."""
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
            page.screenshot(path=str(shots / f'{name}56-{width}.png'))

    def draft(*terms, exclude=()):
        msg = page.evaluate("""()=>{
          window.text=''; document.getElementById('orderForm').requestSubmit();return window.text;
        }""").replace(chr(160),' ')
        assert msg and all(token in msg for token in terms), (terms,msg)
        assert not any(token in msg for token in exclude), (exclude,msg)
        assert 'TEST804' not in page.evaluate("JSON.stringify(metrics)+Array.from(document.links,a=>a.href).join()")
        return msg

    start('/geo/pushkino/', '/geo/dmitrov/#polnyy-privod')
    photo('dmitrov', '.page-hero')
    q('[data-allwheel=lift]').click()
    draft('Белый Раст','45 м','полный привод','5','Цена по запросу', exclude=['₽'])
    assert q('#local-lift-shifts').input_value() == '5' and q('#local-lift-card').is_hidden()
    photo('drive', '#local-lift')
    q('[data-allwheel=crane]').click()
    draft('32 т','полный привод','Белый Раст',exclude=['₽','Вышка, шасси'])
    q('#local-mode').select_option('both')
    draft('32 т','45 м','Вышка, шасси','Кран, шасси',exclude=['₽'])
    q('#drive-lift').select_option(index=0)
    draft('187 100','полный привод',exclude=['27 870','Вышка, шасси'])
    q('#drive-crane').select_option(index=0)
    draft('214 970',exclude=['полный привод'])
    q('#local-crane-class').select_option('pair')
    q('#drive-crane').select_option(index=2)
    draft('25 и 32 т','проверка проезда',exclude=['23 880','27 870'])

    start('/geo/lyubercy/', '/geo/kotelniki/#dva-krana')
    photo('kotel', '.page-hero')
    q('[data-route-job=two]').click()
    q('#route-address').fill('Капотня TEST804')
    q('#route-data').fill('У ворот 5,4 м')
    draft('103 900','Второй кран','TEST804','У ворот')
    photo('route', '#local-crane')
    q('#route-days').select_option('2')
    draft('155 850','TEST804')
    q('#route-days').select_option(label="Уточнить")
    draft('уточнить график', exclude=['155 850','Без подачи и доплат'])
    q('#local-crane-class').select_option('pair')
    draft('Сравнить 25 и 32',exclude=['₽'])
    q('[data-route-job=move]').click()
    draft('Переезд','51 950','TEST804',exclude=['Второй кран'])
    q('#route-job').select_option(index=0)
    draft('51 950',exclude=['TEST804','У ворот','Переезд'])
    q('[data-open-schedule]').click()
    q('#lift-stops').fill('Три точки TEST804')
    draft('Три точки','уточнить по графику',exclude=['₽','У ворот'])
    q('#local-mode').select_option('crane')
    draft('51 950',exclude=['TEST804'])

    start('/uslugi/podem-na-kryshu/', '/geo/reutov/#chiller-32-50')
    q('[data-class=roof]').click()
    q('#roof-edge').fill('6')
    q('#local-crane details summary').click()
    q('#local-pickup').fill('7,2')
    q('#f-lift-reach').fill('14')
    draft('32 и 50 т','27 870','51 950','24 080','7,2','Отступ блока',exclude=['Автовышка'])
    q('#local-crane-shifts').select_option('2')
    draft('55 740','103 900','48 160')
    q('#f-lift-mass').fill('33')
    draft('Сверьте массу',exclude=['₽'])
    q('#local-mode').select_option('lift')
    draft('Автовышка',exclude=['Отступ блока','7,2'])
    assert not errors and methods == {'GET'}, (errors,methods)
    print(width,'offroad, two sites, chiller and lift OK')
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
