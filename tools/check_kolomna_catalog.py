"""Коломна из каталога. Офлайн-проверка ориентира и пожелания в черновике без отправки."""
import argparse
import csv
from pathlib import Path
from urllib.parse import unquote_plus

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


CITY = '/geo/kolomna/'
ROUTE = CITY + '#dvory-18'
PRIVATE = 'PRIVATE-YARD-75'
PHONE = '70000000000'


def run(browser, width, rate):
    page = browser.new_page(viewport={'width': width, 'height': 855}, is_mobile=width < 700,
                            has_touch=width < 700, reduced_motion='reduce', service_workers='block')
    page.context.route('**/*', cat.offline)
    page.set_default_timeout(6000)
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => window.draft = text}
    })""")
    errors, requests = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.context.on('request', lambda req: requests.append((req.method, req.url)))
    q = page.locator
    preference, count = q('#ky-preference'), q('#ky-count')
    model, shifts = q('#local-lift-class'), q('#local-lift-shifts')
    apply, detail = q('#ky-apply'), q('#ky-detail')

    def screen():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url

    def privacy():
        urls = q('a[href]').evaluate_all('links => links.map(a => a.href)')
        urls.extend([page.url, *(url for _, url in requests)])
        assert all(token not in unquote_plus(url) for url in urls for token in (PRIVATE, PHONE))
        assert not errors and {m for m, _ in requests} == {'GET'}, errors

    def check_draft(wanted):
        apply.click()
        assert all(c.is_disabled() and not c.input_value() for c in (model, shifts))
        assert '₽' not in q('#local-total').inner_text() and 'по запросу' in q('#local-summary').inner_text()
        # Вызывается только обработчик составления текста. Событие не отправляет форму.
        page.evaluate("""() => {
            window.draft = '';
            document.getElementById('orderForm').dispatchEvent(new Event('submit', {bubbles:true, cancelable:true}));
        }""")
        page.wait_for_function('!!window.draft')
        text = page.evaluate('window.draft')
        assert text == q('#order-copy-text').input_value() and detail.input_value() in text
        wishes = [line for line in text.splitlines() if 'Желаемый класс вышки' in line]
        if wanted:
            assert len(wishes) == 1 and f'— {wanted} м.' in wishes[0], text
        else:
            assert not wishes, text
        assert '₽' not in text and 'стоимость с учётом подачи и переездов' in text
        for i in (1, 2):
            for key in ('address', 'job', 'time'):
                assert text.count(q(f'#ky-{i}-{key}').input_value()) == 1
        assert 'высота — 21,5 м' in text and 'высота — 12 м' in text
        screen()
        privacy()

    page.goto(cat.HOST + '/avtovyshki/')
    link = q(f'a[href="{ROUTE}"]')
    assert link.count() == 1
    paragraph = ' '.join(link.locator('..').inner_text().split())
    assert all(f'{rate * n:,} ₽'.replace(',', ' ') in paragraph for n in (1, 2)), paragraph
    assert '18 м' in paragraph and 'Подачу и переезд считаем отдельно' in paragraph
    assert link.locator('xpath=preceding::h3[1]').inner_text() == 'Как сравнить выезды в Подмосковье'
    screen()
    link.click()
    page.wait_for_url(cat.HOST + ROUTE)
    assert q('#dvory-18').count() == 1 and q('#dvory').count() == 1
    assert q('#dvory-18').evaluate('e=>e.getBoundingClientRect().bottom>0 && e.getBoundingClientRect().top<innerHeight')
    assert count.input_value() == '2' and preference.input_value() == '18'
    assert q('#ky-mode').input_value() == 'lift' and q('#ky-3').is_hidden()
    assert '₽' not in preference.inner_text() and apply.is_disabled()
    assert not q('#ky-1-height').input_value() and not q('#ky-2-height').input_value()
    screen()
    q('#f-phone').fill(PHONE)
    q('#f-consent').check()
    q('#local-mode').select_option('lift')
    model.select_option('28')
    shifts.select_option('2')
    assert '₽' in q('#local-total').inner_text()
    for i in (1, 2):
        for key in ('address', 'job', 'time'):
            q(f'#ky-{i}-{key}').fill(f'{PRIVATE}-{key}-{i}')
        q(f'#ky-{i}-height').fill('21,5' if i == 1 else '12')
    check_draft('18')
    saved = detail.input_value()
    for pick, days, label in [('28','2','Вышка 28 м на две смены'), ('','short','Короткий выезд')]:
        q(f'[data-local-pick="{pick}"][data-shifts="{days}"]').first.click()
        assert label in q('#ky-notice').inner_text() and q('#ky-notice').is_visible()
        assert detail.input_value() == saved and preference.input_value() == '18'
        assert not model.input_value() and not shifts.input_value()
        screen()
        privacy()
    q('#ky-1-job').fill(PRIVATE + '-revised')
    assert not detail.input_value() and not q('#order-copy-text').input_value()
    assert q('#ky-notice').is_hidden()
    preference.select_option('28')
    page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}))")
    assert preference.input_value() == '28' and q('#ky-1-job').input_value() == PRIVATE + '-revised'
    check_draft('28')
    preference.select_option('')
    check_draft('')
    q('#f-order-area').fill('Истра')
    assert apply.is_disabled() and not detail.input_value() and not preference.input_value()
    privacy()

    for fragment in ('#dvory', '#dvory-18?height=45&yards=3', '#dvory-50'):
        page.goto('about:blank')
        page.goto(cat.HOST + CITY + fragment)
        assert count.input_value() == '1' and not preference.input_value()
    privacy()
    page.close()
    print(width, 'Kolomna: catalog rates, two yards, optional class, manual edits and privacy OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with (cat.ROOT / 'kran365-avtovyshki.csv').open(encoding='utf-8-sig', newline='') as src:
        rates = [int(row[2]) for row in csv.reader(src, delimiter=';') if row[1] == 'Автовышка 18 м']
    assert len(rates) == 1 and rates[0] > 0
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (360, 1366):
            run(chromium, size, rates[0])
        chromium.close()
