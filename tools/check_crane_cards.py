"""Run python tools/check_crane_cards.py to check every mobile-crane class without writing the site."""
import io
import re
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup

import build_pages as pages


ROOT = Path(__file__).resolve().parents[1]


def published_dates(path):
    # Compare the actual page content independently of the local Git checkout date.
    dates = re.findall(r'<time datetime="([0-9-]+)"', (ROOT / path).read_text("utf-8"))
    return dates[0], dates[1] if len(dates) > 1 else None


def run():
    rates = dict(pages.AVTOKRAN)
    quote_cards = {35: pages.crane_35, 80: pages.crane_80, 120: pages.crane_120, 160: pages.crane_160}
    for tn in quote_cards:
        assert rates.get(tn) is None, f"Unexpected standard rate for {tn} t"
        rates[tn] = None
    targets = {f"avtokrany/{tn}-tonn/index.html": tn for tn in rates}
    assert set(targets) == {p.relative_to(ROOT).as_posix() for p in ROOT.glob("avtokrany/*-tonn/index.html")}
    page = pages.page

    def only_cards(path, *args, **kwargs):
        if path in targets:
            return page(path, *args, **kwargs)
        return pages.SITE + "/" + path.removesuffix("index.html")

    with tempfile.TemporaryDirectory() as tmp:
        with (patch.object(pages, "ROOT", tmp), patch.object(pages, "page", only_cards),
              patch.object(pages.fix_geo2026, "_git_dates", published_dates),
              patch.object(pages.fix_sitemap_lastmod, "content_dates", lambda: {}),
              redirect_stdout(io.StringIO())):
            pages.build()
        for path, tn in targets.items():
            html = (Path(tmp) / path).read_text("utf-8")
            soup = BeautifulSoup(html, "html.parser")
            ids = [tag["id"] for tag in soup.select("[id]")]
            assert len(ids) == len(set(ids)), path
            for key in ("kk-print", "kk-shifts", "f-crane-model", "f-lift-window", "f-lift-pickup",
                        "f-lift-reach", "f-lift-barrier", "orderFallback", "plan-sync",
                        "f-order-address", "f-order-window"):
                assert key in ids, (path, key)
            assert all(a["href"][1:] in ids for a in soup.select('a[href^="#"]') if a["href"] != "#"), path
            models = {t["data-request-model"] for t in soup.select("[data-request-model]")}
            comparisons = soup.select("#f-crane-model option[data-compare]")
            assert len(comparisons) == int(tn == 32), path
            if tn == 32:
                assert models == {"Галичанин КС-55729-5В", "Клинцы КС-55729-5К-3 NEO"}, path
                assert "6×6 и 8×8" in comparisons[0]["value"] and "подачей" in comparisons[0]["value"], path
            options = {x.get("value", x.text) for x in soup.select("#f-crane-model option:not([data-compare]):not([data-catalog-only])")
                       if x.get("value", x.text)}
            expected = quote_cards[tn].MODELS if tn in quote_cards else pages.TONNAGE[tn]["models"]
            assert models == options and len(models) == len(expected), path
            if tn in quote_cards:
                assert models == {pages.tonnage_model_name(row[0]) for row in expected}, path
            if tn == 120:
                assert {"stc1200t5", "ltm1120", "smeta-120", "order"} <= set(ids), path
                assert models == {"SANY STC1200T5", "Liebherr LTM 1120-4.1"}, path
                assert soup.select_one("#orderForm select#f-120-time[data-lift-detail]"), path
            if tn == 160:
                assert any("tadano ac 5.160-1" in model.lower() for model in models), path
            classes = soup.select("#kk-type option")
            assert len(classes) == 1 and classes[0]["value"] == f"/avtokrany/{tn}-tonn/", path
            assert classes[0]["data-rate"] == str(rates[tn] or ""), path
            assert ("kk-delivery" in ids) == bool(rates[tn]), path
            if not rates[tn]:
                assert "Цена по запросу" in soup.select_one(".price-badge").text and "₽" not in soup.main.text, path
            assert "{shift_rate}" not in html, path
            if tn in (25, 60):
                length = 31 if tn == 25 else 42
                assert f"strela-{length}-m" in ids, path
                assert f"{length} м" in soup.select_one("#f-required-boom")["placeholder"], path
                assert any(("55713-1В-4" if tn == 25 else "65721") in m for m in models), path
            if tn == 70:
                assert "gabarity-70-t" in ids, path
            if tn >= 60:
                assert {"f-ballast-delivery", "f-unloading"} <= set(ids), path
            if rates[tn]:
                assert soup.select_one(f'script[src="/assets/crane-delivery.js?v={18 if tn == 25 else 16 if tn == 50 else 14}"]'), path
            assert ("kk-ballast" in ids) == (tn in (60, 90, 150, 250)), path
            if tn == 90:
                assert "gabarity-gmk4090" in ids and "18,3 т" in soup.main.text, path
            if tn == 250:
                assert "80 − 21 = 59 т" in soup.main.text and "58,5 т" not in soup.main.text, path
            if tn in (60, 90, 150, 250):
                assert "dostavka-protivovesa" in ids, path
            if tn == 150:
                assert "gabarity-ltm-1150-5-3" in ids, path
            assert html == (ROOT / path).read_text("utf-8"), f"Generated page differs from {path}"
            print(f"{tn} t OK")


if __name__ == "__main__":
    run()
