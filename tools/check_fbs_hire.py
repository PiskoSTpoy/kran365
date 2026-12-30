"""Offline browser checks for a mixed FBS order, staging and crane hire."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

import check_catalog_order as catalog
from check_catalog_order import HOST, offline
from data_blog_daily_20260927 import FBS_HEAVY

URL = HOST + "/blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/"


def check(page, width):
    page.route("**/*", offline)
    page.set_default_timeout(4000)
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard',
        {value: {writeText: async text => {window.draft = text;}}});""")
    page.goto(URL)
    q = page.locator
    assert q("[data-block]").count() == len(FBS_HEAVY) == 14
    assert q("#arenda-krana-dlya-fbs").is_visible()
    assert q("#mass-apply").is_hidden()
    assert q("#mass-panel").is_visible()
    for mark, *_, weight in FBS_HEAVY:
        block = q(f'[data-block="{mark}-Т"]')
        assert int(block.get_attribute("data-kg")) == weight
    result = lambda: " ".join(q("#mass-result").inner_text().split())
    q('[data-block="24.4.6-Т"]').fill("12")
    q('[data-block="12.5.6-Т"]').fill("8")
    assert "21 920 кг" in result() and "₽" not in result()
    q("#mass-staged").fill("0")
    assert "монтажа — 20." in result()
    q("#mass-shifts").select_option("1")
    assert "23 880 ₽" in result() and "1 194 ₽" in result()
    for wrong in ("21", "1,5", "-1"):
        q("#mass-staged").fill(wrong)
        assert "от 0 до 20" in result()
        assert q("#mass-apply").is_hidden()
    q("#mass-staged").fill("8")
    q("#mass-shifts").select_option("2")
    assert "монтажа — 28." in result() and "47 760 ₽" in result() and "2 388 ₽" in result()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    q("#mass-apply").click()
    assert q("#mass-summary").is_visible()
    q("#f-phone").fill("+7 (999) 000-00-00")
    q("#f-consent").check(force=True)
    q('form button[type="submit"]').click()
    page.wait_for_function("typeof window.draft === 'string'")
    draft = " ".join(page.evaluate("window.draft").split())
    for token in ["21 920 кг", "монтажа — 28.", "2 × 8 ч", "47 760 ₽", "Без подачи", URL]:
        assert token in draft, token
    q("#mass-staged").fill("11")
    assert q("#mass-summary").input_value() == ""
    assert q("#mass-summary").is_hidden()
    q("#mass-clear").click()
    assert all(not q("#mass-" + key).input_value() for key in ["staged", "shifts"])
    assert q("#mass-apply").is_hidden()
    # Масса изделия по поставке и ручные данные подъёма — независимые величины.
    qty = q('[data-block="24.4.6-Т"]')
    weight = q('[data-document-kg="24.4.6-Т"]')
    assert q('[data-document-kg]').count() == 14
    weight.fill('1308')
    assert q('#mass-apply').is_hidden() and 'количество' in result()
    qty.fill('12')
    for invalid in ['-3', '0', '1,1234', '12e2', '9999999999999999999']:
        weight.fill(invalid)
        assert q('#mass-apply').is_hidden(), invalid
    weight.fill('1308,5')
    assert '15 702 кг' in result(), result()
    weight.fill('1308')
    q('[data-block="12.5.6-Т"]').fill('8')
    assert '22 016 кг' in ' '.join(q('#mass-jump').inner_text().split())
    q('#mass-jump').click()
    assert q('#mass-staged').is_visible()
    assert '22 016 кг' in result() and '1 308 кг' in result() and '790 кг' in result()
    assert 'по документу поставщика' in result() and 'справочно по ГОСТ' in result()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    q('#mass-apply').click()
    q('a[href="#fbs-schedule"]').click()
    assert q('#fbs-schedule').evaluate('e=>e.selectedIndex') == 3
    q('#fbs-arrival').fill('Фура к 13:30, 2 часа на разгрузку')
    for key, value in [('mass','1,35'), ('pickup','6'), ('reach','10')]:
        field = q('#f-lift-' + key)
        field.evaluate('e=>{const d=e.closest("details"); if(d) d.open=true;}')
        field.fill(value)
    q('a[href="#order"]').filter(has_text="Запросить расчёт автокрана с оператором").click()
    page.evaluate("window.draft=null")
    q('form button[type="submit"]').click()
    page.wait_for_function("typeof window.draft === 'string'")
    draft = ' '.join(page.evaluate('window.draft').split())
    for token in ['22 016 кг','по документу поставщика','13:30','Сравнить две сметы','1,35','Вылет при заборе (м): 6','Вылет при установке (м): 10']:
        assert token in draft, draft
    weight.fill('1300')
    assert not q('#mass-summary').input_value() and not q('#order-copy-text').input_value()
    assert '21 920 кг' in result()
    q('#mass-clear').click()
    assert not weight.input_value() and q('#f-lift-mass').input_value()=='1,35'
    assert q('#fbs-arrival').input_value().startswith('Фура')
    page.reload()
    assert not q('[data-block-reach]:visible').count()
    for mark, n, reach in [('24.6.6-Т','6','9'), ('24.4.6-Т','8','15')]:
        q(f'[data-block="{mark}"]').fill(n)
        radius = q(f'[data-block-reach="{mark}"]')
        radius.fill('-1')
        assert q('#mass-apply').is_hidden()
        radius.fill(reach)
    q('#mass-staged').fill('8')
    q('#mass-apply').click()
    assert q('#fbs-schedule').evaluate('e=>e.selectedIndex') == 4
    q('#f-phone').fill('70000000000')
    q('#f-consent').evaluate('e=>e.checked=true')
    page.evaluate("document.getElementById('orderForm').requestSubmit()")
    mixed = page.evaluate('window.draft')
    for flag in ['монтажа — 22.', 'Часть с машины на фундамент', 'вылет при укладке 9 м', 'вылет при укладке 15 м']:
        assert flag in mixed, mixed
    radius.fill('14,5')
    assert q('#mass-summary').input_value()=='' and q('#fbs-schedule').input_value()==''
    q('#mass-apply').click()
    assert '14,5 м' in q('#mass-summary').input_value()
    q('#mass-clear').click()
    assert not q('[data-block-reach]:visible').count()
    assert not radius.input_value()
    stage = q('#mass-stage')
    schedule = q('#fbs-schedule')
    assert stage.input_value() == 'both'
    qty.fill('20')
    radius.fill('12')
    q('#mass-staged').fill('20')
    assert 'монтажа — 40.' in result()
    q('#mass-apply').click()
    assert schedule.evaluate('e=>e.selectedIndex') == 2
    q('#fbs-arrival').fill('Фура в 08:30')

    def copy():
        page.evaluate('window.draft = null; document.getElementById("orderForm").requestSubmit()')
        page.wait_for_function("typeof window.draft === 'string'")
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        return ' '.join(page.evaluate('window.draft').split())

    stage.select_option('unload')
    assert q('#mass-staged').is_hidden() and q('#mass-summary').is_hidden()
    assert radius.is_hidden() and q('#mass-unload-hint').is_visible()
    assert not schedule.input_value()
    q('#mass-apply').click()
    unload = copy()
    for token in ['Только разгрузка', 'подъёмов за этот этап: 20.', '08:30', 'минимальную оплату']:
        assert token in unload, unload
    assert 'при укладке 12 м' not in unload and 'монтажа — 40' not in unload and '₽' not in unload
    stage.select_option('install')
    assert not q('#mass-summary').input_value() and not q('#order-copy-text').input_value()
    assert radius.is_visible() and q('#mass-install-hint').is_visible()
    q('#mass-shifts').select_option('1')
    q('#mass-apply').click()
    assert q('#fbs-arrival').is_hidden()
    install = copy()
    for token in ['Только монтаж', 'подъёмов за этот этап: 20.', 'при укладке 12 м', '23 880 ₽']:
        assert token in install, install
    assert '08:30' not in install and 'минимальную оплату' not in install
    q('a[href="#fbs-schedule"]').click()
    assert not q('#mass-summary').input_value() and not q('#order-copy-text').input_value()
    assert q('#fbs-arrival').is_visible() and '08:30' in q('#fbs-arrival').input_value()
    stage.select_option('both')
    assert q('#mass-staged').is_visible() and 'монтажа — 40.' in result()
    q('#mass-apply').click()
    assert 'Сравнить две сметы' in copy()
    schedule.select_option(index=6)
    assert q('#mass-summary').is_hidden() and q('#fbs-arrival').is_hidden()
    stage.select_option('unload')
    q('#mass-apply').click()
    assert 'Только разгрузка' in copy()
    q('#mass-clear').click()
    assert stage.input_value() == 'both' and q('#mass-staged').is_visible()
    assert not schedule.input_value() and not q('#mass-summary').input_value()
    print(width, "OK", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    catalog.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 840}, reduced_motion="reduce")
            check(page, width)
            page.close()
        browser.close()
