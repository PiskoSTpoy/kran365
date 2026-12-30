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
AC_SERVICE = '/uslugi/avtovyshka-dlya-montazha-kondicionerov/'
AC_SOURCES = {'/avtovyshki/', '/avtovyshki/18-metrov/', '/avtovyshki/28-metrov/', '/geo/moskva/'}
FIXED_PLANS = {
    'korolev': [{'height': 28, 'shifts': 1}, {'height': 28, 'hours': 3, 'two': 1},
                {'height': 28, 'shifts': 1, 'two': 1}],
    'reutov': [{'hours': 2, 'two': 1}],
}


def service_links(page):
    """Форма для кондиционеров принимает собственные данные по точкам на фасаде."""
    urls = page.locator('a[href^="/uslugi/avtovyshka-"]').evaluate_all('links => links.map(a => a.href)')
    paths = [urlsplit(url).path for url in urls]
    source = urlsplit(page.url).path
    if source in AC_SOURCES | {'/geo/reutov/', '/geo/balashiha/'}:
        assert paths.count(AC_SERVICE) == 1, (page.url, urls)
    for path, url in zip(paths, urls):
        if path == AC_SERVICE:
            if source == '/geo/balashiha/':
                assert url == catalog.HOST + AC_SERVICE + '#dve-steny', unquote(url)
            elif source == '/geo/reutov/':
                term = page.locator('#local-lift-shifts').input_value()
                height = page.locator('#local-lift-class').input_value()
                expected = {'place': ['Реутов'], 'height': [height]}
                expected.update({'hours': ['0']} if term == 'short' else {'shifts': [term]})
                assert url.startswith(catalog.HOST + AC_SERVICE + '#order?')
                assert parse_qs(urlsplit(url).fragment[6:], keep_blank_values=True) == expected, unquote(url)
            else:
                assert url == catalog.HOST + AC_SERVICE, unquote(url)
        else:
            assert path in SERVICES, unquote(url)
    return [url for url in urls if urlsplit(url).path != AC_SERVICE]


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

    def links(selector=None):
        if selector is None:
            return service_links(page)
        return q(selector).evaluate_all('links => links.map(a => a.href)')

    def check_url(url, **params):
        parts = urlsplit(url)
        assert not parts.query, unquote(url)
        fragment = parts.fragment.removeprefix('order?')
        assert parse_qs(fragment, keep_blank_values=True) == {k: [str(v)] for k, v in params.items()}, unquote(url)

    def follow(url, city, model, shifts='', *, two=False):
        # Ссылки на один и тот же путь различаются фрагментом. Каждый переход
        # из исходной страницы должен начинаться с новой формы услуги.
        if urlsplit(page.url).path == urlsplit(url).path:
            page.goto('about:blank')
        page.goto(url)
        assert q('#f-platform-place').input_value() == city, unquote(url)
        assert not q('#f-platform-address').input_value()
        assert cls.input_value() == (f'{model} м' if model else 'Подобрать по задаче'), unquote(url)
        short = shifts == 'short'
        if q('#f-platform-two').count():
            assert q('#f-platform-two').is_checked() == two, unquote(url)
        assert q('#f-platform-short').is_checked() == short
        if not short:
            assert q('#f-platform-shifts').input_value() == shifts
        total = ' '.join(q('#platform-total').inner_text().split())
        if short or two or model in (50, None):
            assert '₽' not in total, (url, total)
        elif model == 21 and shifts == '2':
            assert '39 800' in total, total
        else:
            assert '₽' in total, (url, total)

    def city_links(slug, city):
        # В готовом примере сохраняют срок и количество машин, меняется только город.
        urls = links()
        fixed = links('a[data-lift-plan][href^="/uslugi/avtovyshka-"]')
        plans = FIXED_PLANS.get(slug, [])
        assert len(fixed) == len(plans), (slug, fixed)
        for url, plan in zip(fixed, plans):
            assert urlsplit(url).path == '/uslugi/avtovyshka-dlya-montazha-vyvesok/', url
            check_url(url, place=city, **plan)
            urls.remove(url)
        return urls, fixed

    routes = 0
    for slug in CITIES:
        visit('/geo/' + slug + '/')
        q('.local-start [data-local-mode="lift"]').first.click()
        city = q('#f-order-area').input_value()
        q('#f-order-address').fill('Въезд 715')
        q('#local-lift-class').select_option('21')
        q('#local-lift-shifts').select_option('2')
        regular, fixed = city_links(slug, city)
        assert regular, slug
        q('#local-lift-class').select_option('50')
        q('#local-lift-shifts').select_option('short')
        hourly, short_fixed = city_links(slug, city)
        assert fixed == short_fixed
        assert len(hourly) == len(regular)
        for url, plan in zip(fixed, FIXED_PLANS.get(slug, [])):
            follow(url, city, plan.get('height'), str(plan.get('shifts', 'short')), two=bool(plan.get('two')))
            assert q('#f-platform-two').is_checked() == bool(plan.get('two'))
            if 'hours' in plan:
                assert q('#f-platform-duration').evaluate('e => e.selectedIndex') == plan['hours']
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
    print(width, len(CITIES), 'cities,', routes, 'links x 2 terms, 3 services, isolated AC form and 7 height cards OK')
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
