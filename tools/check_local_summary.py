"""Проверка краткого расчёта и перехода к телефону без отправки заявок."""
from pathlib import Path
import argparse

from playwright.sync_api import sync_playwright
import check_catalog_order as cat
from local_rental import PLANS


def test(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 740 if width < 600 else 800},
                            service_workers='block', reduced_motion='reduce')
    page.route('**/*', cat.offline)
    page.set_default_timeout(4500)
    errors = []
    calls = set()
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda req: calls.add(req.method))
    q = page.locator
    summary = q('#local-summary')
    phone = q('#f-phone')

    def text(node):
        return ' '.join(q(node).inner_text().split())

    def check_price(n):
        top = text('#local-subtotal')
        if n is None:
            assert '₽' not in top, (slug, top)
        else:
            amount = f'{n:,} ₽'.replace(',', ' ')
            assert amount in top and 'без подачи и доплат' in top, (slug, top)
            assert 'от ' + amount in text('#local-total'), slug

    def contact():
        assert summary.evaluate('''el => {
            const r = el.getBoundingClientRect();
            const link = el.querySelector("a");
            const a = link.getBoundingClientRect();
            return r.top >= 60 && r.bottom < innerHeight - 70 &&
              link.contains(document.elementFromPoint(a.x+a.width/2, a.y+a.height/2)) &&
              document.documentElement.scrollWidth <= innerWidth;
        }'''), (slug, width, summary.bounding_box())
        previous = q('#local-quote').input_value()
        q('#local-contact').click()
        assert phone.evaluate('''el => {
          const r = el.getBoundingClientRect();
          return document.activeElement === el && r.top > 65 && r.bottom < innerHeight-70 &&
              el === document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
        }'''), (slug, width)
        assert previous == q('#local-quote').input_value()

    for slug in ['moskva', *PLANS]:
        page.goto(cat.HOST + '/geo/' + slug + '/')
        assert summary.count() == 1 and '₽' not in text('#local-summary')
        q('.local-start [data-local-mode="lift"]').first.click()
        page.wait_for_timeout(80)
        assert 'Автовышка' in text('#local-selection')
        check_price(int(q('#local-lift-class option:checked').get_attribute('data-price')))
        if slug == 'korolev' and shots:
            page.screenshot(path=str(shots / f'first63-summary-{width}.png'))
        contact()
        q('#f-order-address').fill('Ворота 3')
        q('#local-lift-class').select_option('28')
        q('#local-lift-shifts').select_option('2')
        check_price(42600)
        assert '2 смены' in text('#local-selection')
        q('#local-lift-shifts').select_option('short')
        check_price(None)
        assert 'несколько часов' in text('#local-selection')
        q('#local-lift-shifts').select_option('2')
        q('#local-lift-class').select_option('50')
        check_price(None)
        q('#local-lift-class').select_option('28')
        q('#local-mode').select_option('both')
        q('#local-crane-class').select_option('25')
        q('#local-crane-shifts').select_option('1')
        check_price(66480)
        q('#f-local-height').evaluate("""e=>{e.value='29';e.dispatchEvent(new Event('input',{bubbles:true}))}""")
        check_price(None)
        q('#f-local-height').evaluate("""e=>{e.value='';e.dispatchEvent(new Event('input',{bubbles:true}))}""")
        check_price(66480)
        if slug == 'dmitrov':
            q('#drive-lift').select_option(index=1)
            check_price(None)
            q('#drive-lift').select_option(index=0)
        if slug == 'korolev':
            q('[data-local-pick="28"][data-shifts="2"]').click()
            page.wait_for_timeout(90)
            check_price(66480)
            contact()
            assert q('#f-order-address').input_value() == 'Ворота 3'
        q('#local-mode').select_option('')
        assert '₽' not in text('#local-summary')
    assert not errors and calls == {'GET'}, (errors, calls)
    print(width, len(PLANS)+1, 'locations, prices, contacts, privacy OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (360, 1280):
            test(browser, width, args.shots)
        browser.close()
