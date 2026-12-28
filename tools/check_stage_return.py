"""Проверяем варианты подачи отдельных этапов. Сеть и отправка заявок отключены."""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog


def check(browser, width):
    errors = []
    ctx = browser.new_context(service_workers="block", offline=True, reduced_motion="reduce",
                              viewport={"width": width, "height": 880})
    ctx.route("**/*", catalog.offline)
    ctx.on("request", lambda req: errors.append(req.method) if req.method != "GET" else None)
    ctx.on("page", lambda tab: tab.on("pageerror", lambda e: errors.append(str(e))))
    ctx.set_default_timeout(6000)
    page = ctx.new_page()
    q = page.locator
    panels = q("[data-stage]")
    first, second = panels.first, panels.last
    ordinary = "a[data-stage-card][href]"
    repeat = "a[data-stage-repeat][href]"
    price = q("[data-budget-result]")

    def stage(panel, tonnes, count):
        panel.locator("select").select_option(label=f"{tonnes} т")
        panel.locator("input").fill(str(count))

    def link(panel, tonnes, count, city="", *, again=True):
        item = panel.locator(repeat if again else ordinary)
        assert item.count() == 1 and item.is_visible()
        u = urlsplit(item.evaluate("a=>a.href"))
        assert u.scheme == "https" and u.netloc == "kran365.ru" and not u.query, u
        assert u.path == f"/avtokrany/{tonnes}-tonn/", u
        target, params = u.fragment.split("?")
        expected = {"shifts": [str(count)]}
        if city:
            expected["place"] = [city]
        if again:
            expected["night"] = ["return"]
        assert target == "stoimost-arendy-za-smenu"
        assert parse_qs(params, keep_blank_values=True, strict_parsing=True) == expected, u
        assert item.get_attribute("target") == "_blank" and "noopener" in item.get_attribute("rel")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        return item

    def delivery(item, city, base, again):
        snapshot = (page.url, price.inner_text(), q("#f-comment").input_value())
        with ctx.expect_page() as opened:
            item.click()
        tab = opened.value
        tab.wait_for_load_state()
        d = tab.locator
        assert tab.evaluate("window.opener === null")
        assert d("#kk-overnight").input_value() == ("return" if again else "")
        assert d("#kk-shifts").input_value() == "2" and d("#f-order-area").input_value() == city
        for field in ("#f-comment", "#f-phone", "#f-order-address", "#f-lift-mass", "#kk-mode"):
            assert not d(field).input_value(), field
        assert money(base) in " ".join(d("#kk-price").inner_text().split())
        d("#kk-mode").select_option("km")
        for name, value in (("out", "10"), ("back", "10"), ("rate", "100"), ("trips", "1")):
            d("#kk-" + name).fill(value)
        total = d("#kk-total")

        def blocked():
            assert total.is_hidden() and not total.text_content()
            assert d("#kk-print").is_disabled() and not d("#f-delivery").input_value()

        def amount(extra):
            assert money(base + extra) in " ".join(total.inner_text().split())
            assert d("#kk-print").is_enabled()

        if again:
            blocked()
            assert "не меньше двух выездов" in d("#kk-travel").inner_text()
        else:
            amount(2000)
        d("#kk-trips").fill("2")
        amount(4000)
        d("#kk-back").fill("20")
        amount(6000)
        d("#kk-out").fill("0")
        amount(4000)
        d("#kk-back").fill("0")
        blocked()
        d("#kk-out").fill("12,5")
        amount(2500)
        if again:
            d("#kk-trips").fill("1")
            blocked()
        assert tab.evaluate("document.documentElement.scrollWidth<=innerWidth")
        tab.close()
        assert snapshot == (page.url, price.inner_text(), q("#f-comment").input_value())

    def money(n):
        return f"{n:,} ₽".replace(",", " ")

    for slug, tonnes, rate in (("podem-na-kryshu", 60, 67870),
                               ("montazh-metallokonstrukciy", 50, 51950),
                               ("montazh-angara", 32, 27870)):
        roof = slug == "podem-na-kryshu"
        city = "Подольск" if roof else ""
        page.goto(catalog.HOST + "/uslugi/" + slug + "/")
        page.add_style_tag(content="html,*{scroll-behavior:auto!important;transition:none!important}")
        assert not q(repeat).count()
        q("#f-phone").fill("70000000000")
        q("#f-comment").fill("Тестовый проезд 742")
        if roof:
            q("#f-order-area").fill(city)
        stage(first, tonnes, 1)
        assert not q(repeat).count()
        link(first, tonnes, 1, city, again=False)
        stage(first, tonnes, 2)
        stage(second, 25, 3)
        assert money(rate * 2 + 23880 * 3) in " ".join(price.inner_text().split())
        assert q(repeat).count() == 2
        link(second, 25, 3, city)
        for again in (False, True):
            delivery(link(first, tonnes, 2, city, again=again), city, rate * 2, again)
        if roof:
            q("#f-order-area").fill("Подольск, улица 8")
            link(first, tonnes, 2)
            q("#f-order-area").fill("Ногинск")
            link(first, tonnes, 2, "Ногинск")
            q("#f-order-area").fill(city)
            q("#roof-work").select_option(label="Спуск оборудования")
            assert not q(repeat).count()
            q("#roof-work").select_option(label="Подъём оборудования")
            link(first, tonnes, 2, city)
        q("[data-joint-shift]").check()
        q("[data-joint-panel] select").select_option(label="25 т")
        assert not q(repeat).count()
        link(q("[data-joint-panel]"), 25, 1, city, again=False)
        q("[data-joint-shift]").uncheck()
        stage(second, 25, 1)
        stage(first, 25, 60)
        link(first, 25, 60, city)
        for value in ("61", "0", "", "1"):
            first.locator("input").fill(value)
            assert not q(repeat).count(), value
        stage(first, 25, 2)
        mass = q("#f-lift-mass")
        mass.evaluate("""e=>{for(let n=e.parentElement;n;n=n.parentElement)
            if(n.tagName==='DETAILS')n.open=true}""")
        mass.fill("25001" if roof else "25,001")
        assert not q(repeat).count() and not q(ordinary).count() and "₽" not in price.inner_text()
        mass.fill("25000" if roof else "25")
        link(first, 25, 2, city)
        q("[data-reset-budget]").click()
        assert not q(repeat).count() and not q(ordinary).count() and "₽" not in price.inner_text()
        assert not errors, errors
        print(width, slug, "OK", flush=True)
    ctx.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=catalog.ROOT)
    parser.add_argument("--widths", type=int, nargs="+", default=[320, 390, 1280])
    args = parser.parse_args()
    catalog.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in args.widths:
            check(browser, width)
        browser.close()
