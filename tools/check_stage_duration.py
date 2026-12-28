"""Offline regression, no network, no submissions, no system clipboard.
python -B tools/check_stage_duration.py --root /path/to/site
"""
import argparse
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright

HOST = "https://kran365.ru"
ROOF = "/uslugi/podem-na-kryshu/"
TYPES = {".html":"text/html", ".js":"application/javascript", ".css":"text/css"}


def run(browser, root, width):
    failures = []

    def local(route):
        url = urlsplit(route.request.url)
        path = (root / url.path.lstrip("/") / "index.html" if url.path.endswith("/")
                else root / url.path.lstrip("/")).resolve()
        if route.request.method != "GET":
            failures.append(route.request.method)
            return route.abort()
        if (url.hostname != "kran365.ru" or root not in path.parents or
                path.suffix not in TYPES or not path.is_file()):
            return route.abort()
        route.fulfill(path=path,content_type=TYPES[path.suffix]+"; charset=utf-8")

    ctx = browser.new_context(offline=True,service_workers="block",reduced_motion="reduce",
                              viewport={"width":width,"height":860})
    ctx.route("**/*",local)
    ctx.add_init_script("""Object.defineProperty(navigator,'clipboard',{
        value:{writeText:async text=>window.review=text}})""")
    p=ctx.new_page()
    p.on("pageerror",lambda err:failures.append(str(err)))
    p.set_default_timeout(6000)
    q=p.locator

    def draft():
        q("#f-phone").fill("70000000000")
        q("#f-consent").evaluate("e=>e.checked=true")
        p.evaluate("window.review=null")
        q("#orderForm").evaluate("form=>form.requestSubmit()")
        result=p.evaluate("window.review")
        assert result and result==q("#order-copy-text").input_value()
        return " ".join(line for line in result.replace(chr(160)," ").splitlines()
                        if not line.startswith(("Телефон", "Страница")))

    for slug,town,days,initial,link_text,n,total in [
        ("domodedovo","Домодедово","3","3 смены","Подъём оборудования на кровлю склада",1,"67 870"),
        ("moskva","Москва","short","Несколько часов","заявки на подъём оборудования",2,"135 740")
    ]:
        p.goto(HOST+"/geo/"+slug+"/")
        q("#local-mode").select_option("crane")
        q("#local-crane-class").select_option("60")
        q("#local-crane-shifts").select_option(days)
        link=q(f'.prose a[href^="{ROOF}"]').filter(has_text=link_text).first
        link.evaluate("a=>a.click()")
        p.wait_for_url("**"+ROOF+"**",timeout=6000)
        assert q("#f-order-area").input_value()==town,slug
        field=q("#f-lift-window")
        assert field.input_value()==initial,(slug,field.input_value())
        before=draft()
        assert initial in before and "₽" not in before,(slug,before)
        stage=q("[data-stage]").nth(1)
        stage.locator("select").select_option(label="60 т")
        stage.locator("input").fill("3" if days=="3" else "2")
        if days=="3":
            assert "203 610 ₽" in draft(),slug
            q("[data-joint-shift]").check()
        text=draft()
        assert town in text and total+" ₽" in text and "203 610 ₽" not in text,(slug,text)
        if days=="3":
            assert "Общая смена" in text,(slug,text)
        cards=q("[data-stage-card][href]")
        assert cards.count()==1,(slug,cards.count())
        params=parse_qs(urlsplit(cards.first.get_attribute("href")).fragment.split("?")[-1])
        assert params["shifts"]==[str(n)] and params["place"]==[town],params
        if initial.lower() in text.lower():
            failures.append(f"{width} {slug} stale duration: {text}")
        field.evaluate("""e=>{for(let t=e.parentElement;t;t=t.parentElement)
            if(t.tagName==='DETAILS')t.open=true}""")
        field.fill("Кран с 9 до 18")
        assert "Кран с 9 до 18" in draft(),slug
        q("[data-reset-budget]").click()
        after=draft()
        assert "Кран с 9 до 18" in after and "₽" not in after and not cards.count(),(slug,after)
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),slug
    ctx.close()
    return failures


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=Path.cwd())
    cli.add_argument("--widths",nargs="+",type=int,default=[390,1280])
    args=cli.parse_args()
    root=args.root.resolve()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        failures=[]
        for width in args.widths:
            problems=run(browser,root,width)
            print(width,"FAIL" if problems else "OK",flush=True)
            failures.extend(problems)
        browser.close()
    if failures:
        raise AssertionError("\n"+"\n".join(failures))
