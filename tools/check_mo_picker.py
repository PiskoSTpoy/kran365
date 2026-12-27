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
        document.querySelector('#mo-crane').click();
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
    q('#mo-crane').click()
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
    for n in CRANE_TASKS:
        p.goto(cat.HOST + ROUTE + '#mo-' + str(n) + 't')
        p.wait_for_function("n=>document.querySelector('#kk-type').value === '/avtokrany/'+n+'-tonn/'",arg=n)
        assert q('#mo-class').inner_text().startswith(str(n)+' т ')
    print("12 classes OK")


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
            assert not errors,errors
            p.close()
        browser.close()
