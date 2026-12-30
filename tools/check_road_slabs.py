"""Расчёт дорожных плит и данные в заявке. Реальные запросы заблокированы."""
from playwright.sync_api import sync_playwright
import check_catalog_order as cat
from road_slabs import URL, BLOG


def check(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 825}, reduced_motion='reduce')
    page.route('**/*', cat.offline)
    errors, methods = [], set()
    page.on('request', lambda req: methods.add(req.method))
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(4200)
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    q = page.locator

    def fit():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url

    def draft():
        q('#f-phone').fill('70000000000')
        q('#f-consent').evaluate('e=>e.checked=true')
        return page.evaluate("()=>{window.draft='';document.getElementById('orderForm').requestSubmit();return window.draft}").replace(chr(160), ' ')

    for city, anchor, place in [('podolsk', 'plity-podolsk', 'Подольск'), ('mytishchi', 'plity-mytishchi', 'Мытищи'),
                                ('balashiha', 'kirpich-balashiha', 'Балашиха')]:
        page.goto(cat.HOST+'/geo/'+city+'/')
        fit()
        q('#'+anchor+' ~ p a[data-local-mode="crane"][data-class="25"]').first.click()
        assert q('#local-crane-class').input_value() == '25'
        text = draft()
        assert all(x in text for x in (place, 'Автокран 25 т', '23 880')), text
    for city, place, i, mark in [('mytishchi', 'Мытищи', 0, 'ПДН-14'), ('mytishchi', 'Мытищи', 1, 'ПДН 2-3'),
                                 ('podolsk', 'Подольск', 0, '1П30-18-30')]:
        page.goto(cat.HOST+'/geo/'+city+'/')
        q('a[href^="'+URL+'#raschet?"]').nth(i).click()
        assert q('#road-mark').input_value() == mark and q('#f-order-area').input_value() == place
        assert q('#road-apply').is_disabled()
        q('#road-count').fill('8')
        q('#road-stack').fill('9')
        q('#road-shifts').fill('1')
        assert q('#road-apply').is_disabled()
        q('#road-stack').fill('3')
        assert '11' in q('#road-result').inner_text() and '₽' not in q('#road-result').inner_text()
        q('#road-25').check()
        result = q('#road-result').inner_text().replace(chr(160), ' ')
        assert '23 880' in result and '2985₽' in result.replace(' ', ''), result
        fit()
        q('#road-apply').click()
        assert q('#road-selection').is_visible()
        text = draft()
        assert all(x in text for x in (place, mark, '23 880', '11', 'План укладки')), text
        assert text.count('План укладки') == 1
        fit()
        q('#road-stack').fill('8')
        assert q('#road-selection').is_hidden() and 'План укладки' not in draft()
        q('#road-shifts').fill('2')
        q('#road-apply').click()
        assert '47 760' in draft() and 'подъёмов — 16' in draft()
        q('#road-remove').click()
        assert 'План укладки' not in draft()
    for slug, mark in BLOG.items():
        page.goto(cat.HOST+'/blog/'+slug+'/')
        q('a[href^="'+URL+'#raschet?"]').first.click()
        assert q('#road-mark').input_value() == mark and not q('#f-order-area').input_value()
    page.goto('about:blank')
    page.goto(cat.HOST+URL+'#raschet?place=random&mark=bad')
    assert not q('#road-mark').input_value() and not q('#f-order-area').input_value()
    assert not errors and methods == {'GET'}, (errors, methods)
    page.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w in (320, 390, 1280):
            check(browser, w)
        browser.close()
