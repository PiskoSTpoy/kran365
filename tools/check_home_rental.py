"""Главная КРАН365. Сверка с прайсом и проверка мобильной заявки без сети."""
import csv
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from check_catalog_order import HOST, ROOT, offline
from check_rental_contacts import LOCAL


def check(page):
    page.route("**/*", offline)
    page.goto(HOST + "/")
    q = page.locator
    picker = '#top a[href="/geo/moskovskaya-oblast/#okruga"]'
    prices = q("#top .hero__price")
    assert prices.count() == 2
    for width, height in [(320, 568), (360, 640), (390, 740), (1366, 900)]:
        page.set_viewport_size({"width": width, "height": height})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        for item in [prices.first, prices.last, q(picker)]:
            box = item.bounding_box()
            assert box and box["y"] + box["height"] <= height, (width, box)
    page.set_viewport_size({"width": 390, "height": 740})
    for city in LOCAL:
        assert q(f'#geo a[href="/geo/{city}/"]').count() == 1, city
        assert (ROOT / "geo" / city / "index.html").is_file(), city
    assert q('#calc a[href="/avtovyshki/#raschet-smen"]').count() == 1
    assert 'id="raschet-smen"' in (ROOT / "avtovyshki/index.html").read_text(encoding="utf-8")

    for kind, title, count, main in [("avtokrany", "Автокран", 12, "Автокран 25 т"),
                                     ("avtovyshki", "Автовышка", 7, "Автовышка 28 м")]:
        with (ROOT / f"kran365-{kind}.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.reader(f, delimiter=";"))[1:]
        assert len(rows) == q(f'#kk-type option[data-order-type="{title}"]').count() == count
        for _, label, rate, _, _, _, url, _ in rows:
            path = urlsplit(url).path
            if label == main:
                hero = q(f'#top .hero__price[href="{path}"]')
                assert hero.locator("span").text_content() == label
                assert hero.locator("b").text_content().replace(" ", "") == rate + "₽"
            q("#kk-type").select_option(path)
            assert not q("#f-rental-plan").input_value(), label
            q("#kk-shifts").fill("3")
            fixed = path in ("/avtokrany/25-tonn/", "/avtovyshki/28-metrov/")
            expected = ("" if fixed else "от") + str(int(rate) * 3) + "₽" if rate else "Позапросу"
            if fixed:
                assert "за 8 часов" in q("#kk-note").inner_text()
            assert "".join(q("#kk-price").inner_text().split()) == expected, label
            assert urlsplit(q("#kk-details").get_attribute("href")).path == path
            q("#kk-request").click()
            assert q("#f-type").input_value() == title
            assert q("#f-rental-plan").input_value() == f"{label}, смен: 3"
    q("#f-type").select_option("Автокран")
    assert not q("#f-rental-plan").input_value()
    q(picker).click()
    q("#mo-query").fill("Истра")
    q('a[href="#mo-choice"]:visible').first.click()
    q("#mo-lift").click()
    assert q("#f-platform-place").input_value() == "Истра"


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        check(browser.new_page(reduced_motion="reduce", service_workers="block"))
        browser.close()
    print("Главная ОК. 4 размера экрана, 12 автокранов, 7 автовышек, города МО и перенос заявки.")
