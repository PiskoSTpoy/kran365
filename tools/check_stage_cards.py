"""Офлайн. Карточки для отдельных и общих смен на кровле и монтаже."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def test(browser, width):
    errors = []
    ctx = browser.new_context(service_workers='block', reduced_motion='reduce', offline=True,
                              viewport={'width': width, 'height': 860})
    ctx.route('**/*', cat.offline)
    ctx.on('request', lambda req: errors.append(req.method) if req.method != 'GET' else None)
    ctx.on('page', lambda pg: pg.on('pageerror', lambda err: errors.append(str(err))))
    ctx.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async v=>window.draft=v}})""")
    ctx.set_default_timeout(5000)
    p = ctx.new_page()
    q = p.locator
    cards = q('[data-stage-card][href]')
    stages = q('[data-stage]')
    price = q('[data-budget-result]')
    joint = q('[data-joint-shift]')
    model = q('[data-joint-panel] select')

    def stage(index, tn, shifts):
        panel = stages.nth(index)
        panel.locator('select').select_option(label=f'{tn} т')
        panel.locator('input').fill(str(shifts))

    def draft():
        p.evaluate("window.draft=null")
        q('#orderForm button[type=submit]').evaluate("b=>b.click()")
        value = p.evaluate("window.draft")
        assert value and q('#order-copy-text').input_value() == value
        return ' '.join(value.split())

    def check(index, tn, shifts, amount=None, city=''):
        item = cards.nth(index)
        assert item.is_visible()
        url = urlsplit(item.get_attribute('href'))
        assert url.path == f'/avtokrany/{tn}-tonn/' and not url.query
        fragment, params = url.fragment.split('?')
        assert fragment == 'stoimost-arendy-za-smenu'
        expected = {'shifts':[str(shifts)]}
        if city:
            expected['place'] = [city]
        assert parse_qs(params,keep_blank_values=True) == expected, url
        assert item.get_attribute('target') == '_blank' and 'noopener' in item.get_attribute('rel')
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if amount is None:
            return
        original = (p.url, price.inner_text(), address.input_value(), q('#f-lift-window').input_value())
        with ctx.expect_page() as pending:
            item.click()
        tab = pending.value
        tab.wait_for_load_state()
        card = tab.locator
        assert tab.evaluate('window.opener===null')
        assert card('#kk-shifts').input_value() == str(shifts)
        assert card('#f-order-area').input_value() == city
        assert all(not card(field).input_value() for field in
                   ('#f-order-address','#f-phone','#f-comment','#f-lift-mass','#kk-mode','#f-crane-model'))
        assert amount in ' '.join(card('#kk-price').inner_text().split())
        assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert card('#'+fragment).bounding_box()['y'] < 860
        tab.close()
        assert original == (p.url, price.inner_text(), address.input_value(), q('#f-lift-window').input_value())

    for slug in ('podem-na-kryshu','montazh-metallokonstrukciy','montazh-angara'):
        roof = slug == 'podem-na-kryshu'
        p.goto(cat.HOST + '/uslugi/' + slug + '/')
        p.add_style_tag(content='html,*{scroll-behavior:auto!important;transition:none!important}')
        assert not cards.count()
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        address = q('#f-order-address') if slug != 'montazh-angara' else q('#f-comment')
        address.fill('Тестовый адрес 741')
        if slug != 'montazh-angara':
            q('#f-comment').fill('Заказ 881')
        q('#f-lift-window').fill('3 смены')
        tn = 60 if roof else 32
        city = 'Подольск' if roof else ''
        if roof:
            q('#f-order-area').fill(city)
        stage(1, tn, 2)
        expected = '135 740' if roof else '55 740'
        assert expected + ' ₽' in draft()
        check(0, tn, 2, expected, city)
        if roof:
            q('#f-order-area').fill('Подольск, улица 7')
            check(0, tn, 2)
            q('#f-order-area').fill('Ногинск')
            check(0, tn, 2, city='Ногинск')
            q('#f-order-area').fill(city)
            q('#roof-work').select_option(label='Спуск оборудования')
            assert not cards.count() and '₽' not in draft()
            q('#roof-work').select_option(label='Подъём оборудования')
            check(0, tn, 2, city=city)
        mass = q('#f-lift-mass')
        mass.fill('60001' if roof else '32,001')
        assert not cards.count() and '₽' not in draft()
        mass.fill('1000' if roof else '1,0')
        check(0, tn, 2, city=city)
        if not roof:
            row = q('#steel-list [data-rows] fieldset').first.locator('input')
            row.nth(2).fill('31,5')
            row.nth(3).fill('0,501')
            assert not cards.count() and '₽' not in draft()
            row.nth(3).fill('0,5')
            check(0, tn, 2)
            row.nth(3).fill('')
            row.nth(2).fill('')
        stage(0, 25, 3)
        assert cards.count() == 2
        check(0,25,3,city=city)
        check(1,tn,2,city=city)
        stage(0,25,61)
        assert cards.count() == 1 and 'дольше 60 смен' in q('#steel-budget').inner_text()
        check(0,tn,2,city=city)
        stage(0,25,'0')
        assert not cards.count() and '₽' not in draft()
        stage(0,25,60)
        check(0,25,60,city=city)
        joint.check()
        assert not cards.count() and not model.input_value()
        model.select_option(label='50 т')
        assert cards.count() == 1
        check(0,50,1,'51 950' if roof else None,city)
        joint.uncheck()
        stage(0,tn,1)
        joint.check()
        check(0,tn,1,city=city)
        q('#roof-lift').select_option('match')
        q('#roof-lift-shifts').select_option('2')
        assert '₽' not in draft()
        check(0,tn,1,city=city)
        q('[data-reset-budget]').click()
        assert not cards.count() and '₽' not in draft()
        assert address.input_value()=='Тестовый адрес 741' and q('#f-lift-window').input_value()=='3 смены'
        assert not errors, errors
        print(width,slug,'OK',flush=True)
    ctx.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for w in (360,1280):
            test(b,w)
        b.close()
