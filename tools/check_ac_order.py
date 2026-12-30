"""Фасадные работы. Офлайн проверяем полный текст заказа и время смены."""
import json
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from facade_ac import URL


def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        t = browser.new_page(reduced_motion='reduce')
        t.route('**/*', offline)
        t.add_init_script("""Object.defineProperty(navigator,'clipboard',{
            value:{writeText: async text => window.draft=text}})""")
        t.set_default_timeout(4500)
        errors = []
        t.on('pageerror', lambda exc: errors.append(str(exc)))
        q = t.locator
        for width in (320, 390, 1280):
            t.set_viewport_size({'width':width, 'height':840})
            t.goto(HOST + URL)
            ld = [json.loads(x.text_content()) for x in q('script[type="application/ld+json"]').all()]
            offer = next(x for x in ld if x.get('@type') == 'Service')['offers']
            assert offer['price'] == 21300 and offer['priceSpecification']['referenceQuantity']['value'] == 8
            assert '21 300 ₽' in q('main').inner_text() and '45 180 ₽' in q('main').inner_text()
            q('#ac-equipment').select_option(index=2)
            q('#ac-billing').select_option(index=1)
            for key, val in [('address', 'Склад 7'), ('window','Утро'), ('crew','Два человека'),
                             ('cargo','По проекту'), ('1-level','14 м'), ('1-mass','32'),
                             ('1-offset','4,2'), ('1-count','2'), ('1-duration','150')]:
                q('#ac-' + key).fill(val)
            q('#ac-1-operation').select_option(label='Снятие')
            q('#ac-add').click()
            q('#ac-2-level').fill('11 м')
            q('#ac-2-duration').fill('190')
            q('#ac-2-operation').select_option(label='Установка')
            q('#ac-2-mass').fill('55')
            for extra, result in [('100','40 мин.'), ('140','без запаса'), ('141','на 1 мин.'),
                                  ('160','на 20 мин.'), ('-1','Укажите'), ('','Укажите'), ('0','140 мин.')]:
                q('#ac-extra').fill(extra)
                assert result in q('#ac-time').text_content(), q('#ac-time').text_content()
            assert t.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
            q('#f-phone').fill('70000000000')
            q('#f-consent').evaluate('e => e.checked = true')

            def draft():
                q('#orderForm').evaluate('e=>{window.draft=null;e.requestSubmit()}')
                text = t.evaluate('window.draft')
                assert text and text == q('#order-copy-text').input_value()
                return text

            text = draft()
            for m in ('Точка 1, масса одного блока (кг): 32','Точка 2, масса одного блока (кг): 55',
                      'Установка','Снятие','Склад 7','4,2','раздельной подачей','Сравнить короткий выезд'):
                assert text.count(m) == 1, (m, text)
            q('#ac-1-remove').click()
            text = draft()
            assert 'Точка 1, масса одного блока (кг): 55' in text and 'Точка 2' not in text and 'Снятие' not in text
            q('#ac-add').click()
            q('#orderForm').evaluate('e=>e.reset()')
            t.wait_for_function("document.querySelectorAll('[data-ac-point]').length===1")
            assert not q('#ac-1-level').input_value()
            assert not errors, errors
            print('OK', width)
        browser.close()


if __name__ == '__main__':
    test()
