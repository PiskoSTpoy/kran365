"""Проверка справочника, передачи места, классов, сметы и параметров визита без сети."""
from pathlib import Path
import sys
from urllib.parse import unquote, parse_qs, urlsplit

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import check_catalog_order as cat
from mo_locations import AREAS, CRANE_TASKS

if len(sys.argv) > 1:
    cat.ROOT = Path(sys.argv[1]).resolve()
ROOT = cat.ROOT
ROUTE = '/geo/moskovskaya-oblast/'
ALL = [r for entries in AREAS.values() for r in entries]


def test_picker(p):
    q = p.locator
    p.goto(cat.HOST + ROUTE)
    assert q('[data-mo-item]').count() == 56 and q('.mo-permit').count() == 5
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    p.evaluate("window.events = []; window.ym = (...args) => window.events.push(args)")
    results = p.evaluate("""() => {
      const query = document.querySelector('#mo-query');
      const seen = [];
      const tap = (node) => {
        query.value = node.textContent.replaceAll('ё', 'е').replaceAll('Ё', 'Е');
        query.dispatchEvent(new Event('input', {bubbles: true}));
        if (!node.getClientRects().length) throw new Error(query.value);
        node.click();
        // Название должно передаваться и без повторного клика по автокрану.
        const name = document.querySelector('#f-order-area').value;
        const lift = document.querySelector('#mo-lift');
        if (name !== node.textContent || decodeURIComponent(lift.hash) !== '#order?place=' + name)
          throw new Error('Место подачи ' + name);
        seen.push([node.closest('li').id.slice(3), name]);
      };
      for (const node of document.querySelectorAll('[data-mo-pick],.mo-town__alias button')) tap(node);
      return seen;
    }""")
    expected = [[code, t] for code, _, place, _, aliases in ALL for t in [place, *aliases]]
    assert results == expected
    print(len(results), "places OK")
    q('#mo-query').fill('Истра')
    q('[data-town="Истра"] a.mo-town').click()
    q('#mo-crane').click()
    q('#kk-type').select_option('/avtokrany/50-tonn/')
    q('#kk-mode').select_option('flat')
    q('#kk-flat').fill('7950')
    q('#f-order-address').fill('Тестовый въезд')
    q('#mo-query').fill('Барвиха')
    p.get_by_role('button',name='Барвиха',exact=True).click()
    assert 'Барвиха' in unquote(q('#kk-details').get_attribute('href'))
    assert not q('#kk-mode').input_value() and not q('#f-order-address').input_value()
    assert q('#kk-type').input_value() == '/avtokrany/50-tonn/'
    q('#kk-request').evaluate('e=>e.click()')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    q('#orderForm button[type=submit]').evaluate('e=>e.click()')
    msg = p.evaluate('window.draft')
    assert 'Барвиха' in msg and '50 т' in msg and '7950' not in ''.join(msg.split()), msg
    params = p.evaluate('window.events')
    assert any(e[1:]==['params',{'Аренда техники':{'Автокран':'Заявка скопирована'}}] for e in params),params
    assert all(x not in str(params) for x in ('Барвиха','Тестовый','70000000000'))
    q('[data-mo-height="28"]').click()
    p.wait_for_function("document.querySelector('#f-platform-place')?.value==='Барвиха'")
    assert q('#f-platform-class').input_value() == '28 м'
    p.goto(cat.HOST + ROUTE)
    q('#mo-query').fill('Истра')
    q('[data-town="Истра"] a.mo-town').click()
    q('#mo-crane').click()
    q('#kk-mode').select_option('flat')
    q('#kk-flat').fill('12777')
    q('#f-order-address').fill('Старый адрес')
    q('#mo-reset').click()
    assert not any(q(k).input_value() for k in ('#kk-mode','#kk-flat','#f-order-address','#f-order-area'))
    q('#f-order-area').fill('Подольск')
    assert 'Подольск' in unquote(q('#mo-lift').get_attribute('href'))
    q('#f-order-area').fill('Дачная 717')
    assert all('place=' not in q(a).get_attribute('href') for a in ['#mo-lift','#kk-details'])
    q('#mo-crane').click()
    assert q('#f-order-area').input_value() == 'Дачная 717'
    q('#mo-query').fill('Верея')
    assert q('.mo-towns li:visible').count() == 3
    q('#mo-46568000 button').filter(has_text="д. Верея").click()
    q('#mo-both').click()
    assert q('#mo-pair-fields').is_visible()
    q('#mo-tonnes').select_option('/avtokrany/25-tonn/')
    q('#mo-metres').select_option('28')
    q('#mo-period').fill('2')
    q('#mo-when').fill('Завтра')
    q('#mo-access').fill('Два человека')
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    def draft():
        p.evaluate('window.draft=null')
        q('#orderForm button[type=submit]').evaluate('e=>e.click()')
        return (p.evaluate('window.draft') or '').replace(chr(160),' ')
    msg = draft()
    assert all(v in msg for v in ['д. Верея, Раменский округ','66 480 ₽','Завтра','Два человека','Автокран 25 т','Автовышка 28 м, смен: 2']),msg
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    q('#mo-period').fill('0')
    assert not draft()
    q('#mo-period').fill('3')
    q('#mo-days').fill('2')
    assert '111 660 ₽' in draft() and q('#kk-shifts').input_value() == '2'
    q('#mo-metres').select_option('50')
    assert 'Общая сумма после' in draft() and '111 660' not in draft()
    q('#mo-hourly').check()
    q('#mo-hours').select_option('3')
    q('#mo-metres').select_option('28')
    assert 'часов: 3' in draft() and '111 660' not in draft()
    q('#mo-pair-on').uncheck()
    msg = draft()
    assert 'Автовышка' not in msg and 'Завтра' not in msg and 'Два человека' not in msg
    q('[data-mo-plan="50,2,28,1"]').click()
    assert '125 200 ₽' in draft()
    q('[data-mo-plan="25,1,18,1"]').click()
    assert '42 990 ₽' in draft() and '125 200' not in draft()
    q('#f-rental-plan').fill('Автокран по индивидуальной смете')
    assert '42 990' not in draft()
    print('Mixed order OK')
    for n in CRANE_TASKS:
        p.goto(cat.HOST + ROUTE + '#mo-' + str(n) + 't')
        p.wait_for_function("n=>document.querySelector('#kk-type').value === '/avtokrany/'+n+'-tonn/'",arg=n)
        assert q('#mo-class').inner_text().startswith(str(n)+' т ')
    print("12 classes OK")


