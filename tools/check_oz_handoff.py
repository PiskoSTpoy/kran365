"""Изолированная проверка области. Нет сети, отправки формы или доступа к буферу обмена."""
import argparse
from pathlib import Path
from urllib.parse import unquote_plus, urlsplit

from playwright.sync_api import sync_playwright


URL = 'https://kran365.ru/geo/moskovskaya-oblast/'
TYPES = {'.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript'}
CITY = 'Орехово-Зуево'
VILLAGE = 'д. Кабаново, Орехово-Зуевский округ'


def check(browser, root, width):
    errors, urls = [], []

    def serve(route):
        req = route.request
        urls.append(req.url)
        u = urlsplit(req.url)
        if req.method != 'GET':
            errors.append(req.method)
            return route.abort()
        f = (root / u.path.lstrip('/')).resolve()
        if u.path.endswith('/'):
            f /= 'index.html'
        if u.hostname != 'kran365.ru' or root not in f.parents or f.suffix not in TYPES or not f.is_file():
            return route.abort()
        route.fulfill(path=f, content_type=TYPES[f.suffix]+'; charset=utf-8')

    ctx = browser.new_context(viewport={'width':width,'height':850}, reduced_motion='reduce',
                              offline=True,service_workers='block',accept_downloads=False)
    ctx.route('**/*', serve)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    p = ctx.new_page()
    p.set_default_timeout(4500)
    p.on('pageerror',lambda e:errors.append(e.stack[:180]))
    p.goto(URL)
    q = p.locator
    area, town, point = q('#f-order-area'), q('#oz-town'), q('#oz-point')
    attach, box = q('#oz-add'), q('#oz-attached')
    text = q('#order-copy-text')

    def layout():
        assert not errors, errors
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),width

    def draft():
        # Синтетическое событие только для сборки текста. Нативная отправка не вызывается.
        p.evaluate("""() => {
          window.draft='';
          document.getElementById('orderForm').dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));
        }""")
        result = p.evaluate('window.draft')
        assert result and result == text.input_value(),result
        layout()
        for u in [p.url,*urls,*q('a[href]').evaluate_all('els=>els.map(a=>a.href)')]:
            assert not any(v in unquote_plus(u) for v in ('КПП-872','Бокс-938','Ворота-319','Станок-583','70000000000','Корпус-849')),u
        return result

    def pick(v):
        q(f'input[name="oz-task"][value="{v}"]').check()
        layout()

    def apply():
        attach.click()
        assert point.is_visible() and point.evaluate('e=>document.activeElement===e')
        assert box.evaluate('e=>e.getBoundingClientRect().top>=0 && e.getBoundingClientRect().bottom<=innerHeight')
        assert area.input_value() == town.input_value()
        layout()

    q('#mo-query').fill('Орехово')
    q('#mo-46757000 a[href="#orehovo-zuevo"]').click()
    assert p.url.endswith('#orehovo-zuevo') and q('#oz-handoff').is_visible()
    assert not attach.is_visible() and not point.is_visible()
    q('#mo-46757000 a[data-mo-pick]').click()
    assert town.input_value()==CITY
    pick('unknown')
    assert not attach.is_visible() and 'Уточните' in q('#oz-tip').inner_text()
    pick('done')
    assert not attach.is_visible() and 'не нужна' in q('#oz-tip').inner_text()
    pick('truck')
    apply()
    assert not q('#mo-pair-on').is_checked() and not q('#kk-type').input_value()
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    q('#f-comment').fill('Станок-583')
    q('#f-order-address').fill('КПП-872')
    point.fill('Бокс-938')
    d = draft()
    assert d.count('Снять груз с машины')==1 and d.count('Бокс-938')==1 and CITY in d and '₽' not in d,d
    point.fill('Ворота-319')
    assert not text.input_value()
    d = draft()
    assert 'Бокс-938' not in d and 'Ворота-319' in d
    q('#oz-attached a').click()
    pick('next')
    assert not box.is_visible() and not text.input_value() and not point.input_value()
    apply()
    d = draft()
    assert 'только последующий подъём' in d and 'Снять груз с машины' not in d and 'КПП-872' in d,d
    q('#kk-type').select_option('/avtokrany/32-tonn/')
    q('#kk-shifts').fill('2')
    q('#kk-mode').select_option('flat')
    q('#kk-flat').fill('4888')
    assert q('#f-delivery').input_value()
    town.select_option(VILLAGE)
    assert not box.is_visible()
    apply()
    assert not q('#f-delivery').input_value() and not q('#f-order-address').input_value()
    assert q('#kk-shifts').input_value()=='2'
    point.fill('Корпус-849')
    d = draft()
    assert VILLAGE in d and CITY not in d and 'КПП-872' not in d and 'Корпус-849' in d and 'Станок-583' in d,d
    assert 'place=' not in q('#kk-details').get_attribute('href')
    pick('done')
    assert not attach.is_visible() and not text.input_value()
    d = draft()
    assert 'последующий подъём' not in d and 'Корпус-849' not in d
    pick('truck')
    apply()
    q('#oz-clear').click()
    assert not box.is_visible() and not town.input_value()
    assert q('#f-comment').input_value()=='Станок-583'
    town.select_option(CITY)
    pick('truck')
    apply()
    point.fill('Бокс-938')
    area.fill('Клин')
    area.blur()
    assert not box.is_visible() and not point.input_value()
    d=draft()
    assert CITY not in d and 'Снять груз с машины' not in d and 'Бокс-938' not in d
    q('[data-mo-plan][data-order-area="Клин"]').click()
    assert 'Обе машины' in draft()
    town.select_option(CITY)
    pick('truck')
    apply()
    assert q('#mo-pair-on').is_checked()
    point.fill('Корпус-849')
    d = draft()
    assert 'Обе машины' in d and 'Клин' not in d and 'Корпус-849' in d,d
    q('#orderForm').evaluate('e=>e.reset()')
    assert not box.is_visible() and not town.input_value() and not point.input_value() and not text.input_value()
    layout()
    print(width,'OK',flush=True)
    ctx.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path.cwd())
    parser.add_argument('--widths',type=int,nargs='+',default=[320,390,1280])
    args=parser.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in args.widths:
            check(browser,args.root.resolve(),width)
        browser.close()
