"""Owner-confirmed eight-hour packages. Other rates remain estimates."""
CRANE = "/avtokrany/25-tonn/"
LIFT = "/avtovyshki/28-metrov/"
PRICES = {CRANE: 23880, LIFT: 21300}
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
