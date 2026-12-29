"""Проверка копирования смет на городских страницах, без сети."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json

import build_pages as b
import local_rental
import check_catalog_order as catalog


def check_content():
    descriptions = set()
    for slug in local_rental.PLANS:
        p = catalog.ROOT / 'geo' / slug / 'index.html'
        h = BeautifulSoup(p.read_text('utf8'), 'html.parser')
        descriptions.add(h.select_one('meta[name="description"]')['content'])
        for key, pairs in [('crane', b.AVTOKRAN), ('lift', b.VYSHKI)]:
            items = h.select(f'#local-{key}-class option[data-price]')
            assert [(int(o['value']), int(o['data-price'] or 0) or None) for o in items] == pairs
        question, _ = local_rental.question(slug, dict(b.VYSHKI))
        ld = [json.loads(n.string) for n in h.select('script[type="application/ld+json"]')]
        assert question in h.get_text() and question in json.dumps(ld, ensure_ascii=False)
    assert len(descriptions) == len(local_rental.PLANS)


def check(browser, width):
    p = browser.new_page(viewport={'width': width, 'height': 820}, reduced_motion='reduce')
    p.set_default_timeout(5000)
    p.route('**/*', catalog.offline)
    p.add_init_script("""
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>window.draft=text}});
      window.stats=[];
      window.ym=(...a)=>window.stats.push(JSON.stringify(a));
    """)
    errors = []
    p.on('pageerror', lambda exc: errors.append(str(exc)))
    q = p.locator

    def copy():
        p.evaluate("window.draft=null")
        q('#orderForm button[type=submit]').evaluate("e=>e.click()")
        return (p.evaluate('window.draft') or '').replace('\xa0',' ')

    def fit():
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), (p.url, width)

    def click(selector):
        q(selector).evaluate('e=>e.click()')

    for slug, (t, c, h, v) in local_rental.PLANS.items():
        p.goto(catalog.HOST + '/geo/' + slug + '/')
        fit()
        mode = q('#local-mode')
        town = q('#f-order-area').input_value()
        assert town
        assert not q('#local-crane').is_visible() and not q('#local-lift').is_visible()
        q('.local-start [data-local-mode=lift]').click()
        assert mode.input_value() == 'lift'
        assert q('#local-lift').is_visible() and not q('#local-crane').is_visible()
        q('#f-phone').fill('70000000000')
        q('#f-order-address').fill('Улица 235')
        q('#local-lift-when').fill('Во вторник')
        click('#local-lift summary')
        q('#f-local-load').fill('178')
        q('#f-local-people').fill('2')
        assert not copy()
        q('#f-consent').evaluate('e=>e.checked=true')
        msg = copy()
        fixed = slug in b.shifts.CITIES
        first_height = 28 if fixed else h
        for item in (town, 'Улица 235','Во вторник',f'Автовышка {first_height} м',local_rental.rub(dict(b.VYSHKI)[first_height]), 'Нагрузка в люльке (кг): 178'):
            assert item in msg,(slug,item,msg)
        assert 'Автокран' not in msg
        click('.local-start [data-local-mode=both]')
        q('#local-crane summary').filter(has_text='Параметры груза').click()
        q('#f-lift-mass').fill('5,5')
        q('#local-crane-when').fill('Утром')
        fit()
        if slug == "korolev":
            assert sorted(q('[data-local-plan]').evaluate_all('items=>items.map(e=>e.dataset.localPlan)')) == ["25,1,28,1", "25,1,28,2"]
        else:
            assert q('[data-local-plan]').count() == (4 if fixed or slug in ('kolomna', 'noginsk') else 2)
        for link in q('[data-east-request]').all():
            t1, c1, h1, v1 = link.get_attribute('data-local-plan').split(',')
            assert (t1, h1) == ('25', '28')
            link.click()
            expected = local_rental.rub(23880 * int(c1) + 21300 * int(v1))
            msg = copy()
            assert 'Без подачи и доплат — ' + expected in msg and msg.count('за 8 часов') >= 2, msg
            assert 'Оба дока в один день' not in msg and 'Доки в разные дни' not in msg, msg
        if fixed:
            for count, amount in [(1, '45 180 ₽'), (2, '66 480 ₽')]:
                click(f'[data-local-plan="25,1,28,{count}"]')
                msg = copy()
                assert 'Без подачи и доплат — ' + amount in msg and 'часы в смене' not in msg, msg
                assert msg.count('за 8 часов') >= 2 and town in msg
            if slug == 'pushkino':
                click('[data-local-offroad]')
                assert '23 880' not in copy()
            if slug in b.city_estimate.ENTRIES:
                assert 'от' not in q('#kk-price').inner_text().lower()
        a, x, b_height, y, _ = local_rental.ALTERNATIVES[slug]
        alt = dict(b.AVTOKRAN)[a]*x+dict(b.VYSHKI)[b_height]*y
        click(f'[data-local-plan="{a},{x},{b_height},{y}"]')
        assert local_rental.rub(alt) in copy()
        click(f'[data-local-plan="{t},{c},{h},{v}"]')
        total = dict(b.AVTOKRAN)[t]*c+dict(b.VYSHKI)[h]*v
        msg = copy()
        assert mode.input_value() == 'both' and local_rental.rub(total) in msg and local_rental.rub(alt) not in msg,(slug,msg)
        assert all(s in msg for s in ('5,5','178','Утром','Во вторник','Улица 235'))
        assert q('[data-order-next] a[href^="https://t.me/"]').is_visible()
        mode.select_option('crane')
        msg = copy()
        assert '5,5' in msg and 'Автовышка' not in msg and 'Во вторник' not in msg and '178' not in msg
        mode.select_option('both')
        q('#local-lift-shifts').select_option('short')
        msg = copy()
        assert 'минимальную оплату' in msg and 'Без подачи и доплат' not in msg
        q('#local-lift-shifts').select_option('3')
        q('#local-lift-class').select_option('50')
        assert 'Без подачи и доплат' not in copy()
        q('#local-crane-class').select_option('200')
        assert '₽' not in copy()
        mode.select_option('lift')
        q('#local-lift-class').select_option('45')
        msg = copy()
        assert '112 260 ₽' in msg and '5,5' not in msg and 'Утром' not in msg and '178' in msg
        mode.select_option('')
        assert '₽' not in copy()
        if slug in b.city_estimate.ENTRIES:
            assert q('#autocrane-estimate').is_visible()
            assert q('#f-rental-plan').count() == 0
            mode.select_option('lift')
            q('#kk-type').select_option('/avtokrany/25-tonn/')
            q('#kk-shifts').fill('60')
            q('#kk-overnight').select_option('return')
            click('#kk-request')
            assert mode.input_value() == 'both'
            assert q('#local-crane-shifts').input_value() == '60'
            msg = copy()
            assert 'Уезжает после смены' in msg and '1 545 060 ₽' in msg, msg
            q('#local-crane-shifts').select_option('1')
            assert 'Уезжает после смены' not in copy()
            mode.select_option('lift')
            assert 'Автокран' not in copy()
        if slug in ('balashiha', 'mytishchi', 'podolsk'):
            picks = q('[data-order-area][data-local-mode]').all()
            assert picks, slug
            for pick in picks:
                town = pick.get_attribute('data-order-area')
                pick.click()
                assert mode.input_value() == pick.get_attribute('data-local-mode')
                text = copy()
                assert town in text and 'Улица 235' not in text and 'Автовышка' in text
        if slug == 'ramenskoe':
            click('[data-order-area="Игумново"]')
            assert 'Игумново' in copy() and 'Улица 235' not in copy()
        stats = p.evaluate("window.stats.filter(s=>s.includes('Аренда техники')).join()")
        assert all(x in stats for x in ['"Автовышка"', '"Автокран"', '"Автокран и автовышка"'])
        assert not any(x in stats for x in ['Улица 235','70000000000','178','Утром'])
        assert not errors, errors
    p.close()
    print('OK', width, len(local_rental.PLANS))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    check_content()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
