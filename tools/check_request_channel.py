"""Проверка формы Яндекса и двух графиков для двора. Сеть и реальный буфер не используются."""
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


ROOT = Path.cwd().resolve()
HOST = "https://kran365.ru"
YANDEX = "https://yandex.ru/business/widget/request/company/70687106645"
PAGES = {
    "/": "Автовышка",
    "/avtokrany/": "Автокран",
    "/avtovyshki/": "Автовышка",
    "/blog/kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita/": "Статья",
}
MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css"}
LINK = f'[data-order-next] a[href="{YANDEX}"]'
TAG = "Тестовый объект"
PHONE = "70000000161"


def check(browser, path, category, width):
    blocked = []
    def serve(route):
        req = route.request
        url = urlsplit(req.url)
        if req.method != "GET" or req.url.startswith(YANDEX):
            blocked.append(req.method + " " + url.path)
            return route.abort()
        if url.netloc != "kran365.ru" or url.scheme != "https":
            return route.abort()
        local = (ROOT / url.path.lstrip("/")).resolve()
        if url.path.endswith("/"):
            local = local / "index.html"
        if ROOT not in local.parents or local.suffix not in MIME or not local.is_file():
            return route.abort()
        return route.fulfill(path=local, content_type=MIME[local.suffix] + "; charset=utf-8")

    context = browser.new_context(viewport={"width": width, "height": 820},
                                  offline=True, service_workers="block")
    context.route("**/*", serve)
    page = context.new_page()
    page.set_default_timeout(3200)
    page.add_init_script("""
        window.copyCalls = [];
        window.mockManual = false;
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => {
            window.copyCalls.push(text);
            if (window.mockManual) throw new DOMException('mock clipboard denied', 'NotAllowedError');
        }}});
        // Блокируем отправку и внешнюю навигацию, не мешая обработчикам страницы.
        window.addEventListener('submit', e => e.preventDefault(), true);
        window.addEventListener('click', e => {
            if (e.target.closest('a[href^="https://yandex.ru/"]')) e.preventDefault();
        });
    """)
    try:
        page.goto(HOST + path)
        page.evaluate("() => {window.testEvents=[]; window.ym=(...args)=>window.testEvents.push(args)}")
        q = page.locator
        if path == "/":
            q("#kk-type").select_option("/avtovyshki/28-metrov/")
            q("#kk-shifts").fill("3")
            q("#kk-request").evaluate("e=>e.click()")
        form = q("#orderForm")
        link = form.locator(LINK)
        text = q("#order-copy-text")
        expect(form).to_be_visible()
        expect(form.locator("[data-order-next]")).to_be_hidden()
        q("#f-phone").fill(PHONE)
        q("#f-consent").evaluate("""e => {
            e.checked=true; e.dispatchEvent(new Event('change',{bubbles:true}));
        }""")
        if path.startswith("/blog/"):
            yard = q("#f-yard-plan")
            assert q('a[href="#f-yard-plan"]').count() == 1
            for index in (1, 2, 3, 4, 5, 0):
                yard.select_option(index=index)
                assert not text.is_visible()
                page.evaluate("document.getElementById('orderForm').requestSubmit()")
                expect(text).to_be_visible()
                draft = text.input_value()
                if index:
                    assert draft.count("График для двора: " + yard.input_value()) == 1
                else:
                    assert "График для двора" not in draft
            yard.select_option(index=1)
        for manual in (False, True):
            comment = TAG + ("-ручной" if manual else "-обычный")
            q("#f-comment").fill(comment)
            page.evaluate("""flag => {
                window.mockManual=flag; window.testEvents=[]; window.copyCalls=[];
                document.getElementById('orderForm').requestSubmit();
            }""", manual)
            expect(text).to_be_visible()
            draft = text.input_value()
            assert comment in draft and PHONE in "".join(c for c in draft if c.isdigit()), draft
            assert page.evaluate("window.copyCalls") == [draft]
            if path == "/":
                assert "Автовышка 28 м" in draft and "смен: 3" in draft, draft
            if manual:
                assert text.evaluate("e => e.selectionStart===0 && e.selectionEnd===e.value.length")
            assert form.locator("[data-order-next] a[href*='yandex.ru']").count() == 1, "Нет единственной ссылки Яндекса в следующем шаге"
            expect(link).to_be_visible()
            assert link.evaluate("""a => a.target==='_blank' && a.relList.contains('noreferrer')
                && !a.search && !a.hash && !a.href.includes('?')""")
            assert link.evaluate("a=>a.href") == YANDEX
            assert link.evaluate("a=>a.getBoundingClientRect().right<=innerWidth+1 && a.scrollWidth<=a.clientWidth+1")
            if path.startswith("/blog/"):
                assert "Сравнить автовышку на 3 ч" in draft
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert not any(comment in str(event) or PHONE in str(event) for event in page.evaluate("testEvents"))
            page.evaluate("window.testEvents=[]")
            link.evaluate("a=>a.click()")
            events = page.evaluate("window.testEvents")
            assert events == [[111188532, "params", {"Аренда техники": {
                category: "Переход в форму Яндекса"
            }}]], events
            assert page.url.startswith(HOST + path) and len(context.pages) == 1
            q("#f-comment").fill(comment + "-правка")
            expect(form.locator("[data-order-next]")).to_be_hidden()
            expect(link).to_be_hidden()
            expect(text).to_be_hidden()
            assert not text.input_value()
            assert not blocked, blocked
            print(width, path, "manual" if manual else "copied", "OK")
    finally:
        context.close()


if __name__ == "__main__":
    assert (ROOT / "assets/app.js").is_file(), "Запустите из корня репозитория kran365"
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            for width in (320, 390, 1280):
                for path, category in PAGES.items():
                    try:
                        check(browser, path, category, width)
                    except Exception as error:
                        raise AssertionError(f"{width} {path}: {error}") from error
        finally:
            browser.close()
