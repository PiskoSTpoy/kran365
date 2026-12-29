# -*- coding: utf-8 -*-
"""Цены и дата прайса на главной страницы берутся со страниц-источников.

index.html — статичный файл, его не генерирует build_pages.py, поэтому цены в
карточках и плитках застывали: на 13.10.2026 «Автокраны от 16 300 ₽» на главной
против «от 23 980 ₽» на странице раздела, дата «4 августа 2026» при прайсе от
12 октября. Этот шаг идёт ПОСЛЕ build_pages.py и переписывает в index.html:

  1. блок цены (<span class="cat__price">) в карточках каталога и плитках услуг
     (<a class="cat">) — по плашке героя страницы, на которую ведёт карточка:
     с единицей и пометкой об ориентире из страницы-источника;
  2. цены в мини-блоке героя (<a class="hero__price">);
  3. сменные ориентиры в калькуляторе;
  4. даты прайса на первом экране и в каталоге — по PRICE_UPDATED из build_pages.py.

Карточки со ссылкой на страницу без плашки («смотреть →») не трогаются.
Идемпотентен; код выхода 1, если не найдено ни одной карточки (разметка главной
изменилась — правило надо обновить).
"""
import io
import csv
from urllib.parse import urlsplit
import confirmed_shifts as shifts
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
BUILD = os.path.join(ROOT, "tools", "build_pages.py")

MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня",
          "июля", "августа", "сентября", "октября", "ноября", "декабря"]

# плашка героя: цена, единица, (необязательно) «≈ M ₽/час»
BADGE = re.compile(
    r'<div class="price-badge"><b>(?:от\s+)?([\d   ]+)\s*₽</b>\s*<span>([^<]*)</span>'
    r'(?:\s*<span class="price-hour">≈\s*([\d   ]+)\s*₽/час</span>)?')


def money(n, unit):
    amount = format(n, ",d").replace(",", " ")
    return "%s ₽" % amount if unit.startswith(("ориентир за смену", "за 8 часов")) else "от %s ₽" % amount


def page_badge(href):
    """(цена, единица, час|None) из плашки страницы или None."""
    p = os.path.join(ROOT, href.strip("/"), "index.html")
    if not os.path.isfile(p):
        return None
    m = BADGE.search(io.open(p, encoding="utf-8").read())
    if not m:
        return None
    price = int(re.sub(r"\D", "", m.group(1)))
    hour = int(re.sub(r"\D", "", m.group(3))) if m.group(3) else None
    return price, m.group(2).strip(), hour


