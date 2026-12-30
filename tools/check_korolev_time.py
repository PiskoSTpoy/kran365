"""Почасовой выезд вышки в Королёв. Проверка копии заявки без сети и системного буфера."""
import argparse
from pathlib import Path
from urllib.parse import unquote_plus

from playwright.sync_api import expect, sync_playwright

import check_catalog_order as cat


def run(browser, width):
    page = browser.new_page(
        viewport={"width": width, "height": 840}, reduced_motion="reduce",
        offline=True, service_workers="block", is_mobile=width < 700, has_touch=width < 700,
    )
    page.context.route("**/*", cat.offline)
    page.set_default_timeout(5000)
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => { window.draft = text; }}
    })""")
    errors, requests = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: requests.append((req.method, unquote_plus(req.url))))
    page.goto(cat.HOST + "/geo/korolev/")
    q = page.locator
    panel = q("#orderForm #kl-short")
    start, end = q('#kl-start[type="time"]'), q('#kl-end[type="time"]')
    result = q("output#kl-hours")
    note = q("#orderForm #kl-time-note")
    shifts = q("#local-lift-shifts")
    label = "Время для вышки"

    def draft():
        q("#orderForm").evaluate("form => { window.draft = null; form.requestSubmit(); }")
        text = page.evaluate("window.draft")
        assert text and text == q("#order-copy-text").input_value(), text
        assert "Королёв" in text, text
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        return text

    def check_interval(first, last, duration):
        start.fill(first)
        end.fill(last)
        expect(result).to_contain_text(duration)
        value = note.input_value()
        assert first in value and last in value and duration in value, value
        if last < first:
            expect(result).to_contain_text("следующего дня")
            assert "следующего дня" in value, value
        text = draft()
        assert text.count(label + ": " + value) == 1, text
        assert "₽" not in text, text
        return value

    q("a#kl-hours-pick").click()
    expect(q("#local-mode")).to_have_value("lift")
    expect(shifts).to_have_value("short")
    expect(panel).to_be_visible()
    expect(result).to_be_visible()
    expect(note).to_be_hidden()
    expect(note).to_have_attribute("data-lift-detail", label)
    q("#f-phone").fill("70000000000")
    q("#f-consent").check()
    expect(note).to_have_value("")
    start.fill("09:00")
    assert "09:00" in note.input_value() and "3 ч" not in note.input_value()
    daytime = check_interval("09:00", "12:00", "3 ч 0 мин")
    night = check_interval("23:30", "01:00", "1 ч 30 мин")
    assert daytime not in q("#order-copy-text").input_value()

    end.fill("23:30")
    expect(q("#order-copy-text")).to_have_value("")
    expect(result).to_contain_text("совпадают")
    equal = draft()
    assert "совпадают" in equal and "23:30" in equal, equal
    for value in (result.inner_text(), equal):
        assert all(token not in value for token in ("На площадке", "1 ч 30 мин", "24 ч", "0 ч 0 мин")), value

    check_interval("23:30", "01:00", "1 ч 30 мин")
    shifts.select_option("1")
    expect(panel).to_be_hidden()
    expect(start).to_have_value("")
    expect(end).to_have_value("")
    expect(note).to_have_value("")
    expect(q("#order-copy-text")).to_have_value("")
    text = draft()
    assert all(token not in text for token in (label, night, "23:30", "01:00")), text
    assert not errors, errors
    assert all(method == "GET" and "70000000000" not in url and "23:30" not in url
               for method, url in requests), requests
    page.close()
    print(width, "Королёв, короткий выезд, полночь, равное время и смена OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            run(browser, size)
        browser.close()
