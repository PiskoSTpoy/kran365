"""Проверка учёта нажатий на контакты КРАН365 без сети и отправки заявок."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


CRANE = "Автокран"
LIFT = "Автовышка"
REGION = "Город или область"
LOCAL = {"sergiev-posad", "noginsk", "dmitrov", "kotelniki", "vidnoe", "istra", "balashiha", "mytishchi", "pushkino", "domodedovo", "podolsk", "korolev", "shchelkovo", "himki", "krasnogorsk", "lyubercy", "odincovo", "ramenskoe", "reutov",
         "chekhov", "stupino", "solnechnogorsk", "kolomna", "zhukovskiy",
         "volokolamsk", "mozhaysk", "serpuhov", "kashira", "elektrostal", "pavlovskiy-posad"}
CALCULATORS = {"himki", "balashiha", "moskovskaya-oblast", "mytishchi", "podolsk", "pushkino", "shchelkovo"}
CITIES = LOCAL | CALCULATORS | {"moskva", "domodedovo"}
CONTACTS = {
    "tel:+79055535869": "Нажатие на телефон",
    "https://t.me/usdctrc2o": "Переход в Telegram",
    "https://wa.me/79055535869": "Переход в WhatsApp",
}
OTHER = [
    "tel:+70000000000", "https://t.me/other", "https://wa.me/70000000000",
    "https://t.me.example.org/usdctrc2o", "https://wa.me.example.org/79055535869",
]

# Подмена устанавливается до загрузки сайта. Перехват в capture не мешает всплытию клика.
INIT = """
window.calls = [];
window.ym = (...args) => window.calls.push(args);
window.addEventListener('click', event => event.preventDefault(), true);
window.addEventListener('submit', event => event.preventDefault(), true);
"""

PROBE = """
({company, other}) => {
  document.querySelector('#f-phone').value = '+7 (000) 000-00-00';
  document.querySelector('#f-comment').value = 'Тестовое поле 761';
  function tap(a) {
    window.calls = [];
    const event = new MouseEvent('click', {bubbles:true, cancelable:true});
    (a.querySelector('svg') || a).dispatchEvent(event);
    if (!event.defaultPrevented) throw new Error('Переход не заблокирован');
    return [a.href, window.calls];
  }
  const links = [...document.querySelectorAll('a[href]')].filter(a => company.includes(a.href));
  const results = links.map(tap);
  for (const href of other) {
    const a = document.createElement('a');
    a.href = href;
    document.body.append(a);
    results.push(tap(a));
    a.remove();
  }
  return results;
}
"""


def verify(page, section):
    url = page.url
    clicked = page.evaluate(PROBE, {"company": list(CONTACTS), "other": OTHER})
    assert set(CONTACTS) <= {link for link, _ in clicked}, url
    for link, calls in clicked:
        expected = []
        if link in CONTACTS and section:
            expected = [[111188532, "params", {"Аренда техники": {section: CONTACTS[link]}}]]
        assert calls == expected, (url, section, link, calls)
    assert page.url == url


def verify_budget(page):
    assert page.locator("#orderForm textarea[data-lift-detail]").evaluate_all("""
        fields => fields.length === 2 && fields.every(field =>
            field.classList.contains('ym-disable-keys') && field.closest('.ym-hide-content'))
    """), page.url
    page.evaluate("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => { window.draft = text; }}
    })""")

    def check_selection(section):
        verify(page, section)
        page.evaluate("""() => {
            window.calls = [];
            window.draft = '';
            document.getElementById('f-consent').checked = true;
            document.getElementById('orderForm').requestSubmit();
        }""")
        page.wait_for_function("window.calls.length > 0")
        assert page.evaluate("window.calls") == [
            [111188532, "params", {"Аренда техники": {section: "Заявка скопирована"}}]
        ], (page.url, section)
        assert ("Автовышка 28 м" in page.evaluate("window.draft")) == (section != CRANE), page.url

    lift = page.locator("#roof-lift")
    lift.select_option("28")
    page.locator("#roof-lift-shifts").select_option("2")
    check_selection(LIFT)
    page.locator("#steel-budget [data-stage] select").first.select_option(label="32 т")
    page.locator("#steel-budget [data-stage] input").first.fill("1")
    check_selection("Автокран и автовышка")
    lift.select_option(index=0)
    check_selection(CRANE)


