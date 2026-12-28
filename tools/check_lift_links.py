"""Проверка передачи класса, срока и города в услуги вышек. Все переходы работают офлайн."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright
import check_catalog_order as catalog


CITIES = ('balashiha', 'pushkino', 'chekhov', 'elektrostal', 'istra', 'kotelniki', 'noginsk', 'serpuhov',
          'stupino', 'volokolamsk', 'domodedovo', 'korolev', 'lyubercy', 'mytishchi',
          'odincovo', 'reutov', 'shchelkovo')
SERVICES = {'/uslugi/avtovyshka-dlya-' + task + '/' for task in
            ('montazha-vyvesok', 'zameny-svetilnikov', 'ochistki-krysh-ot-snega')}


def run(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 855},
                            reduced_motion='reduce', service_workers='block')
    page.route('**/*', catalog.offline)
    page.set_default_timeout(4500)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    q = page.locator
    cls = q('#f-platform-class')

    def visit(path):
        page.goto(catalog.HOST + path)

    def links(selector='a[href^="/uslugi/avtovyshka-"]'):
        return q(selector).evaluate_all('links => links.map(a => a.href)')

    def check_url(url, **params):
        fragment = urlsplit(url).fragment.removeprefix('order?')
        assert parse_qs(fragment) == {k: [str(v)] for k, v in params.items()}, unquote(url)

    def follow(url, city, model, shifts=''):
        page.goto(url)
        assert q('#f-platform-place').input_value() == city, unquote(url)
        assert not q('#f-platform-address').input_value()
        assert cls.input_value() == (f'{model} м' if model else 'Подобрать по задаче'), unquote(url)
        short = shifts == 'short'
        assert q('#f-platform-short').is_checked() == short
        if not short:
            assert q('#f-platform-shifts').input_value() == shifts
        total = ' '.join(q('#platform-total').inner_text().split())
        if short or model in (50, None):
            assert '₽' not in total, (url, total)
        elif model == 21 and shifts == '2':
            assert '39 800' in total, total
        else:
            assert '₽' in total, (url, total)

    routes = 0
    for slug in CITIES:
        visit('/geo/' + slug + '/')
        q('.local-start [data-local-mode="lift"]').first.click()
        city = q('#f-order-area').input_value()
        q('#f-order-address').fill('Въезд 715')
        q('#local-lift-class').select_option('21')
        q('#local-lift-shifts').select_option('2')
        regular = links()
        assert regular, slug
        q('#local-lift-class').select_option('50')
        q('#local-lift-shifts').select_option('short')
        hourly = links()
        assert len(hourly) == len(regular)
        for url in regular:
            assert urlsplit(url).path in SERVICES, url
            check_url(url, place=city, shifts=2, height=21)
            follow(url, city, 21, '2')
            routes += 1
        for url in hourly:
            check_url(url, place=city, hours=0, height=50)
            follow(url, city, 50, 'short')

    visit('/avtovyshki/')
    cls.select_option(label='21 м')
    no_place = links()
    assert {urlsplit(url).path for url in no_place} == SERVICES
    q('#f-platform-place').fill('Химки')
    q('#f-platform-address').fill('Въезд 716')
    q('#f-platform-shifts').fill('2')
    point = q('#f-platform-height')
    point.evaluate("el => el.closest('details').open = true")
    point.fill('32')
    assert not q('#platform-check').is_hidden()
    need_review = links()
    point.fill('12')
    for url in links():
        check_url(url, place='Химки', shifts=2, height=21, review='height')
    for url in need_review:
        check_url(url, place='Химки', shifts=2, review='height')
        follow(url, 'Химки', None, '2')
    for url in no_place:
        check_url(url, height=21)
        follow(url, '', 21)
        cls.select_option(label='50 м')
        back = links('a[href^="/avtovyshki/#height="]')[0]
        check_url(back, height=50)
        follow(back, '', 50)

    for n in [18, 21, 28, 32, 40, 45, 50]:
        visit(f'/avtovyshki/{n}-metrov/')
        targets = links() + links('a[href^="/avtovyshki/#height="]')[:1]
        assert targets, n
        for url in targets:
            check_url(url, height=n)
            follow(url, '', n)
    assert not errors, errors
    print(width, len(CITIES), 'cities,', routes, 'links x 2 terms, 3 services and 7 height cards OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for size in (320, 1280):
            run(chromium, size)
        chromium.close()
