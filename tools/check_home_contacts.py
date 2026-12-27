"""Главная. Контакты, расчёт и заявка без реальных переходов и передачи данных."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as cat
from check_rental_contacts import CONTACTS, INIT


def check(browser, width):
    ctx = browser.new_context(viewport={"width": width, "height": 810},
                              service_workers="block", reduced_motion="reduce")
    ctx.route("**/*", cat.offline)
    ctx.add_init_script(INIT + """
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => {
          if (window.manual) throw new Error('denied');
          window.draft = text;
        }}});
    """)
    page = ctx.new_page()
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    q = page.locator
    page.goto(cat.HOST + "/?test=PRIVATE-UTM")
    page.wait_for_load_state("load")
    machine = q("#f-type")
    calc = q("#kk-type")
    page.evaluate("window.calls=[]")

    def event(section, action):
        calls = page.evaluate("window.calls.splice(0)")
        expected = [[111188532, "params", {"Аренда техники": {section: action}}]] if section else []
        assert calls == expected, (section, action, calls)

    def contacts(section):
        for href, action in CONTACTS.items():
            q(f'a[href="{href}"]:not([data-order-next] a)').first.evaluate("a=>a.click()")
            event(section, action)

    def copy(section, manual=False):
        page.evaluate("v => {window.manual=v;window.draft='';document.getElementById('orderForm').requestSubmit()}", manual)
        event(section, "Предложено ручное копирование" if manual else "Заявка скопирована")
        assert q("#order-copy-text").is_visible()
        assert "PRIVATE-COMMENT" in q("#order-copy-text").input_value()
        assert page.evaluate("window.draft") == ("" if manual else q("#order-copy-text").input_value())

    def telegram(section):
        q('[data-order-next] a[href="https://t.me/usdctrc2o"]').evaluate("a=>a.click()")
        event(section, "Переход в Telegram")

    contacts("Главная")
    q("#f-name").fill("PRIVATE-NAME")
    q("#f-comment").fill("PRIVATE-COMMENT")
    q("#f-phone").fill("79000000000")
    page.evaluate("document.getElementById('orderForm').requestSubmit()")
    event(None, "")
    q("#f-consent").evaluate("c=>c.checked=true")
    machine.select_option(label="Не знаю — нужен подбор")
    contacts("Подбор техники")
    for field in ("load", "height", "radius"):
        q("#pk-" + field).select_option(index=2)
    contacts("Подбор крана")
    q("#pk-request").evaluate("a=>a.click()")
    assert q("#f-picker").input_value()
    contacts("Подбор крана")
    copy("Подбор крана")
    telegram("Подбор крана")
    q("#f-picker").fill("PRIVATE-PLAN")
    copy("Подбор крана", manual=True)
    telegram("Подбор крана")

    # Общий номер после выбора в калькуляторе и контакты конкретного черновика.
    machine.select_option(label="Автокран")
    calc.select_option("/avtovyshki/28-metrov/")
    contacts("Автовышка")
    copy("Автокран")
    assert "Техника: Автокран" in q("#order-copy-text").input_value()
    q("#kk-shifts").fill("2")
    contacts("Автовышка")
    telegram("Автокран")
    q("#kk-request").evaluate("a=>a.click()")
    assert machine.input_value() == "Автовышка"
    copy("Автовышка")
    telegram("Автовышка")
    calc.select_option("/avtokrany/25-tonn/")
    contacts("Автокран")
    machine.select_option(label="Автовышка")
    contacts("Автовышка")
    q("#kk-request").evaluate("a=>a.click()")
    copy("Автокран")
    telegram("Автокран")

    # Подмена текста и метаданных в DOM не должна создать новые ключи Метрики.
    machine.evaluate("e=>e.add(new Option('PRIVATE-TYPE','PRIVATE-TYPE'))")
    machine.select_option("PRIVATE-TYPE")
    contacts(None)
    copy(None)
    calc.evaluate("""e=>{
      const o=new Option('PRIVATE-LABEL','/avtokrany/25-tonn/?secret=PRIVATE-URL');
      o.dataset.orderType='PRIVATE-CLASS';e.add(o);
    }""")
    calc.select_option(label="PRIVATE-LABEL")
    contacts(None)
    assert not errors and len(ctx.pages) == 1 and page.url == cat.HOST + "/?test=PRIVATE-UTM", errors
    ctx.close()
    print(width, "picker, calculator, direct contacts, draft, manual copy, privacy OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