def run(browser, root):
    catalog.ROOT = root
    context = browser.new_context(viewport={"width": 390, "height": 860},
                                  service_workers="block", reduced_motion="reduce")
    context.route("**/*", catalog.offline)
    context.add_init_script(INIT)
    page = context.new_page()
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))

    def visit(route):
        assert (root / route.strip("/") / "index.html").is_file(), route
        page.goto(catalog.HOST + route)
        assert page.locator("form#orderForm").count() == 1, route
        assert not errors, (route, errors)

    for directory, section, expected in (("avtokrany", CRANE, 33), ("avtovyshki", LIFT, 8)):
        pages = sorted((root / directory).rglob("index.html"))
        assert len(pages) == expected, (directory, len(pages))
        for path in pages:
            visit("/" + path.parent.relative_to(root).as_posix() + "/")
            verify(page, section)
        print(directory, len(pages), "OK")

    for city in sorted(CITIES):
        visit(f"/geo/{city}/")
        mode = page.locator("#local-mode")
        machine = page.locator("#kk-type")
        verify(page, REGION)
        if city in CALCULATORS:
            machine.select_option("")
        verify(page, REGION)
        if city in CALCULATORS:
            machine.select_option("/avtokrany/50-tonn/")
            if city in LOCAL:
                verify(page, REGION)
                page.locator('#kk-request').evaluate('link=>link.click()')
                assert mode.input_value() == 'crane'
                verify(page, CRANE)
                mode.select_option(index=0)
            else:
                verify(page, CRANE)
            machine.select_option("")
            verify(page, REGION)
        if city in LOCAL:
            for option, section in (("crane", CRANE), ("lift", LIFT), ("both", "Автокран и автовышка")):
                mode.select_option(option)
                verify(page, section)
    print("geo", len(CITIES), "OK")

    for path in sorted((root / 'uslugi').rglob('index.html')):
        route = '/' + path.parent.relative_to(root).as_posix() + '/'
        visit(route)
        section = LIFT if '/avtovyshka-' in route else CRANE if route in (
            '/uslugi/podem-na-kryshu/', '/uslugi/montazh-angara/', '/uslugi/montazh-metallokonstrukciy/'
        ) else 'Услуги'
        verify(page, section)
        if section == CRANE:
            verify_budget(page)
    visit('/kontakty/')
    verify(page, 'Контакты')
    visit('/blog/montazh-metallokonstrukciy-avtokranom/')
    verify(page, CRANE)
    visit("/")
    verify(page, "Главная")
    equipment = page.locator("#f-type")
    for value in (CRANE, LIFT):
        equipment.select_option(label=value)
        verify(page, value)
    equipment.evaluate("el => el.add(new Option('Тестовое поле 761', 'Тестовое поле 761'))")
    equipment.select_option("Тестовое поле 761")
    verify(page, None)
    for page_path, csv, label in (("/", "avtokrany", CRANE), ("/", "avtovyshki", LIFT),
                                  ("/avtovyshki/", "avtovyshki", LIFT)):
        visit(page_path)
        link = page.locator(f'a[download][href="/kran365-{csv}.csv"]').first
        page.evaluate("window.calls=[]")
        link.evaluate('el=>el.click()')
        assert page.evaluate('window.calls') == [
            [111188532, "params", {"Аренда техники": {label: "Нажатие на прайс"}}]
        ]
    page.evaluate("""() => {
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async()=>{throw new Error('denied')}}});
      document.getElementById('f-phone').value='+7 (000) 000-00-00';
      document.getElementById('f-consent').checked=true;
      window.calls=[];
      document.getElementById('orderForm').requestSubmit();
    }""")
    page.wait_for_function("window.calls.length > 0")
    assert page.evaluate('window.calls') == [
        [111188532, "params", {"Аренда техники": {LIFT: "Предложено ручное копирование"}}]
    ]
    assert not errors, errors
    print(len(list((root / 'uslugi').rglob('index.html'))), "service pages, contacts, article, price links and manual copy OK")
    assert len(context.pages) == 1
    context.close()
    print("home OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=catalog.ROOT, type=Path)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        run(browser, parser.parse_args().root.resolve())
        browser.close()