def main():
    html = io.open(INDEX, encoding="utf-8").read()
    changed = []
    seen = 0

    def card(m):
        nonlocal seen
        head, href, body, tail = m.group(1), m.group(2), m.group(3), m.group(4)
        badge = page_badge(href)
        if badge is None or 'class="cat__price"' not in body:
            return m.group(0)
        price, unit, _ = badge
        seen += 1
        block = '<span class="cat__price"><b>%s</b> <span>%s</span></span>' % (money(price, unit), unit)
        new = re.sub(r'<span class="cat__price">.*?</span>(?:</span>)?(?=\s*<span class="cat__go">)', block,
                     body, count=1, flags=re.S)
        if new != body:
            changed.append((href, price))
        return head + new + tail

    html = re.sub(r'(<a class="cat reveal" href="(/[^"]+)">)(.*?)(</a>)', card, html, flags=re.S)

    def hero(m):
        nonlocal seen
        badge = page_badge(m.group(2))
        if badge is None:
            raise ValueError("Не удалось сверить цену на первом экране для " + m.group(2))
        seen += 1
        price, unit, _ = badge
        new = m.group(1) + "<b>%s</b><i>%s</i></a>" % (money(price, unit), unit)
        if new != m.group(0):
            changed.append((m.group(2), price))
        return new

    html, checked = re.subn(r'(<a class="hero__price" href="(/[^"]+)"><span>[^<]*</span>)<b>[^<]*</b><i>[^<]*</i></a>',
                            hero, html)
    if not checked or checked != html.count('class="hero__price"'):
        raise ValueError("Не все цены на первом экране удалось сверить")

    # В карточках ряда КМУ цена есть только во вступлении. Ищем именно класс стрелы.
    def shift_rate(href):
        badge = page_badge(href)
        if href in shifts.PRICES:
            if not badge or badge[0] != shifts.PRICES[href] or not badge[1].startswith("за 8 часов"):
                raise ValueError("Проверьте подтверждённую смену " + href)
            return str(shifts.PRICES[href])
        if badge and (badge[1] == "/ смена" or badge[1].startswith("ориентир за смену")):
            return str(badge[0])
        capacity = re.fullmatch(r"/manipulyatory/([0-9]+)-tonn/", href)
        if capacity:
            path = os.path.join(ROOT, href.strip("/"), "index.html")
            with io.open(path, encoding="utf-8") as source:
                lead = re.search(r'<p class="lead">(.*?)</p>', source.read(), re.S)
            rate = re.search(
                r"Ориентир за смену с оператором для стрелы %s т — ([\d\s]+)₽" % capacity[1],
                lead[1] if lead else ""
            )
            if rate:
                return re.sub(r"\D", "", rate[1])
        return ""

    # Проверяем все варианты, в том числе ставки по запросу.
    def calculator(match):
        # Текст варианта переходит в заявку, а URL определяет цену и ссылку на карточку.
        lifts = re.findall(r'<option data-order-type="Автовышка"(?: data-shift-hours="8")? value="([^"]+)" data-rate="[^"]*">([^<]*)</option>',
                           match.group(0))
        # В меню только классы из прайса. На подбор 20, 22, 25 и 30 м ведут отдельные ссылки.
        with io.open(os.path.join(ROOT, "kran365-avtovyshki.csv"), encoding="utf-8-sig") as source:
            expected = {(urlsplit(row[6]).path, row[1]) for row in list(csv.reader(source, delimiter=";"))[1:]}
        if not expected or len(lifts) != len(expected) or set(lifts) != expected:
            raise ValueError("Проверьте высоты и ссылки автовышек в калькуляторе")

        def update_rate(option):
            href = option.group(2)
            rate = shift_rate(href)
            if not rate and option.group(3):
                raise ValueError("Не удалось подтвердить прежнюю ставку за смену для " + href)
            if rate != option.group(3):
                changed.append((href, rate))
            return option.group(1) + rate + '"'

        updated, matched = re.subn(
            r'(<option\b[^>]*?\svalue="(/[^"]+/)" data-rate=")([^"]*)"',
            update_rate, match.group(0)
        )
        if not matched or matched != match.group(0).count("data-rate="):
            raise ValueError("Не все ставки калькулятора удалось сверить")
        return updated

    html, found = re.subn(r'<select id="kk-type">.*?</select>', calculator, html, count=1, flags=re.S)
    if not found:
        raise ValueError("Не найден калькулятор на главной")

    fixed = set(re.findall(r'data-shift-hours="8" value="([^"]+)"', html))
    for link in ("/avtovyshki/20-metrov/", "/avtovyshki/22-metra/", "/avtovyshki/25-metrov/", "/avtovyshki/30-metrov/"):
        if f'href="{link}"' not in html:
            raise ValueError("Пропала ссылка на подбор " + link)
    if fixed != set(shifts.PRICES):
        raise ValueError("Проверьте восьмичасовые ставки в калькуляторе")

    # дата прайса — из build_pages.py
    src = io.open(BUILD, encoding="utf-8").read()
    iso = re.search(r'^PRICE_UPDATED = "(\d{4}-\d{2}-\d{2})"', src, re.M)
    if iso:
        y, mo, d = (int(x) for x in iso.group(1).split("-"))
        human = "%d %s %d" % (d, MONTHS[mo - 1], y)
        dated, n = re.subn(r'(<time data-price-date datetime=")[\d-]+(">)[^<]+(</time>)',
                           lambda m: m[1] + iso[1] + m[2] + human + m[3], html)
        if n != 1:
            raise ValueError("Проверьте даты прайса в первом экране и каталоге")
        if dated != html:
            changed.append(("дата прайса", human))
        html, n = re.subn(r'<time data-shift-date datetime="[^"]+">[^<]+</time>',
                          f'<time data-shift-date datetime="{shifts.DATE}">{shifts.DATE_RU}</time>', dated)
        if n != 1:
            raise ValueError("Проверьте дату подтверждённых ставок")
    else:
        raise ValueError("Не найдена дата прайса")

    if not seen:
        print("sync_home_prices: карточки с ценами не найдены — разметка главной изменилась", file=sys.stderr)
        return 1
    with io.open(INDEX, "w", encoding="utf-8", newline="\n") as output:
        output.write(html)
    print("sync_home_prices: карточек с ценой %d, обновлено %d" % (seen, len(changed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
