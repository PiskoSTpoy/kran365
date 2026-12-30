"""Переход из списка округов МО в Лобню и обе карточки техники без сети."""
from urllib.parse import quote, urlsplit

from playwright.sync_api import expect, sync_playwright

import check_catalog_order as catalog


REGION = "/geo/moskovskaya-oblast/#mo-46740000"
CITY = "/geo/lobnya/"
TOWN = "Лобня"


def check(browser, width):
    page = browser.new_page(
        viewport={"width": width, "height": 840}, reduced_motion="reduce",
        is_mobile=width < 700, has_touch=width < 700, service_workers="block",
    )
    page.context.route("**/*", catalog.offline)
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    q = page.locator

    def check_width():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url

    page.goto(catalog.HOST + REGION)
    ids = q("[data-mo-item]").evaluate_all("items => items.map(item => item.id)")
    assert len(ids) == len(set(ids)) == 56, ids
    row = q("#mo-46740000")
    expect(row).to_have_attribute("data-town", TOWN)
    if not row.is_visible():
        row.locator("xpath=ancestor::details[1]/summary").click()
    delivery = row.get_by_role("link", name="Условия подачи", exact=True)
    expect(delivery).to_have_count(1)
    expect(delivery).to_have_attribute("href", CITY)
    expect(row.locator(f'a[href="{CITY}"]')).to_have_count(1)
    check_width()
    delivery.click()
    page.wait_for_url(catalog.HOST + CITY)
    check_width()

    def follow(path, anchor, shifts, town_input, shift_input):
        href = f"{path}#{anchor}?place={quote(TOWN)}&shifts={shifts}"
        link = q(f'a[href="{href}"]:visible').first
        expect(link).to_be_visible()
        link.click()
        page.wait_for_url(lambda url: urlsplit(url).path == path)
        expect(q(town_input)).to_have_value(TOWN)
        expect(q(shift_input)).to_have_value(str(shifts))
        check_width()

    follow("/avtokrany/25-tonn/", "rent", 1, "#f-order-area", "#kk-shifts")
    page.goto(catalog.HOST + CITY)
    follow("/avtovyshki/28-metrov/", "order", 2, "#f-platform-place", "#f-platform-shifts")
    expect(q("#f-platform-short")).not_to_be_checked()
    assert not errors, errors
    page.close()
    print(f"{width}px OK — 56 округов, Лобня, кран 25 т на смену, вышка 28 м на две")


if __name__ == "__main__":
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for viewport_width in (360, 1366):
            check(chromium, viewport_width)
        chromium.close()
