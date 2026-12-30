"""Воскресенск. Проверка времени на двух адресах и локальной копии заявки."""
import re
from urllib.parse import unquote_plus

from playwright.sync_api import expect, sync_playwright

from check_catalog_order import HOST, offline


URL = "/geo/voskresensk/"
SECOND = "Белоозёрский, въезд 1789"


def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(reduced_motion="reduce", service_workers="block")
        page.context.route("**/*", offline)
        page.set_default_timeout(5000)
        page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
            value: {writeText: async text => { window.draft = text; }}
        })""")
        errors, requests = [], []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("request", lambda req: requests.append((req.method, unquote_plus(req.url))))
        q = page.locator
        machine = q("#vs-kind")
        kind = q("#f-vosk-kind")
        plan = q("#f-vosk-plan")
        apply = q("#vs-apply")
        result = q("#vs-result")
        minutes = {"first": "180", "second": "210", "trip": "45", "wait": "15"}

        def fits():
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url

        def copy():
            q("#orderForm").evaluate("form => { window.draft = null; form.requestSubmit(); }")
            draft = page.evaluate("window.draft")
            assert draft and draft == q("#order-copy-text").input_value(), draft
            fits()
            return draft

        def transfer(expected):
            expect(apply).to_be_enabled()
            text = result.inner_text()
            assert re.search(r"(?<!\d)450(?!\d)", text) and re.search(r"(?<!\d)30(?!\d)", text), text
            apply.click()
            expect(kind).to_have_value(expected)
            assert "450" in plan.input_value(), plan.input_value()
            draft = copy()
            for detail in ("450", expected, SECOND, "Воскресенск"):
                assert detail in draft, (detail, draft)

        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 850})
            page.goto(HOST + URL)
            expect(q("#f-order-area")).to_have_value("Воскресенск")
            expect(machine).to_have_value("Автовышка")
            expect(apply).to_be_disabled()
            q("#f-phone").fill("70000000000")
            q("#f-consent").check()
            q("#f-vosk-second").fill(SECOND)
            for key, value in minutes.items():
                q("#vs-" + key).fill(value)
            transfer("Автовышка")

            q("#vs-trip").fill("46")
            expect(plan).to_have_value("")
            expect(q("#order-copy-text")).to_have_value("")
            assert "450" not in copy()
            q("#vs-trip").fill("45")
            machine.select_option("Автокран")
            transfer("Автокран")
            kind.select_option("Автовышка")
            expect(plan).to_have_value("")
            assert "450" not in copy()

            for key, value in minutes.items():
                field = q("#vs-" + key)
                for bad in ("", "-1", "1.5", "1441"):
                    field.fill(bad)
                    expect(apply).to_be_disabled()
                    expect(plan).to_have_value("")
                field.fill("0")
                assert apply.is_enabled() == (key in ("trip", "wait")), key
                field.fill("1440")
                expect(apply).to_be_enabled()
                field.fill(value)

            machine.select_option("Автовышка")
            transfer("Автовышка")
            q("#vs-reset").click()
            for key in minutes:
                expect(q("#vs-" + key)).to_have_value("")
            expect(apply).to_be_disabled()
            expect(plan).to_have_value("")
            expect(q("#f-vosk-second")).to_have_value(SECOND)
            fits()
            assert not errors, errors
            assert all(method == "GET" and "1789" not in url and "70000000000" not in url
                       for method, url in requests), requests
            print(width, "Воскресенск, техника, второй адрес, минуты, копирование и сброс OK")
        browser.close()


if __name__ == "__main__":
    test()
