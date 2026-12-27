"""Офлайн-проверка заявки по дворам Коломны. Буфер обмена подменён."""
import argparse
from pathlib import Path
from urllib.parse import unquote_plus

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


def test(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 830}, reduced_motion='reduce')
    page.route('**/*', cat.offline)
    page.set_default_timeout(4500)
    errors, requests = [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda req: requests.append((req.method, req.url)))
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => window.draft = text}
    })""")
    page.goto(cat.HOST + '/geo/kolomna/')
    q = page.locator
    count, apply, selected = q('#ky-count'), q('#ky-apply'), q('#ky-selected')
    mode, model, shifts = q('#local-mode'), q('#local-lift-class'), q('#local-lift-shifts')
    token = 'ky-private-'
    copy_text = q('#order-copy-text')

    def draft():
        text = page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').requestSubmit();
            return window.draft;
        }""")
        assert text and text == copy_text.input_value()
        return text

    def privacy():
        urls = q('a[href]').evaluate_all('links => links.map(link => link.href)')
        urls.extend([page.url, *(url for _, url in requests)])
        assert all(token not in unquote_plus(url) for url in urls)
        assert not errors and {method for method, _ in requests} == {'GET'}, errors

    def screen(name, node):
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if shots:
            node.evaluate('e => window.scrollBy(0, e.getBoundingClientRect().top - 90)')
            page.screenshot(path=str(shots / f'kolomna-{name}-{width}.png'))

    def detached():
        assert selected.is_hidden() and not q('#ky-detail').input_value()
        assert not copy_text.input_value()
        assert token not in draft()

    assert q('#ky-panel.ym-hide-content').is_visible() and apply.is_disabled()
    q('#f-phone').fill('70000000000')
    q('#f-consent').check()
    mode.select_option('lift')
    model.select_option('28')
    shifts.select_option('2')
    assert '₽' in q('#local-total').inner_text()
    count.select_option('3')
    for i in (1, 2, 3):
        q(f'#ky-{i}-address').fill(f'{token}yard-{i}')
        assert apply.is_disabled()
        q(f'#ky-{i}-job').fill(f'Осмотр {i}')
        q(f'#ky-{i}-height').fill(str(i * 16))
        q(f'#ky-{i}-distance').fill(str(i - 1))
        q(f'#ky-{i}-access').fill(f'{token}gate-{i}')
        q(f'#ky-{i}-time').fill(f'{i} мая с 9 до 12')
        q(f'#ky-{i}-hours').fill(f'{i},5')
    for field, bad in [('height', '0'), ('distance', '-1'), ('hours', '1e2')]:
        control = q('#ky-3-' + field)
        previous = control.input_value()
        control.fill(bad)
        assert apply.is_disabled()
        control.fill(previous)
    screen('yards', q('#ky-panel'))
    apply.click()
    assert mode.input_value() == 'lift' and selected.is_visible()
    assert q('#ky-selected.ym-hide-content').is_visible()
    assert all(c.is_disabled() and not c.input_value() for c in [model, shifts])
    assert q('#local-lift-card').is_hidden()
    assert '₽' not in q('#local-total').inner_text()
    text = draft()
    for i in (1, 2, 3):
        address = f'{token}yard-{i}'
        assert text.count(address) == 1
        line = next(s for s in text.splitlines() if address in s)
        for part in (f'Осмотр {i}', f'{i * 16} м', f'{token}gate-{i}', f'{i} мая', f'{i},5 ч'):
            assert part in line, line
    screen('order', selected)
    privacy()

    count.select_option('2')
    detached()
    assert q('#ky-3').is_hidden() and not q('#ky-3-address').input_value()
    q('#ky-mode').select_option('both')
    apply.click()
    assert mode.input_value() == 'both'
    q('#local-crane-class').select_option('25')
    text = draft()
    assert 'Автокран 25 т' in text and token + 'yard-2' in text
    assert token + 'yard-3' not in text and token + 'gate-3' not in text
    privacy()
    q('#ky-remove').click()
    detached()
    assert model.is_enabled() and shifts.is_enabled()

    count.select_option('1')
    apply.click()
    assert token + 'yard-1' in draft()
    mode.select_option('crane')
    detached()
    assert not q('#ky-1-address').input_value()
    q('#ky-1-address').fill(token + 'last')
    q('#ky-1-job').fill('Балкон')
    apply.click()
    assert token + 'last' in draft()
    q('#f-order-area').fill('Истра')
    detached()
    assert apply.is_disabled() and not q('#ky-1-address').input_value()
    q('#f-order-area').fill('Коломна')
    assert apply.is_disabled() and token not in draft()
    privacy()
    page.close()
    print(width, 'Kolomna: yards 1-3, lift and crane, draft, removal, city switch and privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            test(browser, width, args.shots)
        browser.close()
