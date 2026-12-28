"""Offline test for SANY brand to 60-tonne crane card and copy-only draft."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def run(browser, width):
    errors = []
    ctx = browser.new_context(service_workers='block', offline=True, reduced_motion='reduce',
                              viewport={'width': width, 'height': 890})
    ctx.route('**/*', cat.offline)
    ctx.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.sany=t}});
      window.print=()=>{window.sheet=document.getElementById('shift-sheet').textContent};""")
    p = ctx.new_page()
    p.on('request', lambda r: errors.append(r.method) if r.method != 'GET' else None)
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_default_timeout(3500)
    q = p.locator

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        p.evaluate('window.sany=null')
        q('#orderForm button[type=submit]').evaluate('e=>e.click()')
        text = p.evaluate('window.sany')
        assert text and text == q('#order-copy-text').input_value()
        return ' '.join(text.split())

    for name, low, high in [('SANY SAC600T','10,7',50),('SANY STC600T5','11,9',46)]:
        p.goto(cat.HOST + '/avtokrany/marki/sany/')
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        q(f'#sany-stc600t5-i-sac600t + p [data-request-model="{name}"]').click()
        q('#model-shifts').fill('2')
        q('#f-order-area').fill('Подольск')
        q('#f-order-address').fill('Тестовый проезд 8')
        q('#f-lift-mass').fill('61')
        cta = q('#model-plan a[href="/avtokrany/60-tonn/#autocrane-estimate"]')
        assert not cta.is_visible() and '₽' not in draft()
        q('#f-lift-mass').fill('4,5')
        q('#model-shifts').fill('61')
        assert not cta.is_visible()
        q('#model-shifts').fill('2')
        assert cta.is_visible(), name
        assert all(x in draft() for x in [name, 'Подольск', '135 740 ₽'])
        link = cta if name.endswith('600T') else q('main a[href="/avtokrany/60-tonn/#autocrane-estimate"]').first
        # Inspect the actual handoff before navigating. No free text or contact data may enter it.
        link.evaluate("a=>a.addEventListener('click',e=>e.preventDefault(),{once:true})")
        link.click()
        saved = p.evaluate("JSON.parse(sessionStorage.getItem('crane-card-once'))")
        assert set(saved) == {'model', 'place', 'shifts', 'at', 'path'}
        assert (saved['model'], saved['place'], saved['shifts']) == (name, 'Подольск', '2')
        p.evaluate("sessionStorage.removeItem('crane-card-once')")
        link.click()
        p.wait_for_url('**/avtokrany/60-tonn/#autocrane-estimate')
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        assert p.url == cat.HOST + '/avtokrany/60-tonn/#autocrane-estimate'
        assert q('#f-crane-model').input_value() == name
        assert q('#kk-shifts').input_value() == '2' and q('#f-order-area').input_value() == 'Подольск'
        assert not any(q(s).input_value() for s in ('#f-order-address','#f-phone','#f-lift-mass'))
        assert not p.evaluate("sessionStorage.getItem('crane-card-once')")
        assert '135 740' in q('#kk-price').inner_text().replace('\xa0',' ')
        q('#kk-mode').select_option('flat')
        q('#kk-flat').fill('10000')
        q('#kk-request').click()
        q('#f-lift-mass').fill('4,5')
        for length in [low,'46',str(high-1),str(high)+',0 м','от 8 м']:
            q('#f-required-boom').fill(length)
            text = draft()
            assert all(x in text for x in [name, 'Подольск', 'смен: 2', '145 740 ₽', length]), text
        for length in ['9 м',str(high)+',1 м','51 м','50 м с гуськом']:
            q('#f-required-boom').fill(length)
            assert not q('#order-copy-text').input_value()
            assert not q('#kk-price').is_visible() and q('#kk-print').is_disabled()
            msg = draft()
            assert 'по запросу' in msg and '₽' not in msg, msg
        q('#f-required-boom').fill('50 м')
        assert ('₽' in draft()) == (high == 50)
        q('#f-required-boom').fill('46 м')
        q('#kk-print').click()
        assert '145 740' in p.evaluate('window.sheet').replace('\xa0',' ')
        p.evaluate("window.dispatchEvent(new Event('afterprint'))")
        q('#f-lift-mass').fill('60,1')
        assert '₽' not in draft()
        q('#f-lift-mass').fill('4')
        q('#f-required-boom').fill('49')
        other = 'SANY STC600T5' if high == 50 else 'SANY SAC600T'
        q('#f-crane-model').select_option(other)
        assert not q('#kk-mode').input_value() and not q('#kk-flat').input_value()
        assert q('#kk-price').is_visible() == (high == 46)
        msg = draft()
        assert other in msg and name not in msg and '145 740' not in msg
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    p.goto(cat.HOST + '/avtokrany/marki/sany/')
    q('#f-crane-model').select_option(label='SANY SAC600T')
    q('#model-shifts').fill('60')
    assert cta.is_visible()
    q('#f-crane-model').select_option(label='SANY STC500T5')
    assert not cta.is_visible() and not q('a[href="/avtokrany/60-tonn/#autocrane-estimate"]:visible').count()
    q('#f-crane-model').select_option(label='SANY SAC600T')
    q('#model-shifts').fill('3')
    q('#f-order-area').fill('Частный адрес 187')
    q('#model-plan a[href="/avtokrany/60-tonn/#autocrane-estimate"]').click()
    p.wait_for_url('**/avtokrany/60-tonn/#autocrane-estimate')
    assert not q('#f-order-area').input_value() and q('#kk-shifts').input_value() == '3'
    # A stale or corrupt record must not restore a previous selection.
    for expired in ('Date.now()-61000', 'Date.now()+61000'):
        p.goto(cat.HOST + '/avtokrany/marki/sany/')
        p.evaluate(f'''sessionStorage.setItem('crane-card-once', JSON.stringify({{
            path:'/avtokrany/60-tonn/', model:'SANY SAC600T', shifts:'3', place:'Подольск', at:{expired}
        }}))''')
        p.goto(cat.HOST + '/avtokrany/60-tonn/#autocrane-estimate')
        assert not q('#f-order-area').input_value() and not q('#f-crane-model').input_value()
        assert q('#kk-shifts').input_value() == '1'
        assert not p.evaluate("sessionStorage.getItem('crane-card-once')")
    p.goto(cat.HOST + '/avtokrany/marki/sany/')
    p.evaluate("sessionStorage.setItem('crane-card-once','{')")
    p.goto(cat.HOST + '/avtokrany/60-tonn/#autocrane-estimate')
    assert not p.evaluate("sessionStorage.getItem('crane-card-once')")
    assert not q('#f-crane-model').input_value() and q('#kk-shifts').input_value() == '1'
    for model, limit in [('Zoomlion ZTC600R532', 45), ('«Галичанин» КС-65721', 42),
                         ('Liebherr LTM 1060-3.1', 48), ('Grove GMK3060L-1', 48), ('', 50)]:
        q('#f-crane-model').select_option(model)
        q('#f-required-boom').fill(str(limit))
        assert q('#kk-price').is_visible(), model
        q('#f-required-boom').fill(str(limit) + ',1')
        assert not q('#kk-price').is_visible(), model
    for model in ['', 'SANY SAC600T', 'SANY STC600T5']:
        q('#f-crane-model').select_option(model)
        q('#kk-mode').select_option('flat')
        q('#kk-flat').fill('10000')
        q('#kk-request').click()
        q('#f-required-boom').fill('40')
        q('[data-move-link][data-boom-minimum="50"]').click()
        assert q('#f-required-boom').input_value() == 'основная стрела от 50 м'
        assert q('#f-crane-model').input_value() == model
        assert q('#kk-price').is_visible() == (model != 'SANY STC600T5')
        assert ('₽' in draft()) == (model != 'SANY STC600T5')
    assert not errors, errors
    ctx.close()
    print(width,'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (360, 1280):
            run(browser,size)
        browser.close()
