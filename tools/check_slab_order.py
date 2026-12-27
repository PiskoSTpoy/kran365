"""Проверка выбора места выгрузки и текста заявки без отправки данных."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat
import slab_order as slab


def test(browser, width, shots):
    page = browser.new_page(viewport={'width': width, 'height': 840}, reduced_motion='reduce')
    q = page.locator
    page.set_default_timeout(5000)
    requests, errors = [], []
    page.on('request', lambda r: requests.append(r.method))
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route('**/*', cat.offline)
    page.add_init_script("""Object.defineProperty(navigator,'clipboard',
        {value:{writeText:async s=>window.draft=s}});""")
    page.goto(cat.HOST + '/blog/' + slab.SLUG + '/')

    def photo(target, name):
        if shots:
            q(target).first.evaluate('el=>window.scrollBy(0,el.getBoundingClientRect().top-80)')
            page.wait_for_timeout(400)
            page.screenshot(path=str(shots / f'{name}54-{width}.png'))

    def copy():
        return page.evaluate("""()=>{
          window.draft='';
          document.getElementById('orderForm').requestSubmit();
          return window.draft;
        }""").replace(chr(160), ' ')

    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    q('a[href="#' + slab.PRICE_ID + '"]').first.click()
    assert page.url.endswith('#' + slab.PRICE_ID)
    photo('#' + slab.PRICE_ID, 'rate')
    photo('#kogda-nuzhen-kran-a-ne-manipulyator', 'mode')
    q('[data-slab-mode="1"]').click()
    assert page.url.endswith('#order')
    assert q('#f-slab-mode').input_value() == 'В штабель'
    photo('#f-order-window', 'form')
    q('#f-phone').fill('79000000000')
    q('#f-consent').evaluate('el=>el.checked=true')
    fields = {'order-address': 'Балашиха, КПП 7', 'order-window': '15 января к 8',
              'slab-load': 'ПБ 60-12, 6 шт. по 2454 кг', 'slab-arrival': '9 и 14 часов',
              'lift-pickup': '7,5', 'lift-reach': '12', 'lift-height': '4', 'crane-access': '12 × 12'}
    for key, value in fields.items():
        q('#f-' + key).fill(value)
    assert q('#f-lift-mass').input_value() == ''
    draft = copy()
    assert 'В штабель' in draft and all(s in draft for s in fields.values()), draft
    q('[data-slab-mode="2"]').click()
    assert not q('#order-copy-text').is_visible()
    draft = copy()
    assert 'Сразу на монтаж' in draft and 'В штабель' not in draft
    q('#f-slab-mode').select_option(index=3)
    assert 'Оба варианта' in copy()
    q('#f-slab-mode').select_option(index=0)
    assert 'Разгрузка плит:' not in copy()
    assert not errors and set(requests) == {'GET'}, errors
    print(width, 'OK')
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=cat.ROOT)
    parser.add_argument('--shots', type=Path)
    args = parser.parse_args()
    cat.ROOT = args.root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            test(browser, width, args.shots)
        browser.close()
