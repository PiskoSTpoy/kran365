"""Фильтр каталога по марке, индексу, классу и шасси. Chromium без сети."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from model_plan import OFFROAD_25


def check(page):
    page.route("**/*", catalog.offline)
    page.goto(catalog.HOST + "/avtokrany/")
    q = page.locator
    field = q("#brand-query")
    links = q(".brand-tile [data-order-crane]:visible")

    def results(query):
        field.fill(query)
        found = set(links.evaluate_all("links => links.map(a => a.dataset.orderCrane)"))
        assert q(".brand-miss").is_visible() == (not found), query
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), query
        return found

    assert results("SANY 30 т") == {"SANY STC300T5"}
    assert results("SANY 55 т") == {"SANY STC550T5"}
    six = results("25 т 6×6")
    assert len(six) == 7
    assert {s.removeprefix("Клинцы ").removeprefix("Галичанин ") for s in six} == OFFROAD_25
    for alias in ("6x6 25т", "25 тонн 6 х 6", "автокран-вездеход 25 т", "полный привод 25 т",
                  "автокран 25 т на шасси 6×6", "полноприводный автокран 25 т"):
        assert results(alias) == six, alias
    assert results("6×6") == six | {"Ивановец КС-35714", "Ивановец КС-35714К-2", "Клинцы КС-55729-5К-3 NEO"}
    assert results("8х8") == {"Галичанин КС-55729-5В", "Галичанин КС-65713-5",
                              "Клинцы КС-65719-3К", "Ивановец КС-65740-7"}
    assert results("вездеход") == results("8×8") | results("6×6")
    assert results("32 т вездеход") == {"Галичанин КС-55729-5В", "Клинцы КС-55729-5К-3 NEO"}
    road = results("25 т 6×4")
    assert len(road) == 6 and not road & six
    assert "Галичанин КС-55713-1В-4 «Графит»" in road and "SANY STC250T5-8" in road
    assert len(results("25 тонн")) == 18
    assert results("4×2") == {"Ивановец КС-35714К-3"}
    galich35 = {"Галичанин КС-55721-1В «Пионер»", "Галичанин КС-55721-1В-1 «Комсомолец»"}
    assert results("8×4") == {"Ивановец КС-65740-8", "SANY STC550T5"} | galich35
    assert results("КС-55721") == results("Галичанин 35 т") == results("35 тонн 8x4") == galich35
    assert results("Пионер") == results("Галичанин Пионер") == {"Галичанин КС-55721-1В «Пионер»"}
    assert results("Комсомолец") == {"Галичанин КС-55721-1В-1 «Комсомолец»"}
    assert results("автокран Галичанин") == results("аренда автокрана Галичанин в Москве") == results("Галичанин")
    assert results("аренда автокрана Либхер") == results("автокран Либхерр") == results("Liebherr")
    assert results("аренда автокрана Либхер 50 тонн") == {"Liebherr LTM 1050-3.1"}
    assert results("аренда автокрана liebherr ltm") == results("Liebherr LTM")
    assert results("Галичанин 35 т 6x6") == set()
    assert not results("вездеход 6x4") and not results("25 т 8x8")
    assert results("KS-45717K-3R") == {"Ивановец КС-45717К-3Р"}
    assert results("STC250T5-8") == {"SANY STC250T5-8"}
    assert results("Сани 6x6") == {"SANY STC250T5-4R"}
    links.click()
    assert q("#f-crane-model").input_value() == "SANY STC250T5-4R"
    q(".brand-filter button").click()
    assert not field.input_value() and q(".brand-tile:visible").count() == 10
    assert not links.count() and not q(".brand-miss").is_visible()


def run():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (360, 1280):
            page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
            page.set_default_timeout(4000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            check(page)
            assert not errors, errors
            page.close()
            print(f"{width}px OK")
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    run()