def test_change_destination(p):
    p.goto(cat.HOST + ROUTE)
    q = p.locator
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    pair = q('#mo-pair-on')
    area = q('#f-order-area')

    def pick(name):
        q('#mo-query').fill(name)
        q(f'[data-town="{name}"] [data-mo-pick]').click()

    def draft():
        # Проверяем и Enter в поле города, пока оно ещё не потеряло фокус.
        message = p.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert message and message == q('#order-copy-text').input_value(), message
        return message.replace(chr(160), ' ')

    def details(town):
        q('#mo-when').fill(town + ' утром')
        q('#mo-access').fill(town + ' балкон 83')
        q('#f-order-address').fill(town + ' въезд 16')

    pick('Руза')
    q('#mo-both').click()
    q('#mo-tonnes').select_option('/avtokrany/25-tonn/')
    q('#mo-metres').select_option('28')
    q('#mo-period').fill('2')
    details('Руза')
    q('#kk-request').evaluate('e=>e.click()')
    assert '66 480 ₽' in draft() and 'Руза балкон 83' in draft()
    pick('Одинцово')
    assert pair.is_checked() and 'Руза' not in draft()
    assert not any(q(i).input_value() for i in ('#mo-when','#mo-access','#f-order-address'))
    details('Одинцово')
    q('#mo-crane').click()
    q('#kk-request').evaluate('e=>e.click()')
    text = draft()
    assert not pair.is_checked() and q('#mo-pair-fields').is_hidden()
    assert 'Одинцово въезд 16' in text and 'Автокран 25 т' in text, text
    assert not any(x in text for x in ('Автовышка', '66 480', 'балкон 83', 'Руза')), text
    q('#mo-both').click()
    text = draft()
    assert '66 480 ₽' in text and 'Одинцово балкон 83' in text and 'Руза' not in text, text
    q('#kk-mode').select_option('flat')
    q('#kk-flat').fill('8597')
    area.fill('Руза')
    text = draft()
    assert 'Руза утром' in text and 'Руза въезд 16' in text and 'Руза балкон 83' in text, text
    assert 'Одинцово' not in text and '8597' not in ''.join(text.split()), text
    area.fill('Место вне списка')
    area.blur()
    text = draft()
    assert 'Место вне списка' in text and 'Руза' not in text and 'Одинцово' not in text, text
    assert '66 480 ₽' in text and pair.is_checked()
    pair.uncheck()
    area.fill('Одинцово')
    area.blur()
    assert 'балкон 83' not in draft()
    pair.check()
    assert 'Одинцово балкон 83' in draft()
    links = q('a[href]').evaluate_all('links=>links.map(link=>link.href)')
    assert not any(x in unquote(url) for x in ('въезд 16','балкон 83','8597') for url in links)
    print('Picker, typed town, address-specific lift details and crane-only switch OK')


def static():
    soup = BeautifulSoup((ROOT / 'geo/moskovskaya-oblast/index.html').read_text('utf8'), 'html.parser')
    assert len({r[0] for r in ALL}) == 56
    for n in CRANE_TASKS:
        f = ROOT / ('avtokrany/%s-tonn/index.html' % n)
        assert ROUTE+'#mo-'+str(n)+'t' in f.read_text('utf8') and soup.find(id='mo-'+str(n)+'t')
    for code, district, place, permit, aliases in ALL:
        row = soup.find(id='mo-'+code)
        assert row['data-town'] == place and row['data-district'] == district
        assert bool(row.select_one('.mo-permit')) == permit
        assert all(a in row.get_text() for a in aliases)
    for f in (ROOT/'geo').glob('*/index.html'):
        h = BeautifulSoup(f.read_text('utf8'), 'html.parser')
        link = h.select_one('.prose a[href*="#order?place="]')
        if link:
            city = parse_qs(urlsplit(link['href']).fragment.partition('?')[2])['place'][0]
            assert city in [r[2] for r in ALL]+['Москва']
            assert (ROOT/urlsplit(link['href']).path[1:]/'index.html').exists()


if __name__ == '__main__':
    static()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (360,1280):
            p = browser.new_page(viewport={'width':width,'height':845},reduced_motion='reduce')
            p.route("**/*",cat.offline)
            p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>window.draft=text}})")
            p.set_default_timeout(4500)
            errors = []
            p.on('pageerror',lambda exc:errors.append(str(exc)))
            test_picker(p)
            test_change_destination(p)
            assert not errors,errors
            p.close()
        browser.close()
