"""Проверка локальной копии Рузского маршрута. Любые внешние запросы запрещены."""
from argparse import ArgumentParser
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit
from playwright.sync_api import sync_playwright

HOST = 'https://kran365.ru'
REGION = '/geo/moskovskaya-oblast/'
RUZA = '/geo/ruza/'
LIGHT = '/uslugi/avtovyshka-dlya-zameny-svetilnikov/'
TOWNS = ('Руза', 'Старая Руза', 'посёлок Дорохово')
TYPES = {'.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript'}


def run(browser, root, width, check_switch=False):
    errors = []
    ctx = browser.new_context(viewport={'width': width, 'height': 840},
                              reduced_motion='reduce', service_workers='block')
    def intercept(route):
        req = route.request
        u = urlsplit(req.url)
        if req.method != 'GET':
            errors.append(req.method)
            return route.abort()
        file = (root / u.path.lstrip('/') / 'index.html' if u.path.endswith('/')
                else root / u.path.lstrip('/')).resolve()
        if u.hostname != 'kran365.ru' or file.suffix not in TYPES or root not in file.parents:
            return route.abort()
        if not file.is_file():
            errors.append(str(file))
            return route.abort()
        route.fulfill(path=file, content_type=TYPES[file.suffix] + '; charset=utf-8')
    ctx.route('**/*', intercept)
    ctx.add_init_script("""Object.defineProperty(navigator, 'clipboard',
      {value: {writeText: async text => window.savedDraft = text}});""")
    page = ctx.new_page()
    page.set_default_timeout(6000)
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    q = page.locator

    def layout():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
        assert not errors, errors

    def follow(selector, path):
        link = q(selector).first
        url = link.evaluate('a=>a.href')
        assert urlsplit(url).path == path and '91711' not in unquote(url), url
        link.click()
        page.wait_for_url(url)
        page.wait_for_load_state()
        layout()

    def draft(*lines):
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('e=>e.checked=true')
        msg = page.evaluate("""() => {
          window.savedDraft = '';
          document.getElementById('orderForm').requestSubmit();
          return window.savedDraft;
        }""").replace('\xa0', ' ')
        for line in lines:
            assert line in msg.splitlines(), (line, msg)
        assert msg and q('#order-copy-text').input_value().replace('\xa0', ' ') == msg
        return msg

    def picked(name, height, count):
        assert q('#f-platform-place').input_value() == name, page.url
        assert q('#f-platform-class').input_value() == str(height) + ' м', page.url
        assert q('#f-platform-shifts').input_value() == str(count), page.url
        if urlsplit(page.url).path == RUZA:
            assert q('#ruza-town').input_value() == name
            assert name in q('#ruza-status').inner_text()

    for name, size, days in zip(TOWNS, (18, 21, 28), (1, 2, 2)):
        page.goto(HOST + REGION)
        q('#mo-query').fill(name)
        row = q('#mo-46566000')
        if name == TOWNS[0]:
            row.locator('[data-mo-pick]').click()
        else:
            row.get_by_role('button', name=name, exact=True).click()
        q('#mo-both').click()
        q('#mo-metres').select_option('28')
        q('#mo-period').fill('3')
        follow('#mo-ruza', RUZA)
        picked(name, 28, 3)
        cell = q(f'[data-ruza-height="{size}"][data-ruza-days="{days}"]')
        amount = cell.inner_text().replace('\xa0', ' ').removeprefix('от ')
        cell.click()
        picked(name, size, days)
        q('#f-platform-address').fill('Въезд 91711')
        q('#ruza-section').fill('Опора 91711')
        details = ('Место подачи: ' + name, f'Класс автовышки: {size} м', f'Число смен: {days}')
        msg = draft(*details, 'Участок работ: Опора 91711', 'Адрес и въезд: Въезд 91711')
        assert amount in msg, (amount, msg)
        follow(f'a[href^="{LIGHT}"]', LIGHT)
        picked(name, size, days)
        assert '91711' not in draft(*details)
        follow('a[data-ruza-towns]', RUZA)
        picked(name, size, days)
        assert '91711' not in draft(*details)
        print(width, name, size, days, amount, 'OK', flush=True)

    page.goto(HOST + RUZA)
    assert q('#f-platform-place').input_value() == 'Руза'
    q('#ruza-section').fill('Опора 91711')
    q('#f-platform-address').fill('Ворота 91711')
    q('#ruza-town').select_option(TOWNS[1])
    assert q('#f-platform-place').input_value() == TOWNS[1]
    assert not q('#ruza-section').input_value() and not q('#f-platform-address').input_value()
    q('#ruza-town').select_option('')
    assert q('#f-platform-place').input_value() == ''
    q('#f-platform-place').fill('Дорохово')
    assert 'посёлок Дорохово' in q('#platform-place-hint').inner_text()
    manual = 'деревня Дорохово, объект 91711'
    q('#f-platform-place').fill(manual)
    q('#f-platform-shifts').fill('2')
    assert not q('#ruza-town').input_value()
    draft('Место подачи: ' + manual)
    follow(f'a[href^="{LIGHT}"]', LIGHT)
    assert not q('#f-platform-place').input_value()
    assert q('#f-platform-shifts').input_value() == '2'
    assert not errors, errors
    print(width, 'manual entry, privacy and reset OK', flush=True)
    if check_switch:
        page.goto(HOST + RUZA + '#order?place=' + quote(TOWNS[1]) + '&shifts=2&height=21')
        picked(TOWNS[1], 21, 2)
        q('#f-platform-place').fill('Дорохово')
        q('#ruza-town').select_option(TOWNS[2])
        picked(TOWNS[2], 21, 2)
        layout()
        assert 'Уточните, пожалуйста, тип' not in q('#platform-place-hint').inner_text()
        args = parse_qs(urlsplit(page.url).fragment.partition('?')[2])
        assert args['place'] == [TOWNS[2]], page.url
        if 'place' in args:
            page.reload()
            picked(TOWNS[2], 21, 2)
        assert not errors, errors
        print(width, 'changed town, hint and URL OK', flush=True)
    ctx.close()


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            run(browser, root, width, True)
        browser.close()
