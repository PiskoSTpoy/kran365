"""Автовышки. Локальная проверка без сети и отправки заявок.

Без параметров проверяется временная копия всех восьми страниц.
--root указывает на уже сгенерированный сайт со скриптами и стилями.
"""
import argparse
import json
import shutil
import tempfile
from pathlib import Path
from urllib.parse import quote, unquote

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import build_pages
import check_catalog_order as catalog
import platform_order


ROOT = Path(__file__).resolve().parents[1]
RATES = dict(build_pages.VYSHKI)
PAGES = {None: 'avtovyshki/index.html'}
PAGES.update({h: f'avtovyshki/{h}-metrov/index.html' for h in RATES})


def stage(dest):
    (dest / 'assets').mkdir()
    for name in ['app.js', 'style.css', 'pages.css', 'platform-quote.css', 'lift-terms.css',
                 'platform-quote.js', 'platform-order.css', 'platform-order.js']:
        shutil.copyfile(ROOT / 'assets' / name, dest / 'assets' / name)
    for height, path in PAGES.items():
        html = (ROOT / path).read_text('utf8')
        if 'id="f-platform-place"' not in html:
            html = platform_order.enhance(html, height, RATES)
        (dest / path).parent.mkdir(parents=True, exist_ok=True)
        (dest / path).write_text(html, encoding='utf8')


def url(h):
    return catalog.HOST + '/' + PAGES[h].removesuffix('index.html')


def check_markup(root):
    for h, path in PAGES.items():
        soup = BeautifulSoup((root / path).read_text('utf8'), 'html.parser')
        ids = [el['id'] for el in soup.select('[id]')]
        assert len(ids) == len(set(ids)), path
        assert soup.select_one('link[rel=canonical]')['href'] == url(h)
        for script in soup.select('script[type="application/ld+json"]'):
            json.loads(script.string)
        assert soup.select_one('#orderForm #f-platform-place')
        assert soup.select_one('#orderForm #f-platform-address')
        assert soup.select_one('#orderForm #f-platform-time')
        assert soup.select_one('#orderForm #f-platform-estimate')
        options = soup.select('#f-platform-class option[data-rate]')
        assert {int(o.get_text().split()[0]): int(o['data-rate'] or 0) or None
                for o in options} == RATES
        assert [o.get_text() for o in options if o.has_attr('selected')] == ([f'{h} м'] if h else [])
        assert soup.select_one('main a[href^="tel:"]')
        scripts = [s['src'].split('?')[0] for s in soup.select('script[src]')]
        assert scripts.index('/assets/platform-quote.js') < scripts.index('/assets/platform-order.js')


