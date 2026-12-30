"""Офлайн-проверка сроков, документов и распределения стоимости крана."""
from playwright.sync_api import sync_playwright
import check_catalog_order as cat


def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        t = browser.new_page(reduced_motion='reduce')
        t.route('**/*', cat.offline)
        t.set_default_timeout(4500)
        t.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{
            writeText:async text=>window.draft=text}})""")
        q = t.locator
        errors = []
        t.on('pageerror', lambda exc: errors.append(str(exc)))

        def visit(path):
            t.goto(cat.HOST + path)
            q('#f-phone').fill('70000000000')
            q('#f-consent').evaluate('e=>e.checked=true')
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'), path

        def draft():
            q('#orderForm').evaluate('e=>{window.draft=null;e.requestSubmit()}')
            s = t.evaluate('window.draft')
            assert s and s == q('#order-copy-text').input_value()
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
            return s.replace('\xa0', ' ')

        for width in [320, 390, 1280]:
            t.set_viewport_size({'width': width, 'height': 840})
            for slug in ('montazh-metallokonstrukciy', 'montazh-angara'):
                visit('/uslugi/' + slug + '/')
                stage = q('[data-stage]').last
                stage.locator('select').select_option(label='25 т')
                stage.locator('input').fill('1')
                q('#steel-pieces').fill('4')
                q('#steel-batch').fill('7,2')
                q('details:has(#steel-deduction) summary').click()
                q('#steel-deduction').fill('4000')
                note = lambda: q('[data-deduction-result]').text_content().replace('\xa0',' ')
                assert '4 920 ₽' in note(), note()
                txt = draft()
                assert '5 970 ₽' in txt and '3 316,67 ₽/т' in txt and '4 920' not in txt and '4000' not in txt, txt
                q('#steel-pieces').fill('1,5')
                assert 'на деталь' not in draft()
                q('#steel-pieces').fill('4')
                stage.locator('input').fill('2')
                assert '18 960 ₽' in note() and '11 940 ₽' in draft()
                q('#roof-lift').select_option('28')
                q('#roof-lift-shifts').select_option('1')
                assert '11 940 ₽' in draft() and '18 960 ₽' in note()
                q('#steel-batch').fill('12')
                q('#steel-deduction').fill('3980')
                assert 'равна' in note()
                q('[data-reset-budget]').click()
                assert not q('#steel-pieces').input_value() and not q('#steel-deduction').input_value()
                assert 'на деталь' not in draft()
            visit('/uslugi/podem-na-kryshu/')
            q('#f-roof-docs').select_option(index=2)
            q('#f-roof-docs-quote').select_option(index=1)
            q('#f-roof-docs-by').fill('12 мая')
            q('#f-order-window').fill('16 мая')
            txt = draft()
            assert all(txt.count(s)==1 for s in ['12 мая','16 мая','Готова только схема строповки','подготовки: ППР']), txt
            visit('/avtokrany/strela-56-metrov/')
            q('a[data-boom-compare]').click()
            q('#f-boom-days').select_option('3')
            q('#f-order-address').fill('Ворота 222')
            q('#f-order-window').fill('Утром')
            txt = draft()
            assert all(s in txt for s in ['Ворота 222','324 840','400 080','75 240','противовеса']), txt
            q('#f-boom-dimension').select_option(label='Горизонтальный рабочий вылет')
            assert '324 840' not in draft()
            assert not errors, errors
            print(width, 'OK')
        browser.close()


if __name__ == '__main__':
    test()
