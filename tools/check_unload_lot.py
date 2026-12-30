"""Проверяем перенос партий в локальный черновик без отправки заявок."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from unload_lot import PAG, CURB, RING


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 810}, reduced_motion='reduce')
    page.route('**/*', offline)
    page.set_default_timeout(4800)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    q = page.locator
    for slug, counts, total, heavy in (
        (PAG, [3, 1], '18 000', '5 400'),
        (CURB, [5, 5], '17 950', '1 800'),
        (RING, [0, 5, 0, 1, 1], '6 630', '1 000'),
    ):
        path = '/blog/' + slug + '/'
        page.goto(HOST + path)
        assert q('a[href*="widget/request/company/70687106645"]:visible').count() == 1
        assert not q('#lot-preview').is_visible()
        assert q('#lot-preview input').count() == 0
        q('a[href="#raschet-partii"]').first.click()
        rows = q('[data-lot-row]')
        assert rows.count() == len(counts)
        assert q('#lot-transfer').is_disabled()
        for i, count in enumerate(counts):
            if count:
                rows.nth(i).locator('input').first.fill(str(count))
        q('#lot-note').fill('У ворот')
        q('#lot-mode').select_option(index=1)
        mode = q('#lot-mode').input_value()
        s = q('#lot-result').inner_text().replace(chr(160), ' ')
        for number in (total, heavy):
            assert number + ' кг' in s, (s, number)
        q('#f-comment').fill('Истра, завтра')
        q('#lot-transfer').click()
        assert q('#lot-brief').is_visible()
        assert not q('#f-lift-mass').input_value()
        q('#f-lift-pickup').fill('6')
        q('#f-lift-reach').fill('14')
        q('#f-phone').fill('70000000000')
        q('#f-consent').check(force=True)
        q('form button[type=submit]').click()
        page.wait_for_function("typeof window.draft === 'string'")
        draft = page.evaluate('window.draft').replace(chr(160), ' ')
        for value in (mode, total, heavy, 'У ворот', 'Истра, завтра', '14', path):
            assert value in draft, (value, draft)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, path)
        weight = rows.nth(1).locator('input').last
        weight.fill('1234,5')
        assert '1234,5' in q('#lot-brief').input_value().replace(' ', '')
        assert not q('[data-copy-draft]').is_visible()
        weight.fill('-1')
        assert not q('#lot-brief').input_value() and q('#lot-transfer').is_disabled()
        weight.fill('')
        q('#lot-transfer').click()
        q('#lot-remove').click()
        assert not q('#lot-brief').input_value() and q('#f-comment').input_value() == 'Истра, завтра'
        assert not errors, errors
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
