"""Check that only owner-confirmed packages have exact offers on catalogue pages."""
import csv
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]


CONFIRMED = {"/avtokrany/25-tonn/": "23880", "/avtovyshki/28-metrov/": "21300"}


def check(url, rate, date):
    parts = urlsplit(url)
    assert parts.netloc == "kran365.ru" and parts.path.endswith("/"), url
    page = ROOT / parts.path.lstrip("/") / "index.html"
    doc = BeautifulSoup(page.read_text("utf-8"), "html.parser")
    assert doc.select_one('link[rel="canonical"]')["href"] == url, url
    nodes = [json.loads(tag.string) for tag in doc.select('script[type="application/ld+json"]')]
    services = [n for n in nodes if n.get("@type") == "Service"]
    assert len(services) == 1, url
    fixed = parts.path in CONFIRMED
    if fixed:
        assert rate == CONFIRMED[parts.path] and date == "2026-12-29", url
        offer = services[0]["offers"]
        spec = offer["priceSpecification"]
        assert offer["price"] == spec["price"] == int(rate), url
        assert offer["priceCurrency"] == spec["priceCurrency"] == "RUB", url
        assert spec["referenceQuantity"] == {"@type": "QuantitativeValue", "unitCode": "HUR", "value": 8}
        assert "8 часов" in services[0]["description"] and "Подача отдельно" in services[0]["description"], url
    else:
        assert "offers" not in services[0], url
    badge = doc.select_one(".price-badge")
    if not rate:
        assert not badge or "₽" not in badge.text, url
        return
    amount = f"{int(rate):,} ₽".replace(",", " ")
    if badge:
        assert re.sub(r"^от ", "", badge.b.get_text(strip=True)) == amount, url
        if fixed:
            assert badge.b.get_text(strip=True) == amount and "8 часов" in badge.text, url
        else:
            assert "ориентир" in badge.get_text().lower(), url
    else:
        assert any(amount in p.text and "ориентир" in p.text.lower() for p in doc.select(".prose p")), url
    assert doc.select_one(f'.prose time[datetime="{date}"]'), url


def run():
    with (ROOT / "kran365-prices.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    catalog = BeautifulSoup((ROOT / "uslugi/index.html").read_text("utf-8"), "html.parser")
    rates = catalog.select(".rate-list tr[data-shift-rate]")
    assert len(rates) == len(rows), "Fleet calculator and CSV differ in size"
    calculator = {
        "https://kran365.ru" + tr.a["href"]: (tr.a.get_text(strip=True), tr["data-shift-rate"])
        for tr in rates
    }
    seen = set()
    quoted = 0
    for row in rows:
        url = row["Карточка техники"]
        assert url not in seen, url
        seen.add(url)
        rate = row["Ставка за смену, ₽"]
        if urlsplit(url).path in CONFIRMED:
            assert row["Статус цены"] == "Ставка за 8 часов" and "Подача отдельно." in row["Условия"], url
        else:
            assert row["Статус цены"] == ("Ориентир" if rate else "По запросу"), url
        assert calculator.get(url) == (row["Техника"], rate), url
        check(url, rate, row["Дата прайса"])
        quoted += bool(rate)
    assert quoted and quoted < len(rows)
    assert set(CONFIRMED) <= {urlsplit(x).path for x in seen}
    print(f"Verified {len(CONFIRMED)} fixed rates, {quoted-len(CONFIRMED)} estimates and {len(rows) - quoted} on-request rates.")


if __name__ == "__main__":
    run()
