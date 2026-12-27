"""Проверка выбора моделей, смен и городских заявок в опубликованной копии сайта."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as catalog


def run(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 880}, reduced_motion="reduce")
    page.set_default_timeout(5000)
    page.route("**/*", catalog.offline)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    q = page.locator

    def layout():
        assert page.evaluate("document.body.scrollWidth <= innerWidth"), page.url
        assert not errors, errors

    for length, tonnes in [(31, 25), (42, 60)]:
        page.goto(catalog.HOST + '/avtokrany/')
        href = f'/avtokrany/{tonnes}-tonn/#strela-{length}-m'
        q(f'.ptable a[href="{href}"]').first.click()
        page.wait_for_url(catalog.HOST + href)
        assert q('.crane-terms a').is_visible()
        assert q(f'#strela-{length}-m').evaluate("e=>e.getBoundingClientRect().top<innerHeight")
        if tonnes == 25:
            target = q('[data-request-model*="55713-5В-4"]')
            target.click()
            assert '55713-5В-4' in q('#f-crane-model').input_value()
        else:
            assert '135 740' in q('.crane-terms').inner_text()
            q('.crane-terms a').click()
            q('#kk-shifts').fill('2')
            assert '135740' in ''.join(q('#kk-price').inner_text().split()), q('#kk-price').inner_text()
        layout()

    for city, tonnes in [('pushkino', 25), ('shchelkovo', 32)]:
        page.goto(catalog.HOST + f'/geo/{city}/')
        for days in (1, 2):
            choice = f'Автокран {tonnes} т, смен: {days}'
            q(f'[data-order-crane="{choice}"]').first.click()
            if city == 'shchelkovo':
                assert q('#local-mode').input_value() == 'crane'
                assert q('#local-crane-class').input_value() == str(tonnes)
                assert q('#local-crane-shifts').input_value() == str(days)
                assert str(days * 27870) in ''.join(q('#local-quote').input_value().split())
            else:
                assert choice in q('#f-rental-plan').input_value()
            layout()
    for h, cost in [(18, 19110), (21, 19900), (28, 21300), (32, 23880)]:
        for shifts in (1, 2):
            page.goto(catalog.HOST + '/blog/avtovyshka-spil-vysokih-derevev/')
            layout()
            href = f'/avtovyshki/{h}-metrov/#order?shifts={shifts}'
            cell = q(f'.ptable a[href="{href}"]')
            assert str(cost * shifts) in ''.join(cell.inner_text().split())
            cell.click()
            page.wait_for_url(catalog.HOST + href)
            assert q('#f-platform-class').input_value() == f'{h} м'
            assert q('#f-platform-shifts').input_value() == str(shifts)
            assert str(cost * shifts) in ''.join(q('#platform-total').inner_text().split())
            layout()
    print(width, 'OK, 2 crane sizes, 4 city choices, 8 lift estimates')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        for width in (320, 1280):
            run(chromium, width)
        chromium.close()
