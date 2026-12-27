"""Check location, shift and crane selection in order drafts without sending a form."""
from playwright.sync_api import sync_playwright
from check_catalog_order import HOST, offline


def run():
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for width in (360, 1280):
            p = b.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
            p.set_default_timeout(3500)
            p.route("**/*", offline)
            errors = []
            p.on("pageerror", lambda e: errors.append(str(e)))
            p.add_init_script("""
              Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => window.draft = text}});
              window.print = () => { window.sheet = document.getElementById('shift-sheet').textContent; };
            """)
            q = p.locator

            def go(path):
                p.goto(HOST + path)
                q("#f-phone").fill("70000000000")
                q("#f-consent").evaluate("e => e.checked = true")

            def click(sel):
                q(sel).evaluate("e => e.click()")

            def draft():
                p.evaluate("window.draft = ''")
                click("#orderForm button[type=submit]")
                text = p.evaluate("window.draft")
                assert "Телефон" in text
                return text

            go("/")
            q("#kk-type").select_option(label="Самосвал")
            click("#kk-request")
            assert "Самосвал" in draft()
            for name in ("load", "height", "radius"):
                q("#pk-" + name).select_option(index=2)
            click("#pk-request")
            text = draft()
            assert "Самосвал" not in text and "Параметры подъёма" in text and "нужен подбор" in text, text
            click("#kk-request")
            assert "Самосвал" in draft() and "Параметры подъёма" not in draft()
            q("#kk-type").select_option(label="Автокран 25 т")
            click("#kk-request")
            click("#pk-request")
            assert "Автокран 25 т" in draft() and "Параметры подъёма" in draft()

            for slug, old, new in [("moskva", "Новая Москва", "Зеленоград"),
                                   ("moskovskaya-oblast", "Видное", "Долгопрудный")]:
                go("/geo/" + slug + "/")
                click(f'[data-order-area="{old}"]')
                q("#f-order-address").fill("КПП 128")
                q("#f-order-window").fill("Сегодня 17:00")
                if slug != "moskva":
                    q("#kk-type").select_option("/avtokrany/25-tonn/")
                    q("#kk-mode").select_option("km")
                    for key, number in [("out",18),("back",22),("trips",1),("rate",100)]:
                        q("#kk-" + key).fill(str(number))
                    assert "27880" in "".join(draft().split())
                click(f'[data-order-area="{old}"]')
                assert "КПП 128" in draft()
                click(f'[data-order-area="{new}"]')
                text = draft()
                assert new in text and "17:00" in text and "КПП 128" not in text, text
                if slug != "moskva":
                    assert "27880" not in "".join(text.split()) and not q("#f-delivery").input_value()
                    assert not q("#kk-mode").input_value() and not q("#kk-out").input_value()
                    q("#kk-mode").select_option("flat")
                    q("#kk-flat").fill("12500")
                    assert "36380" in "".join(draft().split())
                click(f'[data-order-area="{old}"]')
                assert "КПП 128" in draft() and "36380" not in "".join(draft().split())

            for city, label in [("balashiha","Балашиха"),("podolsk","Подольск"),("shchelkovo","Щёлково")]:
                go("/geo/" + city + "/")
                assert q("#autocrane-estimate").is_visible()
                q("#kk-shifts").fill("2")
                q("#kk-overnight").select_option("return")
                assert "47760" in "".join(q("#kk-price").inner_text().split())
                click("#kk-request")
                text = draft()
                assert q('#local-crane-shifts').input_value() == "2"
                assert "47760" in ''.join(text.split())
                assert all(x in text for x in (label, "Автокран 25 т", "× 2", "возвращается")), text
                if city == "balashiha":
                    q("#f-comment").fill("Станок на палете")
                    click("[data-local-offroad]")
                    text = draft()
                    assert all(x in text for x in ("Дятловка", "6×6", "25 т", "Станок на палете", "смен — 2")), text
                    assert "₽" not in text and q("#local-crane-card").is_hidden()
                    assert q("#f-drive").is_visible()
                    assert "по запросу" in q('#local-crane-class option:checked').text_content()
                    q('#local-crane summary').click()
                    q('#f-crane-access').fill("Проём 317")
                    assert 'Проём 317' in draft()
                    q('#local-mode').select_option('lift')
                    text = draft()
                    assert '6×6' not in text and 'Проём 317' not in text
                    q('#local-mode').select_option('crane')
                click("#kk-print")
                assert "47760" in "".join(p.evaluate("window.sheet").split())
                p.evaluate("window.dispatchEvent(new Event('afterprint'))")
                q("#kk-type").select_option("/avtokrany/50-tonn/")
                click("#kk-request")
                assert "6×6" not in draft() and "Автокран 50 т" in draft()
                assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), city
                q("#kk-type").select_option("/avtokrany/200-tonn/")
                assert q("#kk-price").inner_text() == "По запросу"
            assert not errors, errors
            print(width, "OK")
            p.close()
        b.close()


if __name__ == "__main__":
    run()