def check_browser(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 864})
    errors = []
    page.set_default_timeout(4000)
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.route('**/*', catalog.offline)
    page.add_init_script("""
      Object.defineProperty(navigator, 'clipboard', {value: {writeText: async s => window.draft=s}});
    """)
    field = page.locator
    town = 'Сергиев Посад'
    place = field('#f-platform-place')
    address = field('#f-platform-address')
    shifts = field('#f-platform-shifts')
    select = field('#f-platform-class')
    short = field('#f-platform-short')
    total = field('#platform-total')

    def copy():
        page.evaluate('window.draft = null')
        field('#orderForm button[type=submit]').evaluate('el=>el.click()')
        msg = page.evaluate('window.draft')
        if msg:
            assert msg == field('#order-copy-text').input_value()
            assert field('[data-order-next] a[href^="https://t.me/"]').is_visible()
        return msg

    for h in PAGES:
        page.goto(url(h) + '#order?place=' + quote(town))
        assert place.input_value() == town
        assert field('#order').evaluate('e=>e.getBoundingClientRect().top<innerHeight')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), (h, width)
        assert select.input_value() == (f'{h} м' if h else 'Подобрать по задаче')
        field('#f-phone').fill('70000000000')
        field('#f-comment').fill('Вывеска')
        field('#f-platform-time').fill('10 января, 9 утра')
        address.fill('КПП 3')
        shifts.fill('2')
        assert copy() is None
        field('#f-consent').evaluate('e=>e.checked=true')
        msg = copy()
        for token in [town, 'КПП 3', 'Вывеска', '10 января, 9 утра', 'Число смен: 2', url(h)]:
            assert msg.count(token) == 1, (token, msg)
        if RATES.get(h):
            expected = f'{RATES[h] * 2:,}'.replace(',', ' ') + ' ₽'
            assert expected in msg.replace('\xa0', ' '), msg
            assert total.inner_text() in msg
        elif h:
            assert 'уточним' in msg and '₽' not in msg, msg
        else:
            assert 'Расчёт смен' not in msg
        duration = field('#f-platform-duration')
        assert not duration.is_visible()
        compare = field('#f-short-compare')
        assert not compare.is_visible()
        if h is None:
            field('[data-hour-plan="1 час"]').click()
            assert short.is_checked() and duration.input_value() == '1 час'
            for n in (2, 3, 4):
                field(f'[data-hour-plan="{n} часа"]').click()
                assert short.is_checked() and duration.input_value() == f'{n} часа'
                assert field('#f-platform-time').input_value() == '10 января, 9 утра'
        else:
            short.check()
        assert duration.is_visible()
        duration.select_option(label='3 часа')
        hourly = copy()
        assert 'Планируемая работа: 3 часа' in hourly
        assert 'Несколько часов' in hourly and '₽' not in hourly and 'Число смен' not in hourly
        compare.check()
        both = copy()
        assert both.count('Сравнение сроков') == 1 and 'на полную смену' in both
        assert '₽' not in both and 'Число смен' not in both
        if h in (45, 50):
            select.select_option(label='Сравнить 45 и 50 м')
            assert not compare.is_visible() and 'Сравнение сроков' not in copy()
            select.select_option(label=f'{h} м')
            compare.check()
        short.uncheck()
        assert not compare.is_visible() and 'Сравнение сроков' not in copy()
        assert not duration.is_visible() and 'Планируемая работа' not in copy()
        shifts.fill('1.5')
        assert copy() is None and shifts.get_attribute('aria-invalid') == 'true'
        shifts.fill('3')
        select.select_option(label='45 м')
        assert '112 260' in copy().replace('\xa0', ' ')
        select.select_option(label='50 м')
        assert '₽' not in copy()
        assert not errors, errors

    # Явный срок из ценовой таблицы заменяет предыдущий почасовой выбор.
    page.goto(url(None) + '#order?place=' + quote(town) + '&hours=3')
    address.fill('Личный адрес 824')
    field('#f-phone').fill('70000000000')
    district_links = field('a[href^="/geo/moskovskaya-oblast/#okruga"]')
    assert district_links.count() >= 2
    for entry in district_links.all():
        assert unquote(entry.get_attribute('href')) == f'/geo/moskovskaya-oblast/#okruga?place={town}&hours=3'
    table = field('.lift-terms')
    assert table.evaluate('e=>e.getBoundingClientRect().right<=innerWidth+1')
    assert field('.lift-terms [data-term]').count() == 3 * len(RATES)
    for h, rate in RATES.items():
        for n in (1, 2, 3):
            link = field(f'.lift-terms a[data-term="{n}"][href^="/avtovyshki/{h}-metrov/"]')
            href = link.get_attribute('href')
            assert unquote(href) == f'/avtovyshki/{h}-metrov/#order?place={town}&shifts={n}'
            expected = f'{n*rate:,} ₽'.replace(',', ' ') if rate else 'По запросу'
            assert ' '.join(link.inner_text().split()) == expected
    field('.lift-terms a[data-term="3"][href^="/avtovyshki/28-metrov/"]').click()
    page.wait_for_url('**/avtovyshki/28-metrov/#order?**')
    assert shifts.input_value() == '3' and place.input_value() == town
    assert not short.is_checked() and not address.input_value()
    assert '63 900' in ' '.join(total.inner_text().split())

    # Сравнение на одном сроке. Переход на другую высоту меняет ставку,
    # но не должен сбросить число смен, город и режим короткого заказа.
    page.goto(url(28) + '#order?place=' + quote('Одинцово') + '&shifts=3')
    assert shifts.input_value() == '3'
    address.fill('КПП 22')
    field('#f-phone').fill('70000000000')
    field('#f-comment').fill('Встреча у входа')
    field('#f-platform-time').fill('12 октября')
    target = field('a[href^="/avtovyshki/32-metrov/"]').first
    assert unquote(target.get_attribute('href')) == '/avtovyshki/32-metrov/#place=Одинцово&shifts=3'
    target.click()
    page.wait_for_url('**/avtovyshki/32-metrov/**')
    assert place.input_value() == 'Одинцово' and shifts.input_value() == '3'
    assert select.input_value() == '32 м' and not short.is_checked()
    assert '71 640' in total.inner_text().replace('\xa0', ' ')
    for selector in ('#f-platform-address', '#f-phone', '#f-platform-time', '#f-comment'):
        assert not field(selector).input_value(), selector
    short.check()
    duration.select_option(label='3 часа')
    home = field('a[href^="/avtovyshki/#place="]').first
    assert unquote(home.get_attribute('href')) == '/avtovyshki/#place=Одинцово&hours=3&height=32'
    home.click()
    page.wait_for_url('**/avtovyshki/#place=**')
    assert short.is_checked() and duration.input_value() == '3 часа'
    assert select.input_value() == '32 м' and not field('#f-platform-estimate').input_value()
    region = field('a[href^="/geo/moskovskaya-oblast/#"]').first
    assert unquote(region.get_attribute('href')).endswith('#mo-32m?place=Одинцово&hours=3')
    comparison = field('a[href^="/avtovyshki/45-metrov/#sravnenie-smen"]').first
    comparison.click()
    page.wait_for_url('**/avtovyshki/45-metrov/#sravnenie-smen**')
    assert select.input_value() == '45 м' and duration.input_value() == '3 часа'
    assert field('#sravnenie-smen').evaluate('e=>e.getBoundingClientRect().top<innerHeight')
    short.uncheck()
    shifts.fill('1.5')
    place.fill('Частный адрес дома')
    assert field('a[href^="/avtovyshki/32-metrov/"]').first.get_attribute('href') == '/avtovyshki/32-metrov/'
    shifts.fill('4')
    only_term = field('a[href^="/avtovyshki/50-metrov/"]').first
    assert only_term.get_attribute('href') == '/avtovyshki/50-metrov/#shifts=4'
    only_term.click()
    page.wait_for_url('**/avtovyshki/50-metrov/**')
    assert shifts.input_value() == '4' and '₽' not in total.inner_text()
    assert not place.input_value()
    page.goto(url(21) + '#hours=8&shifts=0&height=50')
    assert select.input_value() == '21 м' and not short.is_checked() and not shifts.input_value()
    page.goto(url(None) + '#order?hours=2&height=9999')
    assert short.is_checked() and duration.input_value() == '2 часа'
    assert select.input_value() == 'Подобрать по задаче'
    page.goto(url(18))
    page.goto(url(None))
    assert not place.input_value()
    place.fill('Орехово-Зуево')
    address.fill('Частный адрес')
    field('#f-phone').fill('70000000000')
    link = field('a[href^="/avtovyshki/45-metrov/"]').first
    assert unquote(link.get_attribute('href')) == '/avtovyshki/45-metrov/#place=Орехово-Зуево'
    link.click()
    page.wait_for_url('**/avtovyshki/45-metrov/**')
    assert place.input_value() == 'Орехово-Зуево' and not address.input_value()
    assert not field('#f-phone').input_value() and select.input_value() == '45 м'
    address.fill('КПП 1')
    page.goto(url(45) + '#order?place=' + quote('Балашиха'))
    page.wait_for_function("document.getElementById('f-platform-place').value==='Балашиха'")
    assert not address.input_value()
    address.fill('Старый адрес')
    place.fill('Раменское')
    assert not address.input_value()
    place.fill('Раменское, Ленина 12, квартира 23')
    assert not field('a[href*="#place="]').count()
    for bad in ['<img src=x onerror=alert(1)>', 'Щёлково\nТелефон', 'я' * 71, 'город 70000000000']:
        page.goto(url(None) + '#order?place=' + quote(bad))
        assert not place.input_value() and not field('img[src="x"]').count()
        assert not field('a[href*="#place="]').count()
    assert not errors, errors
    page.close()
    print(width, 'OK', len(PAGES), 'pages')


def run(root):
    catalog.ROOT = root.resolve()
    check_markup(root)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (360, 1280):
            check_browser(browser, width)
        browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path)
    args = parser.parse_args()
    if args.root:
        run(args.root)
    else:
        with tempfile.TemporaryDirectory() as folder:
            stage(Path(folder))
            run(Path(folder))
