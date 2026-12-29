"""Офлайн-проверка опубликованных условий аренды. --root задаёт каталог с HTML."""
import argparse
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

from build_pages import AVTOKRAN, VYSHKI


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://kran365.ru"
REQUEST = re.compile(r"по (?:заявке|запросу)|по (?:адресу|объекту)|индивидуальн", re.I)


def norm(text):
    return " ".join(text.split())


def text(node):
    return norm(node.get_text(" ", strip=True))


def amounts(value):
    return [int(n.replace(" ", "")) for n in re.findall(r"(?<!\d)(\d{1,3}(?: \d{3})+|\d+) ₽", norm(value))]


def check_meta(soup, path, seen):
    canonical = BASE + path
    assert [n.get("href") for n in soup.select('link[rel="canonical"]')] == [canonical], (path, "canonical")
    for n in soup.select('meta[property="og:url"]'):
        assert n.get("content") == canonical, (path, "og:url")
    values = {}
    for kind, selector in (("title", "head title"), ("description", 'meta[name="description"]')):
        fields = soup.select(selector)
        assert len(fields) == 1, (path, selector)
        value = text(fields[0]) if kind == "title" else norm(fields[0].get("content", ""))
        key = kind, value.casefold()
        assert value and key not in seen, (path, kind, value, seen.get(key))
        seen[key] = path
        values[kind] = value
        for tag in (f"og:{kind}", f"twitter:{kind}"):
            social = soup.select(f'meta[property="{tag}"],meta[name="{tag}"]')
            assert len(social) <= 1, (path, tag)
            if social:
                assert norm(social[0].get("content", "")) == value, (path, tag, value)
    return values


def check_faq(soup, path, schema):
    # В JSON-LD ответы могут включать HTML-ссылки. Сопоставляем текст каждой пары.
    def compact(s):
        return "".join(s.split())

    displayed = {(compact(row.summary.get_text()), compact(row.div.get_text()))
                 for row in soup.select("details") if row.summary and row.div}
    questions = schema["mainEntity"]
    assert questions, (path, "FAQPage")
    for q in questions:
        answer = BeautifulSoup(q["acceptedAnswer"]["text"], "html.parser").get_text()
        pair = compact(q["name"]), compact(answer)
        assert all(pair) and pair in displayed, (path, q["name"], answer)
    return len(questions)


def check_service(soup, path, rate):
    fields = soup.select('#orderForm #f-quote-documents[data-lift-detail]')
    assert len(fields) == 1 and fields[0]["data-lift-detail"].strip(), (path, "f-quote-documents")
    nodes = [json.loads(n.string) for n in soup.select('script[type="application/ld+json"]')]
    services = [s for s in nodes if s.get("@type") == "Service"]
    assert len(services) == 1, (path, "Service")
    service = services[0]
    assert service.get("areaServed") == "Москва и Московская область", (path, "areaServed")
    assert "availability" not in service
    if path in ("/avtokrany/25-tonn/", "/avtovyshki/28-metrov/"):
        offer = service["offers"]
        spec = offer["priceSpecification"]
        assert offer["price"] == spec["price"] == rate and "availability" not in offer
        assert offer["priceCurrency"] == spec["priceCurrency"] == "RUB"
        assert spec["referenceQuantity"]["value"] == 8 and spec["referenceQuantity"]["unitCode"] == "HUR"
        assert "Подача оплачивается отдельно" in offer["description"]
    else:
        assert "offers" not in service, (path, "offers")
    desc = norm(service["description"])
    assert "подач" in desc.lower(), (path, "подача", desc)
    badges = soup.select(".price-badge")
    assert len(badges) <= 1, (path, "price-badge")
    badge = text(badges[0]) if badges else ""
    if rate:
        assert amounts(badge) == [rate], (path, rate, badge)
        extra = {"/avtokrany/": [dict(AVTOKRAN)[n] for n in (32, 50)], "/avtovyshki/": [dict(VYSHKI)[28]]}
        assert amounts(desc) == [rate, *extra.get(path, [])], (path, rate, desc)
        if path in ("/avtokrany/", "/avtokrany/25-tonn/", "/avtovyshki/28-metrov/"):
            assert "ориентир" not in badge.lower() and "от " not in badge.lower(), (path, badge)
            assert all("8 часов" in v for v in (badge, desc)), (path, badge, desc)
            assert "топлив" in desc.lower(), (path, desc)
        else:
            assert "ориентир" in badge.lower(), (path, rate, badge)
            assert all("смен" in v.lower() for v in (badge, desc)), (path, "смена")
    else:
        assert "₽" not in badge + desc and REQUEST.search(desc), (path, "по запросу", badge, desc)
        assert REQUEST.search(badge or text(soup.main)), (path, "цена по запросу")
    faq = [s for s in nodes if s.get("@type") == "FAQPage"]
    assert len(faq) == 1, (path, "FAQPage")
    return check_faq(soup, path, faq[0])


def run(root):
    seen = {}
    cranes = dict(AVTOKRAN)
    lifts = dict(VYSHKI)
    assert len(cranes) == 12 and len(lifts) == 7
    rates = {"/avtokrany/": cranes[25], "/avtovyshki/": lifts[18]}
    rates.update({f"/avtokrany/{t}-tonn/": n for t, n in cranes.items()})
    rates.update({f"/avtovyshki/{h}-metrov/": n for h, n in lifts.items()})
    brands = {"/avtokrany/marki/grove/": 100, "/avtokrany/marki/kato/": 25}
    faq_count = 0
    for path in [*rates, *brands]:
        html = (root / path.strip("/") / "index.html").read_text("utf8")
        soup = BeautifulSoup(html, "html.parser")
        meta = check_meta(soup, path, seen)
        if path in brands:
            tonnes = brands[path]
            for source in (meta["description"], text(soup.h1.parent)):
                assert re.search(rf"(?<!\d){tonnes}\s*т\b", source, re.I), (path, tonnes, source)
                if path.endswith('/kato/'):
                    assert 'по запросу' in source and not amounts(source), (path, source)
                else:
                    assert cranes[tonnes] in amounts(source), (path, cranes[tonnes], source)
            if path.endswith('/kato/'):
                alternative = soup.find(id='orientir-za-smenu-avtokrana-25-t').find_next_sibling('p')
                assert 'дорожный автокран' in text(alternative) and '8 часов' in text(alternative)
                assert amounts(text(alternative)) == [cranes[25]]
                assert not amounts(text(soup.select_one('.model-list')))
        else:
            faq_count += check_service(soup, path, rates[path])
    print(f"OK — {len(rates)} страниц аренды, {len(brands)} марки, {faq_count} ответов FAQ")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", default=ROOT, type=Path)
    run(cli.parse_args().root.resolve())
