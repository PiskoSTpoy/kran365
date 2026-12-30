"""Городские цены вышек и перенос срока в формы. Проверки без внешних запросов."""
import argparse
import csv
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright
import check_catalog_order as cat


CITIES = {
    "volokolamsk": "Волоколамск",
    "mozhaysk": "Можайск",
    "serpuhov": "Серпухов",
    "kashira": "Кашира",
    "elektrostal": "Электросталь",
    "pavlovskiy-posad": "Павловский Посад",
    "kolomna": "Коломна", "zhukovskiy": "Жуковский",
    "stupino": "Ступино", "chekhov": "Чехов", "solnechnogorsk": "Солнечногорск",
    "sergiev-posad": "Сергиев Посад", "noginsk": "Ногинск",
    "dmitrov": "Дмитров", "kotelniki": "Котельники",
    "istra": "Истра", "vidnoe": "Видное",
    "balashiha": "Балашиха", "mytishchi": "Мытищи", "podolsk": "Подольск",
    "domodedovo": "Домодедово", "pushkino": "Пушкино",
    "korolev": "Королёв", "reutov": "Реутов", "shchelkovo": "Щёлково", "himki": "Химки",
    "lyubercy": "Люберцы", "odincovo": "Одинцово", "krasnogorsk": "Красногорск", "ramenskoe": "Раменское",
}


def compact(text):
    return "".join(text.split())


