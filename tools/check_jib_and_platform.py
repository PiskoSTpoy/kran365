"""Offline checks for jib quotations and the 22 m platform requirement."""
from playwright.sync_api import sync_playwright
import check_catalog_order as catalog


def run(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 850},
                            reduced_motion='reduce', service_workers='block')
    page.set_default_timeout(4000)
    page.route('**/*', catalog.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    q = page.locator

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').check()
        txt = page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert txt and txt == q('#order-copy-text').input_value(), (page.url, txt)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        assert not errors, errors
        return txt

    page.goto(catalog.HOST + '/avtokrany/60-tonn/')
    q('a[href="#f-jib"]').click()
    assert q('#f-jib').is_visible()
    q('#f-required-boom').fill('42 м по проекту')
    for i, part in enumerate(['Только основная стрела', '9,1 м', '15,1 м', 'с гуськом и без'], 1):
        q('#f-jib').select_option(index=i)
        text = draft()
        assert '42 м по проекту' in text and part in text and text.count('Гусёк:') == 1, text
    q('#f-jib').select_option(index=0)
    assert 'Гусёк:' not in draft()
    page.goto(catalog.HOST + '/geo/odincovo/')
    q('a[href*="22-metra/#proezd-22"]').click()
    page.wait_for_url('**/22-metra/**')
    assert q('#f-platform-place').input_value() == 'Одинцово'
    q('#f-platform-shifts').fill('2')
    side = q('#basket-side')
    assert 'не хватает 0,6 м' in q('#basket-width li').inner_text()
    side.fill('0')
    assert q('#basket-width button').is_disabled()
    side.fill('1,4')
    assert 'ровно по размеру' in q('#basket-width li').inner_text()
    side.fill('2.1')
    q('#basket-width button').click()
    size = q('#f-basket-size')
    assert size.is_visible() and '2,1 м' in size.input_value()
    for field, val in [('height', '18'), ('offset', '8'), ('load', '195')]:
        q('#f-platform-' + field).evaluate("el=>{el.closest('details').open=true}")
        q('#f-platform-' + field).fill(val)
    text = draft()
    assert all(x in text for x in ['Одинцово', 'Число смен: 2', '2,1 м', '195', 'Именно 22 м']), text
    assert '₽' not in text
    size.fill('минимум 2 × 0,9 м')
    side.fill('3')
    q('#basket-width button').click()
    assert 'минимум 2 × 0,9 м' in draft()
    assert 'Сохранили ваш текст' in q('#basket-requirement').inner_text()
    page.close()
    print(width, 'jib options and reset, city, basket sizing, manual override and draft OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            run(browser, width)
        browser.close()
