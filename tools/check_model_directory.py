"""Сверка каталога, десяти марок и переноса индекса в заявку без выхода в сеть."""
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from model_plan import comparisons


def check(page):
    q = page.locator
    page.route("**/*", catalog.offline)
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async msg => window.draft = msg}});
    """)
    page.goto(catalog.HOST + "/avtokrany/")

    def setup():
        q("#f-phone").fill("70000000000")
        q("#f-consent").evaluate("el => el.checked = true")
        q("#f-order-address").fill("Москва, КПП 7")
        q("#f-order-window").fill("Во вторник в 10")

    def draft(model):
        page.evaluate("window.draft = null")
        q("#orderForm button[type=submit]").evaluate("el => el.click()")
        msg = page.evaluate("window.draft")
        assert msg and all(t in msg for t in (model, "Москва, КПП 7", "Во вторник в 10")), model
        return msg

    setup()
    for alias in ("KS-45717K-1V", "KS-45717K-3R", "KS-45717K-1R", "КС-45717К-1Р",
                  "KC-45717K-1P", "Ивановец КС-65740-8", "LTM1200-5.1"):
        q("#brand-query").fill(alias)
        visible = q(".brand-tile [data-order-crane]:visible")
        assert visible.count() == 1, alias
        visible.click()
        draft(visible.get_attribute("data-order-crane"))
    q("#brand-query").fill("")
    by_brand = {}
    classes = {}
    pages = {o.get_attribute("value") for o in q("#kk-type option").all()}
    for tile in q(".brand-tile").all():
        url = tile.locator("a").first.get_attribute("href")
        by_brand[url] = set()
        for link in tile.locator("[data-order-crane]").all():
            model = link.get_attribute("data-order-crane")
            number = link.get_attribute("data-class")
            assert model not in classes
            classes[model] = number
            by_brand[url].add(model)
            link.evaluate("el => el.click()")
            msg = draft(model)
            path = "/avtokrany/" + number + "-tonn/"
            expected = path if path in pages else "/avtokrany/"
            assert q("#kk-type").input_value() == expected, model
            if expected == "/avtokrany/" or number in {"16", "200"}:
                assert "₽" not in msg and q("#kk-delivery").is_hidden(), model
    assert len(by_brand) == 10 and len(classes) >= 70
    print("Catalog choices:", len(classes))
    comparison_count = 0
    for url, choices in by_brand.items():
        page.goto(catalog.HOST + url)
        setup()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), url
        selected = set()
        compared = set()
        slug = url.strip("/").split("/")[-1]
        expected = {text: str(tonnes) for text, _, tonnes in comparisons(slug)}
        opts = q("#f-crane-model [data-multi]").evaluate_all(
            "items => items.map(o => [o.value, o.dataset.tonnes])")
        assert len(opts) == len(expected) and dict(opts) == expected, (url, opts)
        for link in q("[data-request-model]").all():
            assert link.is_visible(), url
            model = link.get_attribute("data-request-model")
            link.evaluate("el => el.click()")
            assert q("#f-crane-model").input_value() == model
            msg = draft(model)
            if model in expected:
                # A comparison represents several catalogue models in one request.
                assert model not in choices and q("#model-limit").is_hidden(), model
                members = [name for name in choices if classes[name] == expected[model]
                           and name.split(" ", 1)[1] in msg]
                assert len(members) == (3 if "LTM 1100" in model else 2), (model, members)
                compared.add(model)
            else:
                prefix = {"klincy": "Клинцы ", "galichanin": "Галичанин "}.get(slug, "")
                selected.add(model if model in choices else prefix + model)
        assert selected == choices, (url, selected ^ choices)
        assert compared == set(expected), (url, compared ^ set(expected))
        comparison_count += len(compared)
    assert comparison_count == 4, comparison_count
    print("Comparison requests:", comparison_count)
    page.goto(catalog.HOST + "/avtokrany/25-tonn/")
    setup()
    model = "Ивановец КС-45717К-3Р"
    q("#f-crane-model").select_option(model)
    q("#f-drive").select_option(index=1)
    assert "6×6" in draft(model)
    q("#f-crane-model").select_option("Ивановец КС-45717К-1Р")
    assert not q("#f-drive").input_value()
    q("#f-drive").select_option(index=1)
    assert not q("#f-crane-model").input_value()
    q("#f-crane-model").select_option(model)
    assert "6×6" in draft(model)
    return classes


def run():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        errors = []
        for width in (360, 1280):
            page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
            page.set_default_timeout(4000)
            page.on("pageerror", lambda error: errors.append(str(error)))
            classes = check(page)
            assert not errors, errors
            page.close()
            print(f"{width}px OK")
        browser.close()
    for path in (catalog.ROOT / "avtokrany").glob("*-tonn/index.html"):
        tonnes = path.parent.name.split("-")[0]
        doc = BeautifulSoup(path.read_text("utf8"), "html.parser")
        for opt in doc.select("#f-crane-model option:not([data-compare])"):
            label = opt.get("value", opt.text).replace("«Галичанин»", "Галичанин")
            if label:
                assert classes.get(label) == tonnes, (label, tonnes)


if __name__ == "__main__":
    run()
