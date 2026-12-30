"""Офлайн проверяем расчёт светильников и две сметы для Долгопрудного."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 860}, reduced_motion='reduce', service_workers='block')
    page.route('**/*', offline)
    page.add_init_script("Object.defineProperty(navigator, 'clipboard', {value:{writeText:async s=>window.draft=s}})")
    page.set_default_timeout(3500)
    errors = []
    requests = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda req: requests.append((req.method, req.url)))
    q = page.locator
    page.goto(HOST + '/geo/dolgoprudny/')
    q('a[href="/geo/dolgoprudny/avtovyshki/#dva-chasa"]').click()
    page.wait_for_url('**/dolgoprudny/avtovyshki/**')
    assert q('#f-platform-place').input_value() == 'Долгопрудный'
    assert q('#dp-plan').is_visible() and q('#dp-apply').is_disabled(), errors

    def layout():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        assert not errors, errors

    def draft():
        txt = page.evaluate("""() => {
          window.draft = '';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""")
        assert txt and q('#order-copy-text').input_value() == txt, txt
        layout()
        return txt

    layout()
    q('#dp-example').click()
    assert '4 из 6' in q('#dp-result').inner_text() and 'Не хватает 30 мин' in q('#dp-result').inner_text()
    q('#dp-end').fill('07:59')
    assert q('#dp-apply').is_disabled()
    q('#dp-end').fill('16:00')
    assert q('#dp-apply').is_disabled()
    q('#dp-end').fill('10:30')
    assert '6 из 6' in q('#dp-result').inner_text()
    q('#dp-unit').fill('0')
    assert q('#dp-apply').is_disabled()
    q('#dp-example').click()
    q('#f-phone').fill('70000000000')
    q('#f-consent').check()
    q('#f-platform-time').fill('Пятница')
    q('#f-platform-address').fill('Объект DP196')
    q('#dp-apply').click()
    assert q('#f-short-compare').is_checked() and q('#f-platform-short').is_checked()
    for label in ('18 м', '22 м по ТЗ', '28 м', '32 м'):
        q('#f-platform-class').select_option(label=label)
        text = draft()
        assert all(token in text for token in ('08:00–10:00', '4 из 6', 'Долгопрудный', label, 'две отдельные сметы', 'Пятница', 'DP196')), text
        assert '₽' not in text, text
    q('#dp-count').fill('5')
    assert not q('#dp-detail').input_value() and not q('#order-copy-text').input_value()
    q('#dp-apply').click()
    assert '4 из 5' in draft()
    q('#dp-clear').click()
    assert '4 из 5' not in draft()
    q('#dp-apply').click()
    q('#f-platform-place').fill('Химки')
    text = draft()
    assert 'Место подачи: Химки' in text and '4 из 5' not in text, text
    q('#f-platform-short').uncheck()
    q('#f-platform-class').select_option(label='28 м')
    q('#f-platform-shifts').fill('1')
    text = draft()
    assert '21300' in ''.join(text.split()) and 'две отдельные сметы' not in text, text
    assert all(m=='GET' and 'DP196' not in url and '70000000000' not in url for m,url in requests)
    page.close()
    print(width, 'time, 4 classes, requests, invalidation and shift OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
