"""Офлайн-проверка сравнения условий подачи, без отправки формы."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from yard_pair import YARD
from yard_cranes import FILE
from yard_lift import PAGES

CASES = {
    '/' + FILE.removesuffix('index.html'): {
        'city-class': 1, 'city-address': 'Ворота А', 'city-time': 'В пятницу с 7', 'crane-access': 'Арка 3,3 м'},
    YARD: {'lift-pickup': '3,4', 'lift-reach': '12,3', 'yard-pickup': '4,6', 'yard-reach': '7,8'},
    **{'/' + path.removesuffix('index.html'): {
        'yard-quote': 1, 'yard-sites': 'Двор 4 м, улица 10 м'} for path in PAGES},
}


def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(reduced_motion='reduce')
        page.route('**/*', offline)
        page.set_default_timeout(4000)
        page.add_init_script("""Object.defineProperty(navigator,'clipboard',{
            value:{writeText:async text=>window.draft=text}});""")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        q = page.locator
        for width in (320, 390, 1280):
            page.set_viewport_size({'width': width, 'height': 840})
            for path, fields in CASES.items():
                page.goto(HOST + path)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (path, width)
                markers = []
                for key, value in fields.items():
                    field = q('#f-' + key)
                    if isinstance(value, int):
                        field.select_option(index=value)
                    else:
                        field.fill(value)
                        assert 'ym-disable-keys' in field.get_attribute('class')
                    markers.append(field.get_attribute('data-lift-detail') + ': ' + field.input_value())
                q('#f-phone').fill('70000000000')
                q('#f-consent').evaluate('e => e.checked = true')
                q('#orderForm').evaluate('e=>e.requestSubmit()')
                text = page.evaluate('window.draft')
                assert text and text == q('#order-copy-text').input_value()
                assert all(text.count(line) == 1 for line in markers), (path, text)
                q('#orderForm').evaluate('e=>e.reset()')
                assert all(not q('#f-' + key).input_value() for key in fields)
            print(width, 'OK', len(CASES))
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    test()
