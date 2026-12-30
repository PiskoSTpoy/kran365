"""Смета, смена адреса, скачивание, печать и копирование без внешнего трафика."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline
from hire_request import URL


def check(browser, width):
    page = browser.new_page(viewport={'width':width,'height':820}, reduced_motion='reduce')
    errors, external = [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda r: external.append(r.url) if 'TEST_GATE' in r.url or r.method != 'GET' else None)
    page.route('**/*', offline)
    page.set_default_timeout(4600)
    page.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.copy=x}});
      window.print=()=>{window.receipt=document.getElementById('hp-paper').innerText;
        window.visiblePaper=document.getElementById('hp-paper').getBoundingClientRect().height>10;}""")
    q = page.locator
    rows = q('#hp-rows fieldset')
    def field(i, key):
        return rows.nth(i).locator('[data-key="' + key + '"]')

    def verify(part):
        total = q('#hp-total').inner_text().replace(chr(160), ' ')
        assert part in total, total
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')

    for code, choice in [('50','50'), ('60','60'), ('25','crane'), ('28','lift')]:
        source = '/avtovyshki/28-metrov/' if code == '28' else f'/avtokrany/{code}-tonn/'
        page.goto(HOST + source)
        q('a[href="' + URL + '#grafik-' + code + '"]').first.click()
        q('#hire-plan').wait_for()
        assert field(0, 'kind').input_value() == choice
        verify({'25':'23 880','28':'21 300'}.get(code,'Нужны ставки'))

    field(0,'place').fill('Склад TEST_GATE')
    field(0,'task').fill('Вывеска над входом')
    field(0,'days').fill('2')
    field(0,'trip').fill('1600')
    verify('44 200')
    field(0,'dates').fill('Среда и четверг')
    assert not field(0,'trip').input_value()
    verify('42 600')
    q('#hp-add').click()
    field(1,'kind').select_option('crane')
    field(1,'place').fill('Первый въезд')
    verify('66 480')
    field(0,'trip').fill('1600')
    field(1,'trip').fill('0')
    verify('68 080')
    field(1,'days').fill('0')
    assert q('#hp-print').is_disabled() and q('#hp-download').is_disabled()
    assert not q('#hp-request').input_value()
    field(1,'days').fill('1')
    field(1,'trip').fill('0')
    q('#hp-terms').fill('Нужен проект до пятницы')
    with page.expect_download() as result:
        q('#hp-download').click()
    downloaded = result.value.path().read_text('utf-8-sig')
    page.emulate_media(media='print')
    q('#hp-print').evaluate('e=>e.click()')
    assert page.evaluate('window.visiblePaper')
    assert page.evaluate('window.receipt') == downloaded
    assert not q('#hp-paper').text_content()
    page.emulate_media(media='screen')
    q('#f-phone').fill('70000000000')
    q('#f-consent').check(force=True)
    q('#orderForm button[type=submit]').click()
    page.wait_for_function('!!window.copy')
    draft = page.evaluate('window.copy')
    for phrase in ('TEST_GATE','Первый въезд','68 080','Нужен проект до пятницы','Среда и четверг','Вывеска над входом'):
        assert phrase in downloaded and phrase in draft, (phrase,draft)
    field(1,'place').fill('Второй въезд')
    verify('66 480')
    assert '68 080' not in q('#hp-request').input_value()
    assert not q('[data-copy-draft]').is_visible()
    rows.last.locator('[data-remove]').click()
    verify('44 200')
    assert not errors and not external,(errors,external)
    page.close()
    print(width,'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320,390,1280):
            check(browser,width)
        browser.close()