def run(browser, width, rates):
    page = browser.new_page(viewport={"width": width, "height": 700}, reduced_motion="reduce")
    page.set_default_timeout(5000)
    page.route("**/*", cat.offline)
    page.add_init_script("""
        Object.defineProperty(navigator, "clipboard", {value:{writeText:async text=>window.draft=text}});
        window.ym=(...args)=>{};
    """)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    q = page.locator
    count = 0
    for slug, town in CITIES.items():
        url = cat.HOST + "/geo/" + slug + "/"
        page.goto(url)
        tile = q('.local-start [data-local-mode="lift"]')
        assert tile.is_visible() and tile.bounding_box()["y"] < 610, slug
        assert "автовышки" in q("h1").inner_text().lower()
        rows = q(".local-rates tbody tr")
        expected = set(rates) | ({22} if slug == "korolev" else set())
        assert rows.count() == len(expected), slug
        assert {int(s.split()[0]) for s in rows.locator("th").all_inner_texts()} == expected, slug
        if slug == "korolev":
            row = rows.filter(has_text="22 м")
            assert "/avtovyshki/22-metra/#proezd-22" in row.locator("th a").get_attribute("href")
            for term in ("1", "2"):
                pick = row.locator(f'a[data-class="22"][data-term="{term}"]')
                assert compact(pick.inner_text()).lower() == "позапросу"
                pick.click()
                assert q("#local-lift-class").input_value() == "22"
                assert q("#local-lift-shifts").input_value() == term
                assert "₽" not in q("#local-total").inner_text()
            page.goto(url)
        quick = q(".local-hourly")
        assert quick.is_visible() and quick.bounding_box()["y"] < 610, slug
        quick.click()
        assert q("#local-mode").input_value() == "lift"
        assert q("#local-lift-shifts").input_value() == "short"
        q("#local-time-compare").check()
        assert "два отдельных расчёта" in q("#local-quote").input_value()
        q("#local-lift-class").select_option("21")
        quick.click()
        assert q("#local-lift-class").input_value() == "21"
        assert "height=21" in quick.get_attribute("href")
        q("#local-lift-shifts").select_option("3")
        assert not q("#local-time-compare").is_checked() and q("#local-time-compare").is_hidden()
        assert "два отдельных расчёта" not in q("#local-quote").input_value()
        for example in q("[data-local-plan]").all():
            t, c, h, v = example.get_attribute('data-local-plan').split(',')
            if example.locator("xpath=ancestor::div[contains(@class,'price-terms')]").count():
                # The two combined quotes link to the order, not to per-class cards.
                assert (t, h) == ('25', '28') and (c, v) in [('1','1'),('1','2'),('2','1')]
                assert example.get_attribute('href') == '#order'
                example.click()
                assert q('#local-mode').input_value() == "both"
                assert q('#local-crane-class').input_value() == t and q('#local-lift-class').input_value() == h
                assert q('#local-crane-shifts').input_value() == c and q('#local-lift-shifts').input_value() == v
                assert str(23880 * int(c) + 21300 * int(v)) in compact(q('#local-total').inner_text())
                continue
            row = example.locator("xpath=../preceding-sibling::p[1]")
            for path, n in [(f"/avtokrany/{t}-tonn/", c), (f"/avtovyshki/{h}-metrov/", v)]:
                dest = urlsplit(row.locator(f'a[href^="{path}"]').get_attribute("href"))
                assert parse_qs(dest.fragment.split('?')[-1]) == {"place":[town], "shifts":[n]}, (slug, path, dest, n)
        page.goto(url)
        q(".local-compare").click()
        assert q('#ceny-avtovyshek').evaluate('e=>e.getBoundingClientRect().top<innerHeight')
        q("#f-phone").fill("70000000000")
        q("#f-order-address").fill("КПП 904")
        q('#f-consent').evaluate('el=>el.checked=true')
        card_links = []
        for h, rate in rates.items():
            for shifts in (1, 2):
                link = q(f'[data-local-pick="{h}"][data-shifts="{shifts}"]')
                href = link.get_attribute('href')
                target = urlsplit(href)
                assert target.path == f"/avtovyshki/{h}-metrov/"
                params = parse_qs(target.fragment.removeprefix("order?"))
                assert params == {"place": [town], "shifts": [str(shifts)]}
                assert "904" not in href and "70000000000" not in href
                amount = f"{rate * shifts}₽" if rate else "позапросу"
                assert amount in compact(link.inner_text()).lower()
                link.evaluate("el=>el.click()")
                assert q("#local-mode").input_value() == "lift"
                assert q("#local-lift-class").input_value() == str(h)
                assert q("#local-lift-shifts").input_value() == str(shifts)
                result = q("#local-total").inner_text()
                assert amount in compact(result).lower(), result
                if not rate:
                    assert "₽" not in result
                page.evaluate("window.draft=''; document.getElementById('orderForm').requestSubmit()")
                draft = page.evaluate("window.draft")
                assert all(s in draft for s in (town, "КПП 904", f"Автовышка {h} м")), draft
                assert "Автокран" not in draft
                assert amount in compact(draft).lower()
                card_links.append((href, h, shifts, rate))
                count += 1
        q('.prose [data-local-pick][data-shifts="short"]').click()
        assert q("#local-lift-shifts").input_value() == "short"
        assert "₽" not in q("#local-total").inner_text()
        assert "минимальную оплату" in q("#local-quote").input_value()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        # При открытии цен в новой вкладке карточка получает только город и срок.
        if width == 1280:
            for href, h, shifts, rate in card_links:
                page.goto(cat.HOST + href)
                assert q("#f-platform-class").input_value() == f"{h} м"
                assert q("#f-platform-place").input_value() == town
                assert q("#f-platform-shifts").input_value() == str(shifts)
                assert not q("#f-platform-address").input_value()
                value = compact(q("#platform-total").inner_text())
                if rate:
                    assert str(rate * shifts) in value
                else:
                    assert "₽" not in value
        assert not errors, errors
    print(width, count, "price selections and", len(CITIES), "short orders OK")
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with (cat.ROOT / "kran365-avtovyshki.csv").open(encoding="utf-8-sig") as f:
        prices = {int(row[1].split()[1]): int(row[2] or 0) for row in list(csv.reader(f, delimiter=";"))[1:]}
    assert set(prices) == {18, 21, 28, 32, 40, 45, 50}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            run(browser, width, prices)
        browser.close()
