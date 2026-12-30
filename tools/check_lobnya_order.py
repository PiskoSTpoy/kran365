"""Заявка в Лобне и проверка сравнения смен для фасада без отправки данных."""
import json
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from lobnya import URL


def test():
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        t = b.new_page(reduced_motion='reduce')
        t.route('**/*', offline)
        t.set_default_timeout(5000)
        t.add_init_script("""Object.defineProperty(navigator,'clipboard',{
            value:{writeText: async s => window.draft=s}})""")
        errors = []
        t.on('pageerror', lambda exc: errors.append(str(exc)))
        q = t.locator

        def copy():
            q('#orderForm').evaluate('e=>{window.draft=null;e.requestSubmit()}')
            draft = t.evaluate('window.draft')
            assert draft and draft == q('#order-copy-text').input_value()
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
            return draft.replace('\xa0', ' ')

        for width in (320, 390, 1280):
            t.set_viewport_size({'width': width, 'height': 850})
            t.goto(HOST + URL)
            ld = [json.loads(s.text_content()) for s in q('script[type="application/ld+json"]').all()]
            service = next(s for s in ld if s.get('@type') == 'Service')
            assert service['areaServed'] == 'Лобня'
            assert sorted(o['price'] for o in service['offers']) == [21300, 23880]
            assert '26 октября' not in q('main').inner_text()
            assert q('#f-order-area').input_value() == 'Лобня'
            assert q('#lf-apply').is_disabled()
            q('#f-phone').fill('70000000000')
            q('#f-consent').evaluate('e=>e.checked=true')
            q('#f-lobnya-entry').fill('Проезд 88')
            q('#f-lobnya-load').fill('Высота 16 м')
            q('#lf-yard').fill('180')
            q('#lf-street').fill('220')
            for extra, check in [('79','остаётся 1 мин'), ('80','без запаса'), ('81','превышен на 1 мин')]:
                q('#lf-extra').fill(extra)
                assert check in q('#lf-result').inner_text()
                assert not q('#f-lobnya-plan').input_value()
                q('#lf-apply').click()
                s = copy()
                for part in (check, 'Проезд 88', 'Лобня', 'Высота 16 м', '21 300', '42 600', 'График фасадных работ'):
                    assert s.count(part) == 1, (part, s)
            kind = q('#f-lobnya-kind')
            assert kind.input_value() == 'Автовышка'
            kind.select_option(label='Обе машины')
            assert 'Обе машины' in copy() and 'График фасадных работ' in copy()
            kind.select_option(label='Автокран')
            q('#lf-apply').click()
            assert 'График фасадных работ' not in copy() and kind.input_value() == 'Автокран'
            q('#lf-extra').fill('-1')
            assert q('#lf-apply').is_disabled() and '₽' not in q('#lf-result').inner_text()
            q('#lf-clear').click()
            assert not q('#lf-yard').input_value()
            assert not errors, errors
            print(width, 'OK')
        b.close()


if __name__ == '__main__':
    test()
