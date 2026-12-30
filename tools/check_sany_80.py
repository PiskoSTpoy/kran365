"""Offline model selection, quote and internal links for the two SANY 80 t cranes."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
import check_catalog_order as cat

SANY = "/avtokrany/marki/sany/"
LENGTH = "/avtokrany/strela-50-metrov/"
CLASS = "/avtokrany/80-tonn/"
BOTH = ("SANY STC800T5", "SANY STC800")


def run(browser, width):
    ctx = browser.new_context(offline=True, service_workers="block", reduced_motion="reduce",
                              viewport={"width": width, "height": 880})
    ctx.route("**/*", cat.offline)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.draft=t}})")
    p = ctx.new_page()
    p.set_default_timeout(3500)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.method) if r.method != "GET" else None)
    q = p.locator
    for url in (SANY, LENGTH, CLASS):
        p.goto(cat.HOST + url)
        p.add_style_tag(content="html,*{scroll-behavior:auto!important;transition:none!important}")
        for target in {SANY, LENGTH, CLASS} - {url}:
            href = q(f'a[href^="{target}"]').first.get_attribute("href")
            if "#" in href:
                file = cat.ROOT / target.lstrip("/") / "index.html"
                assert f'id="{href.split("#")[1]}"' in file.read_text("utf8")
        options = q("#f-crane-model option").all_text_contents()
        if url == LENGTH:
            assert BOTH[0] not in options
            row = q("#stoimost + p + .ptable-wrap tbody tr").filter(has_text=BOTH[1])
            assert row.locator("td").all_text_contents()[1:] == ["По запросу", "По запросу"]
        if url == SANY:
            q("#f-crane-model").select_option("SANY STC500T5")
            q("#model-shifts").fill("2")
            assert "₽" in q("#model-plan").inner_text()
        q("#f-phone").fill("70000000000")
        q("#f-consent").evaluate("e=>e.checked=true")
        for model in (BOTH[1:] if url == LENGTH else BOTH):
            assert options.count(model) == 1
            q(f'[data-request-model="{model}"]').first.click()
            assert q("#f-crane-model").input_value() == model
            p.evaluate("window.draft=null")
            q("#orderForm button[type=submit]").evaluate("e=>e.click()")
            draft = p.evaluate("window.draft")
            assert draft and model in draft and "₽" not in draft and "STC500T5" not in draft, draft
            assert model != BOTH[1] or BOTH[0] not in draft
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors, errors
    ctx.close()
    print(width, "OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=cat.ROOT)
    cat.ROOT = parser.parse_args().root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in (320, 390, 1280):
            run(browser, size)
        browser.close()
