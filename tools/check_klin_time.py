"""Local checks for Klin. No live submission."""
import json
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

from check_catalog_order import HOST, ROOT, offline
from confirmed_shifts import LIFT, CRANE, offer
from klin import URL, FILE, FAQ


def check_page():
    page = BeautifulSoup((ROOT / FILE).read_text('utf8'), 'html.parser')
    assert page.select_one('link[rel=canonical]')['href'] == HOST + URL
    assert len(page.select('h1')) == 1
    ids = [x['id'] for x in page.select('[id]')]
    assert len(ids) == len(set(ids))
    for link in page.select('a[href]'):
        u = urlsplit(link['href'])
        if u.scheme:
            continue
        file = ROOT / u.path.lstrip('/') / 'index.html' if u.path else ROOT / FILE
        if not u.path.endswith('/') and u.path:
            file = ROOT / u.path.lstrip('/')
        assert file.exists(), file
        if u.fragment:
            anchor = u.fragment.split('?')[0]
            target = BeautifulSoup(file.read_text('utf8'), 'html.parser') if u.path else page
            assert target.find(id=anchor), (u.path, anchor)
    ld = {item['@type']: item for item in (json.loads(t.text) for t in page.select('script[type*="ld"]'))}
    assert ld['Service']['areaServed'] == 'Клин'
    assert ld['Service']['offers'] == [offer(LIFT), offer(CRANE)]
    assert len(ld['FAQPage']['mainEntity']) == len(FAQ)
    for f in ['avtovyshki/index.html', 'geo/moskovskaya-oblast/index.html','pricing.md','llms.txt','sitemap.xml']:
        assert URL in (ROOT / f).read_text('utf8'), f


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 820}, reduced_motion='reduce')
    page.route('**/*', offline)
    page.set_default_timeout(4000)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async x=>window.draft=x}})")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    q = page.locator
    page.goto(HOST + URL)
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    result = q('#klin-result').inner_text
    assert '7 ч 30 мин' in result() and 'не хватает 30 мин' in result() and 'запас 30 мин' in result()
    q('#klin-count').fill('1')
    q('#klin-job').fill('390')
    assert '7 ч — без запаса' in result() and 'Перестановки' not in result()
    q('#klin-job').fill('450')
    assert '8 ч — без запаса' in result()
    q('#klin-job').fill('451')
    assert '8 ч — не хватает 1 мин' in result()
    for value in ('', '0', '-1', '1.5'):
        q('#klin-job').fill(value)
        assert q('#klin-use').is_hidden()
    q('#klin-count').fill('4')
    q('#klin-job').fill('90')
    q('#klin-use').click()
    assert q('#klin-summary').is_visible()
    q('#f-phone').fill('70000000000')
    q('#f-consent').check(force=True)
    q('#klin-place').fill('Высоковск, к восьми')
    q('form button[type=submit]').click()
    page.wait_for_function("typeof window.draft === 'string'")
    draft = page.evaluate('window.draft')
    for s in ['Клин и округ', 'Автовышка', '7 ч 30 мин', 'Высоковск', '3 × 20 мин', HOST + URL]:
        assert s in draft, (width, s)
    q('#klin-job').fill('80')
    assert not q('#klin-summary').input_value() and not q('#order-copy-text').input_value()
    q('#klin-use').click()
    q('#klin-task').select_option(index=2)
    assert not q('#klin-summary').input_value() and q('#klin-plan').is_hidden()
    q('#klin-use').click()
    assert q('#klin-task').input_value() == 'Автокран и автовышка'
    q('#klin-remove').click()
    assert q('#klin-plan').is_hidden()
    for path, days in [(LIFT, 1), (LIFT, 2), (CRANE, 1)]:
        page.goto(HOST + URL)
        q(f'a[href^="{path}"][href$="shifts={days}"]').click()
        place = q('#f-platform-place' if path == LIFT else '#f-order-area')
        place.wait_for(state='visible')
        assert place.input_value() == 'Клин'
        count = q('#f-platform-shifts' if path == LIFT else '#kk-shifts')
        assert count.input_value() == str(days), (path, days, count.input_value())
    assert not errors, errors
    page.close()
    print(width, 'Klin, shift boundaries, order, city and term OK', flush=True)


if __name__ == '__main__':
    check_page()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
