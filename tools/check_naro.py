"""График подачи крана и вышки в Наро-Фоминске. Только локальная копия заявки."""
from urllib.parse import unquote_plus

from playwright.sync_api import expect, sync_playwright

from check_catalog_order import HOST, offline


URL = "/geo/naro-fominsk/"
TOWN = "Наро-Фоминск"
ADDRESS = "Корпус 7289, ворота 2"
COMMENT = "Согласовать разгрузку 5147"
FIELDS = {"nf-start": "09:00", "nf-crane": "150", "nf-gap": "30", "nf-lift": "330"}


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 850},
                            is_mobile=width < 700, has_touch=width < 700,
                            reduced_motion="reduce", service_workers="block", offline=True)
    page.context.route("**/*", offline)
    page.set_default_timeout(5000)
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => { window.draft = text; }}
    })""")
    errors, calls = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: calls.append((req.method, unquote_plus(req.url))))
    page.goto(HOST + URL)
    q = page.locator
    kind = q("#f-nf-kind")
    result = q("#nf-result")
    apply = q("#nf-apply")
    saved = q("#nf-applied")
    plan = saved.locator("#f-nf-plan")
    copy_text = q("#order-copy-text")

    def draft():
        expect(q("#f-order-address")).to_have_value(ADDRESS)
        expect(q("#f-comment")).to_have_value(COMMENT)
        q("#orderForm").evaluate("form => { window.draft = null; form.requestSubmit(); }")
        text = page.evaluate("window.draft")
        assert text and text == copy_text.input_value(), text
        assert all(part in text for part in (TOWN, ADDRESS, COMMENT)), text
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        return text

    def transfer(*times):
        expect(apply).to_be_enabled()
        for part in times:
            expect(result).to_contain_text(part)
        apply.click()
        expect(kind).to_have_value("Обе машины")
        expect(saved).to_be_visible()
        value = plan.input_value()
        assert all(part in value for part in times), value
        text = draft()
        assert "Обе машины" in text and text.count(value) == 1, text
        return value

    def cleared(previous):
        expect(saved).to_be_hidden()
        expect(plan).to_have_value("")
        expect(copy_text).to_have_value("")
        assert previous not in draft()

    expect(q("#f-order-area")).to_have_value(TOWN)
    assert plan.evaluate("el => el.readOnly")
    expect(apply).to_be_disabled()
    q("#f-phone").fill("70000000000")
    q("#f-consent").check()
    q("#f-order-address").fill(ADDRESS)
    q("#f-comment").fill(COMMENT)
    for field, value in FIELDS.items():
        q("#" + field).fill(value)
    for field, value in FIELDS.items():
        target = q("#" + field)
        target.fill("")
        expect(apply).to_be_disabled()
        expect(plan).to_have_value("")
        target.fill(value)
    for field in ("nf-crane", "nf-gap", "nf-lift"):
        target = q("#" + field)
        for invalid in ("-1", "1.5"):
            target.fill(invalid)
            expect(apply).to_be_disabled()
        target.fill("0")
        assert apply.is_enabled() == (field == "nf-gap"), field
        target.fill(FIELDS[field])

    for token in ("ожидание 180 мин", "510 мин", "сверх 8 ч на 30 мин", "330 мин", "запас 150 мин"):
        expect(result).to_contain_text(token)
    day = transfer("09:00", "11:30", "12:00")
    assert all(token in day for token in ("пауза 30 мин", "510 мин", "330 мин")), day
    q("#nf-gap").fill("31")
    cleared(day)
    q("#nf-gap").fill("30")
    q("#nf-start").fill("23:30")
    night = transfer("23:30", "02:30 следующего дня", "08:00 следующего дня")
    kind.select_option("Автовышка")
    cleared(night)
    expect(kind).to_have_value("Автовышка")
    night = transfer("23:30", "02:30")
    q("#nf-remove").click()
    cleared(night)
    assert not errors, errors
    assert all(method == "GET" and not any(v in url for v in ("7289", "5147", "70000000000"))
               for method, url in calls), calls
    page.close()
    print(width, "Наро-Фоминск, график двух машин, полночь, редактирование и копия заявки OK")


def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width)
        browser.close()


if __name__ == "__main__":
    test()
