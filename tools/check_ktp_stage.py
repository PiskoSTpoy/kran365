"""Проверка локальной статьи КТП. Не отправляет форму, не читает буфер, не сохраняет CSV."""
import argparse
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


URL = "https://kran365.ru/blog/montazh-ktp-kranom/"
TYPES = {".html":"text/html", ".css":"text/css", ".js":"application/javascript"}


def check(browser, root, width):
    errors = []

    def serve(route):
        url = urlsplit(route.request.url)
        if route.request.method != "GET":
            errors.append(route.request.method)
            return route.abort()
        name = url.path.lstrip("/") + ("index.html" if url.path.endswith("/") else "")
        f = (root/name).resolve()
        if (url.hostname != "kran365.ru" or root not in f.parents or
                f.suffix not in TYPES or not f.is_file()):
            return route.abort()
        route.fulfill(path=f, content_type=TYPES[f.suffix]+"; charset=utf-8")

    ctx = browser.new_context(viewport={"width":width,"height":850}, reduced_motion="reduce",
                              offline=True,service_workers="block",accept_downloads=False)
    ctx.route("**/*",serve)
    ctx.add_init_script("""const make=URL.createObjectURL.bind(URL);
        URL.createObjectURL=b=>{window.ktpCsv=b;return make(b)};
        document.addEventListener('click',e=>{
            if(e.target.matches('a[download]'))e.preventDefault();
        },true);""")
    p=ctx.new_page()
    p.on("pageerror",lambda err:errors.append(err.stack[:300]))
    p.set_default_timeout(5500)
    p.goto(URL)
    q=p.locator
    script=q('script[src*="/assets/steel-list.js"]').get_attribute("src")
    assert q("#steel-list").is_visible() and q("#steel-budget").is_visible(),(script,errors)
    rows=q("#steel-list [data-rows] fieldset")
    assert rows.count()==1
    row=rows.first
    fields=row.locator("input")
    preview=q('#orderForm textarea[aria-label="Перечень позиций для расчёта"]')
    quote=q('#orderForm textarea[aria-label="Смены по этапам для проверки"]')
    stage=q("#steel-budget [data-stage]").first
    output=q("[data-budget-result]")

    def check_result(expected=""):
        assert not errors,(script,errors)
        for raw in (output.inner_text(),quote.input_value()):
            text=" ".join(raw.split())
            if expected:
                assert expected+" ₽" in text,(expected,text)
            else:
                assert "₽" not in text,text
        assert not q('#steel-budget a[data-stage-card][href], #steel-budget a[data-stage-repeat][href], #steel-budget a[href^="/avtokrany/"]').count()
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")

    def set_value(field,value):
        field.evaluate("""e=>{for(let t=e.parentElement;t;t=t.parentElement)
            if(t.tagName==='DETAILS')t.open=true}""")
        field.fill(value)

    stage.locator("select").select_option(label="32 т")
    stage.locator("input").fill("2")
    check_result("55 740")
    labels=[s.strip() for s in row.locator("label span").all_text_contents()]
    mass=fields.nth(labels.index("Масса одного места, т"))
    gear=fields.nth(labels.index("Оснастка и её масса, т"))
    set_value(fields.first,"Тест КТП 247")
    set_value(mass,"31,5")
    set_value(gear,"0,5")
    check_result("55 740")
    assert "Тест КТП 247" in preview.input_value()
    q("#steel-list [data-save]").evaluate("b=>b.click()")
    csv=p.evaluate("window.ktpCsv.text()")
    assert all(v in csv for v in ("Масса одного места, т","Оснастка и её масса, т","Тест КТП 247","31,5","0,5"))
    set_value(gear,"0,501")
    check_result()
    assert "Позиция 1" in output.inner_text()
    set_value(gear,"0,5")
    check_result("55 740")
    q("#steel-list [data-add]").evaluate("b=>b.click()")
    assert rows.count()==2
    set_value(rows.last.locator("input").nth(1),"32,001")
    check_result()
    assert "Позиция 2" in output.inner_text()
    rows.last.locator("button").evaluate("b=>b.click()")
    check_result("55 740")
    q("#steel-list [data-undo]").evaluate("b=>b.click()")
    check_result()
    rows.last.locator("button").evaluate("b=>b.click()")
    check_result("55 740")
    q("[data-joint-shift]").check()
    check_result("27 870")
    q("[data-joint-shift]").uncheck()
    check_result("55 740")
    row.locator("button").evaluate("b=>b.click()")
    set_value(q("#f-lift-mass"),"32,001")
    check_result()
    set_value(q("#f-lift-mass"),"32")
    check_result("55 740")
    q("[data-reset-budget]").click()
    check_result()
    assert not quote.input_value() and not errors,errors
    print(width,script,"KTP prices, weight, CSV, undo, common shift, reset and no stage links OK",flush=True)
    ctx.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=Path.cwd())
    parser.add_argument("--widths",type=int,nargs="+",default=[320,1280])
    args=parser.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in args.widths:
            check(browser,args.root.resolve(),width)
        browser.close()
