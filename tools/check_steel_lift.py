"""Смета на металлоконструкции и ангар. Все обращения перехватываются локально."""
import argparse
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
import check_catalog_order as catalog


def check(browser, slug, width, screenshot=None):
    page = browser.new_page(viewport={'width': width, 'height': 830}, service_workers='block')
    page.set_default_timeout(5000)
    errors, requests = [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda req: requests.append((req.method, unquote(req.url))))
    page.route('**/*', catalog.offline)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>window.draft=s}})")
    page.goto(catalog.HOST + '/uslugi/' + slug + '/')
    q = page.locator

    def draft():
        page.evaluate('window.draft=null')
        q('#orderForm button[type=submit]').evaluate('el=>el.click()')
        value = page.evaluate('window.draft')
        assert value and value == q('#order-copy-text').input_value()
        return value.replace('\xa0', ' ')

    assert q('h1').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    if screenshot:
        page.screenshot(path=str(screenshot / f'{slug}-start-{width}.png'))
    q('a[href="#steel-budget"]').first.click()
    assert q('#steel-budget').is_visible()
    q('#f-phone').fill('70000000000')
    q('#f-comment').fill('Каркас 397')
    q('#f-consent').evaluate('el=>el.checked=true')
    q('#steel-list [data-rows] input').first.fill('Элемент 847')
    assert 'Элемент 847' in draft() and '₽' not in draft()
    stages = q('[data-stage]')
    stage = stages.last
    stage.locator('select').select_option(label='32 т')
    stage.locator('input').fill('2')
    weight = q('#steel-batch')
    weight.fill('20')
    assert '55 740 ₽' in draft() and '2 787 ₽/т' in draft()
    lift = q('#roof-lift')
    shifts = q('#roof-lift-shifts')
    lift.select_option('28')
    assert '₽' not in draft()
    shifts.select_option('2')
    q('#roof-lift-point').fill('Секция 527')
    for field, value in [('height','16,5'), ('load','300'), ('distance','13'), ('other','10')]:
        q('#roof-lift-'+field).fill(value)
    detail = draft()
    for line in ('Высота узла крепления, м — 16,5', 'Нагрузка в люльке, кг — 300',
                 'От первой стоянки, м — 13', 'От второй стоянки, м — 10', 'Сравнить две стоянки'):
        assert detail.count(line) == 1, detail
    q('#roof-lift-other').fill('')
    assert 'Сравнить две стоянки' not in draft()
    q('#roof-lift-other').fill('10')
    stage.locator('input').fill('1')
    weight.fill('10,0')
    text = draft()
    assert '70 470 ₽' in text and '2 787 ₽/т' in text and 'Секция 527' in text, text
    assert 'Элемент 847' in text and 'кровл' not in text.lower()
    if screenshot:
        page.evaluate("document.documentElement.style.scrollBehavior='auto'")
        q('#roof-lift').evaluate("el=>el.closest('fieldset').scrollIntoView({block:'start',behavior:'instant'})")
        page.evaluate('window.scrollBy({top:-76,behavior:"instant"})')
        page.screenshot(path=str(screenshot / f'{slug}-budget-{width}.png'))
    shifts.select_option('3')
    assert '91 770 ₽' in draft()
    q('[data-joint-shift]').check()
    assert 'Общая смена' in draft() and '91 770 ₽' in draft()
    shifts.select_option('hours')
    assert '₽' not in draft() and 'несколько часов' in draft()
    lift.select_option('match')
    shifts.select_option('2')
    inquiry = draft()
    assert '₽' not in inquiry and 'нужен подбор' in inquiry and 'Сравнить две стоянки' in inquiry
    lift.select_option('')
    crane_only = draft()
    assert 'Секция 527' not in crane_only and '27 870 ₽' in crane_only
    assert 'Нагрузка в люльке' not in crane_only and 'От первой стоянки' not in crane_only
    for bad in ('0', '-1', '2e1', '2.4.5'):
        weight.fill(bad)
        assert '₽/т' not in draft() and weight.get_attribute('aria-invalid') == 'true'
    q('[data-reset-budget]').click()
    assert '₽' not in draft() and 'Элемент 847' in draft() and not weight.input_value()
    assert not q('#roof-lift-point').input_value()
    assert q('[data-lift-spec]').evaluate_all("fields => fields.length === 4 && fields.every(f=>!f.value)")
    lift.select_option('28')
    shifts.select_option('1')
    assert 'Только вышка — 21 300 ₽' in draft(), draft()
    q('[data-reset-budget]').click()
    assert q('[data-add-columns]').is_hidden()
    assert 'Элемент 847' in draft()
    stage.locator('select').select_option(label='25 т')
    stage.locator('input').fill('2')
    weight.fill('20')
    exact = draft()
    assert 'За смены — 47 760 ₽' in exact and 'дорожный, 8 часов' in exact, exact
    assert 'аренда крана — 47 760 ₽' in exact
    lift.select_option('28')
    shifts.select_option('2')
    exact = draft()
    assert 'Кран и вышка вместе — 90 360 ₽' in exact and '28 м по 8 часов' in exact, exact
    stage.locator('select').select_option(label='32 т')
    assert 'Кран и вышка вместе от 98 340 ₽' in draft()
    stage.locator('select').select_option(label='25 т')
    lift.select_option('32')
    assert 'Кран и вышка вместе от 95 520 ₽' in draft()
    q('[data-reset-budget]').click()
    q('#steel-list [data-rows] input').first.fill('')
    q('[data-add-columns]').click()
    rows = q('#steel-list [data-rows] fieldset')
    assert rows.count() == 3 and q('[data-add-columns]').is_hidden()
    for i, name in enumerate(('Колонна', 'Колонна', 'Ферма')):
        inputs = rows.nth(i).locator('input')
        assert inputs.evaluate_all('a=>a.map(x=>x.value)') == [name]+['']*11
        inputs.nth(0).fill(name + ' ' + str(1300+i))
    assert 'Колонна 1300' in draft() and 'Ферма 1302' in draft()
    rows.nth(1).locator('button').click()
    assert 'Колонна 1301' not in draft()
    q('[data-undo]').click()
    assert 'Колонна 1301' in draft() and '₽' not in draft()
    import csv
    with page.expect_download() as event:
        q('[data-save]').click()
    with event.value.path().open(encoding='utf-8-sig', newline='') as f:
        table = list(csv.reader(f, delimiter=';'))
    assert len(table)==4 and all(len(r)==12 for r in table)
    assert [r[0] for r in table[1:]] == ['Колонна 1300','Колонна 1301','Ферма 1302']
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors, errors
    urls = [unquote(url) for url in q('a[href]').evaluate_all('links=>links.map(a=>a.href)')]
    assert all(m == 'GET' for m, _ in requests)
    assert not any(v in u for u in urls + [url for _, url in requests] for v in ('Каркас 397','Элемент 847','Секция 527','Колонна 1301','Ферма 1302'))
    page.close()
    print(slug, width, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    catalog.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for slug in ('montazh-metallokonstrukciy','montazh-angara'):
            for width in (320, 390, 1280):
                check(browser, slug, width, args.screenshots)
        browser.close()
