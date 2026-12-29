"""Offline browser checks for a mixed FBS order, staging and crane hire."""
from playwright.sync_api import sync_playwright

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
    print(width, "OK", flush=True)


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 840}, reduced_motion="reduce")
            check(page, width)
            page.close()
        browser.close()
