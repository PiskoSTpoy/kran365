"""Сверить два CSV, прайс Markdown, указатель и каталог автовышек после сборки."""
import argparse
import csv
from pathlib import Path

from bs4 import BeautifulSoup

from build_pages import PRICE_UPDATED, SITE, VYSHKI


def read_rows(root, filename):
    with (root / filename).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src, delimiter=";"))


def check(root):
    filename = "kran365-avtovyshki.csv"
    prices = (root / "pricing.md").read_text("utf8")
    links = (root / "llms.txt").read_text("utf8")
    hub = BeautifulSoup((root / "avtovyshki/index.html").read_text("utf8"), "html.parser")
    assert hub.select_one(f'a[download][href="/{filename}"]'), filename
    assert all(f"](/{filename})" in text for text in (prices, links))
    rows = read_rows(root, filename)
    assert rows == [r for r in read_rows(root, "kran365-prices.csv") if r["Группа"] == "Автовышки"]
    by_url = {row["Карточка техники"]: row for row in rows}
    assert len(rows) == len(by_url) == len(VYSHKI)
    for height, rate in VYSHKI:
        path = f"/avtovyshki/{height}-metrov/"
        row = by_url[SITE + path]
        raw = str(rate) if rate else ""
        assert row["Техника"] == f"Автовышка {height} м", path
        assert row["Дата прайса"] == ("2026-12-29" if height == 28 else PRICE_UPDATED) and row["Ставка за смену, ₽"] == raw, path
        assert row["Статус цены"] == ("Ставка за 8 часов" if height == 28 else "Ориентир" if rate else "По запросу"), path
        assert "Оператор и топливо включены. Подача отдельно." in row["Условия"], path
        assert f"]({path})" in links and hub.select_one(f'table a[href="{path}"]'), path
        options = hub.select(f'#f-platform-class option[data-rate="{raw}"]')
        assert any(o.get_text(strip=True) == f"{height} м" for o in options), path
        lines = [s for s in prices.splitlines() if f"]({path})" in s]
        assert len(lines) == 1, path
        amounts = [f"от {rate * n:,} ₽".replace(",", " ") if rate else "По запросу" for n in (1, 2)]
        if height == 28:
            amounts = ["21 300 ₽ за 8 часов", "42 600 ₽"]
        assert [c.strip() for c in lines[0].strip("|").split("|")][1:] == amounts, path
    print(f"Проверены {len(rows)} высот, цены на одну и две смены, два CSV и ссылки каталога.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    check(cli.parse_args().root.resolve())
