"""Подача к цеху в Домодедове и графики двух машин в Павлине. Chromium без сети."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright
import check_catalog_order as cat

CITY = "/geo/domodedovo/"
RIG = "/uslugi/takelazhnye-raboty/"
PRIVATE = "ЦЕХ-WEST-179"
RULE = "Нужна отдельная смета на работу такелажников"


def open_page(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 850}, reduced_motion="reduce", service_workers="block")
    p.set_default_timeout(5000)
    p.route("**/*", cat.offline)
    p.add_init_script("""Object.defineProperty(navigator,"clipboard",
        {value: {writeText: async t => window.draft = t}})""")
    return p


def draft(p):
    q = p.locator
    p.evaluate("window.draft=''")
    q("#f-phone").fill("70000000000")
    q("#f-consent").check()
    q("#orderForm button[type=submit]").click()
    text = p.evaluate("window.draft")
    assert text and text == q("#order-copy-text").input_value()
    return text


def check_domodedovo(browser, width):
    p = open_page(browser, width)
    errors, calls = [], []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: calls.append((r.method, unquote(r.url))))
    p.goto(cat.HOST + RIG)
    assert p.locator("#gde-zakanchivaetsya-rabota-krana").count() == 1
    p.goto(cat.HOST + CITY)
    q = p.locator
    assert q('#peredacha-u-ceha + p a[href^="https://mii.mosreg.ru/"]').count() == 1
    assert q(f'#peredacha-u-ceha + p + p a[href="{RIG}#gde-zakanchivaetsya-rabota-krana"]').count() == 1
    q('#peredacha-u-ceha + p + p + p [data-local-mode=crane]').click()
    assert q("#local-mode").input_value() == "crane"
    assert q("#f-order-area").input_value() == "Домодедово"
    q("#local-crane-shifts").select_option("2")
    q("#local-crane-class").select_option("25")
    q("#local-crane summary").filter(has_text="Разгрузка у цеха").click()
    q("#dmd-drop").fill("Перед воротами 2 " + PRIVATE)
    q("#dmd-entry").select_option(label="Запрещён")
    q("#dmd-rigging").select_option(value=RULE)
    q("#dmd-truck").fill("Вдоль стены, 3 × 1,5 × 2 м")
    q("#dmd-route").fill("До линии 18 м, проём 3 × 3 м")
    q("#local-crane summary").filter(has_text="Параметры груза").click()
    q("#f-lift-mass").fill("6,25")
    q("#f-lift-height").fill("3")
    q("#f-lift-reach").fill("8")
    q("#local-pickup").fill("5")
    q("#f-order-address").fill("КПП ТЕСТ-184")
    assert q("#local-crane [id^=dmd-]:is(input):not(.ym-disable-keys)").count() == 0
    text = draft(p)
    assert all(v in text for v in [
        "Домодедово", "Перед воротами 2 " + PRIVATE, "Въезд автокрана в цех: Запрещён", RULE,
        "Вдоль стены, 3 × 1,5 × 2 м", "До линии 18 м, проём 3 × 3 м",
        "Масса с оснасткой (т): 6,25", "Вылет при заборе (м): 5",
        "Вылет при установке (м): 8", "КПП ТЕСТ-184", "Автокран 25 т", "× 2",
    ]), text
    base = q("#local-quote").input_value()
    rate = int(q("#local-crane-class option:checked").get_attribute("data-price"))
    assert str(rate * 2) + "₽" in "".join(base.split())
    q("#dmd-rigging").select_option(label="Принимает бригада заказчика")
    text = draft(p)
    assert RULE not in text and "Принимает бригада заказчика" in text
    assert q("#local-quote").input_value() == base
    q("#dmd-rigging").select_option(label="Перемещение не требуется")
    text = draft(p)
    assert RULE not in text and "Принимает бригада заказчика" not in text
    assert "Перемещение не требуется" in text
    q("#dmd-rigging").select_option(label="Принимает бригада заказчика")
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    links = unquote(p.evaluate("Array.from(document.links, a=>a.href).join() + JSON.stringify([localStorage,sessionStorage])"))
    assert all(token not in links for token in (PRIVATE, "ТЕСТ-184", "6,25", "До линии", "70000000000"))
    q("#f-lift-mass").fill("26")
    text = draft(p)
    assert "₽" not in text and "Нужен подбор" in text and q("#local-crane-card").is_hidden(), text
    q("#local-mode").select_option("lift")
    text = draft(p)
    assert all(x not in text for x in (PRIVATE, "Въезд автокрана", "такелаж", "Масса с оснасткой", "До линии")), text
    q("#local-mode").select_option("crane")
    text = draft(p)
    assert PRIVATE in text and "Принимает бригада заказчика" in text
    assert all(method == "GET" and PRIVATE not in url and "ТЕСТ-184" not in url for method,url in calls)
    assert not errors, errors
    p.close()
    print(width, "запрет въезда / такелаж / свой персонал / масса / смена техники / приватность OK", flush=True)


def check_pavlino(browser, width):
    p = open_page(browser, width)
    errors, calls = [], []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: calls.append((r.method, unquote(r.url))))
    p.goto(cat.HOST + "/geo/balashiha/")
    q = p.locator
    assert q('#pavlino-krovlya + p a[href^="https://msk.mosreg.ru/"]').count() == 1
    cta = q('#pavlino-krovlya ~ p a[data-order-area="Павлино"]')
    cta.click()
    assert q("#local-mode").input_value() == "both"
    assert q("#f-order-area").input_value() == "Павлино"
    for key in ("crane", "lift"):
        assert q("#local-" + key + "-class").input_value() == ""
        assert q("#local-" + key + "-shifts").input_value() == "1"
    q("#local-crane-when").fill("Кровля 08:00–10:00")
    q("#local-lift-when").fill("Карниз 14:00–16:00")
    q("#local-lift-shifts").select_option("short")
    q("#local-crane summary").filter(has_text="Параметры груза").click()
    q("#f-lift-mass").fill("1,25")
    q("#f-lift-reach").fill("14")
    q("#local-lift summary").filter(has_text="Люлька").click()
    q("#f-local-height").fill("15")
    q("#f-local-distance").fill("5")
    q("#f-local-obstacle").fill("Козырёк 1,8 м")
    text = draft(p)
    assert all(v in text for v in (
        "Павлино", "Автокран, график: Кровля 08:00–10:00", "Автовышка, график: Карниз 14:00–16:00",
        "1,25", "Высота рабочей точки (м): 15", "От стоянки до фасада (м): 5",
        "Козырёк 1,8 м", "минимальную оплату"
    )), text
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    q('[data-order-area="Балашиха, мкр. Железнодорожный"][data-local-mode="lift"]').click()
    q("#local-lift-class").select_option("28")
    q("#local-lift-shifts").select_option("3")
    q("#f-order-address").fill(PRIVATE)
    cta.click()
    assert q("#local-mode").input_value() == "both"
    assert not q("#f-order-address").input_value() and PRIVATE not in draft(p)
    assert q("#local-lift-class").input_value() == "28"
    assert q("#local-lift-shifts").input_value() == "3"
    route = urlsplit(q("#local-lift-card").get_attribute("href"))
    assert parse_qs(route.fragment.split("?")[-1]) == {"place": ["Павлино"], "shifts": ["3"]}
    links = unquote(p.evaluate("Array.from(document.links, a=>a.href).join()"))
    assert all(token not in links for token in (PRIVATE, "Козырёк", "08:00", "70000000000"))
    assert all(method == "GET" and PRIVATE not in url for method, url in calls)
    assert not errors, errors
    p.close()
    print(width, "Павлино, графики крана и вышки, выбор места и срока OK", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check_domodedovo(browser, width)
            check_pavlino(browser, width)
        browser.close()
