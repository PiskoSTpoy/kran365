"""Офлайн-проверка подбора стрелы и проезда из городских заявок."""
import argparse
from pathlib import Path
from urllib.parse import parse_qsl, unquote_plus

from playwright.sync_api import sync_playwright

import check_catalog_order as cat


CITIES = {"reutov": "Реутов", "balashiha": "Балашиха", "lyubercy": "Люберцы"}
BOOM = "/avtovyshki/#kolenchataya"
GATE = "/avtovyshki/22-metra/#proezd-22"


def check(browser, width):
    ctx = browser.new_context(viewport={"width": width, "height": 840},
                              reduced_motion="reduce", offline=True, service_workers="block")
    ctx.route("**/*", cat.offline)
    errors = []
    page = ctx.new_page()
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.set_default_timeout(4000)
    q = page.locator

    def link(path, **expected):
        target = q(f'a[href^="{path}"]').first.get_attribute("href")
        prefix, _, params = target.partition("?")
        assert prefix == path and sorted(parse_qsl(params, keep_blank_values=True)) == sorted(expected.items()), target
        return target

    def check_destination(href, town, size, shifts, boom):
        destination = ctx.new_page()
        destination.on("pageerror", lambda exc: errors.append(str(exc)))
        destination.goto(cat.HOST + href)
        field = destination.locator
        assert field("#f-platform-place").input_value() == town, href
        assert field("#f-platform-boom").input_value() == boom, href
        assert field("#f-platform-class").input_value().startswith(size), href
        if shifts == "short":
            assert field("#f-platform-short").is_checked(), href
        else:
            assert field("#f-platform-shifts").input_value() == shifts, href
        assert not field("#f-platform-estimate").input_value(), href
        assert not field("#f-platform-address").input_value() and not field("#f-phone").input_value()
        assert destination.evaluate("document.documentElement.scrollWidth <= innerWidth"), href
        destination.close()

    for slug, city in CITIES.items():
        page.goto(f"{cat.HOST}/geo/{slug}/")
        assert q('script[src="/assets/local-rental.js?v=29"]').count() == 1, slug
        q("#local-mode").select_option("lift")
        q("#local-lift-class").select_option("28")
        q("#local-lift-shifts").select_option("3")
        q("#f-phone").fill("70000000000")
        q("#f-order-address").fill("TEST176")
        link(BOOM, place=city, shifts="3", height="28")
        q("#local-lift-boom").select_option(label="Коленчатая")
        href = link(BOOM, place=city, shifts="3", height="28", boom="2")
        check_destination(href, city, "28 м", "3", "Коленчатая")
        gate = link(GATE, place=city, shifts="3", boom="2")
        check_destination(gate, city, "Именно 22 м", "3", "Коленчатая")
        q("#f-local-height").evaluate("el => el.closest('details').open = true")
        q("#f-local-height").fill("29")
        link(BOOM, place=city, shifts="3", boom="2")
        q("#f-local-height").fill("")
        link(BOOM, place=city, shifts="3", boom="2", height="28")
        q("#local-lift-class").select_option("22")
        q("#local-lift-shifts").select_option("short")
        q("#local-lift-boom").select_option(label="Комбинированная")
        q("#f-order-area").fill("Химки")
        href = link(BOOM, place="Химки", hours="0", spec="exact-22", boom="3")
        check_destination(href, "Химки", "Именно 22 м", "short", "Комбинированная")
        link(GATE, place="Химки", hours="0", boom="3")
        q("#f-order-area").fill("Химки, TEST176")
        link(BOOM, hours="0", spec="exact-22", boom="3")
        link(GATE, hours="0", boom="3")
        assert all("TEST176" not in unquote_plus(url) and "70000000000" not in url
                   for url in q("a[href]").evaluate_all("items=>items.map(a=>a.href)"))
        q("#local-mode").select_option("crane")
        link(BOOM)
        link(GATE)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), slug
        print(width, slug, "OK")
    assert not errors, errors
    ctx.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()
