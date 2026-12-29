"""Owner-confirmed eight-hour packages. Other rates remain estimates."""
CRANE = "/avtokrany/25-tonn/"
LIFT = "/avtovyshki/28-metrov/"
PRICES = {CRANE: 23880, LIFT: 21300}
SHEET = "/kran365-smena-8-chasov.pdf"
DATE = "2026-12-29"
DATE_RU = "29 декабря 2026"
CITIES = {"zhukovskiy", "pushkino", "mytishchi", "korolev"}
LOCAL = {"odincovo", "lyubercy", "ramenskoe", "reutov", "krasnogorsk"}
REGIONAL = {
    "balashiha", "chekhov", "dmitrov", "domodedovo", "elektrostal", "himki", "istra",
    "kashira", "kolomna", "kotelniki", "mozhaysk", "noginsk", "pavlovskiy-posad",
    "podolsk", "sergiev-posad", "serpuhov", "shchelkovo", "solnechnogorsk", "stupino",
    "vidnoe", "volokolamsk",
}
WITH_LOCAL = CITIES | LOCAL | REGIONAL
STAMP = f'<time datetime="{DATE}">{DATE_RU} года</time>'


def sheet_link():
    return (f'<a href="{SHEET}">Прайс на автокран 25 т и автовышку 28 м за 1, 2 и 3 смены (PDF)</a>')


def offer(path):
    return {
        "@type": "Offer",
        "name": "Дорожный автокран 25 т на 8 часов" if path == CRANE else "Автовышка 28 м на 8 часов",
        "description": "Смена 8 часов с оператором и топливом. Подача оплачивается отдельно.",
        "price": PRICES[path],
        "priceCurrency": "RUB",
        "priceSpecification": {
            "@type": "UnitPriceSpecification",
            "price": PRICES[path], "priceCurrency": "RUB",
            "referenceQuantity": {"@type": "QuantitativeValue", "value": 8, "unitCode": "HUR"},
        },
    }


# Ссылка без якоря оставляет кнопку чата над раскрытой специализацией.
def yandex_link(path, title):
    service_id = {CRANE: 4521, LIFT: 4522}[path]
    return (f'<a href="https://uslugi.yandex.ru/profile/AleksejKamnev-3445311?occupationId=%2Farenda'
            f'&amp;serviceId={service_id}&amp;specId=4524" target="_blank" rel="noopener">{title}</a>')


def yandex_order(doc, file):
    target = {
        "avtokrany/index.html": (CRANE, "автокрана"),
        "avtovyshki/index.html": (LIFT, "автовышки"),
        CRANE[1:] + "index.html": (CRANE, "автокрана 25 т"),
        LIFT[1:] + "index.html": (LIFT, "автовышки 28 м"),
    }.get(file)
    if not target:
        return doc
    marker = '<p id="orderFallback"'
    assert doc.count(marker) == 1
    end = doc.index('</p>', doc.index(marker)) + len('</p>')
    path, machine = target
    link = yandex_link(path, f"Аренда {machine} через Яндекс Исполнителей")
    return doc[:end] + f'\n  <p class="order-fallback">{link}. В профиле Алексея Камнева нажмите «Чат» и отправьте текст заявки.</p>' + doc[end:]
