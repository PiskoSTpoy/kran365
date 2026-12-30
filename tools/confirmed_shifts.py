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


def task_offer(path, scope):
    """Price only the specified rental, excluding the customer's separate work."""
    package = offer(path)
    return {
        **package,
        "url": "https://kran365.ru" + path,
        "businessFunction": "https://schema.org/LeaseOut",
        "itemOffered": {
            "@type": "Service",
            "name": package["name"],
            "provider": {"@id": "https://kran365.ru/#business"},
            "areaServed": "Москва и Московская область",
            "description": scope,
        },
    }


# Ссылка без якоря оставляет кнопку чата над раскрытой специализацией.
def yandex_link(path, title):
    service_id = {CRANE: 4521, LIFT: 4522}[path]
    return (f'<a href="https://uslugi.yandex.ru/profile/AleksejKamnev-3445311?occupationId=%2Farenda'
            f'&amp;serviceId={service_id}&amp;specId=4524" target="_blank" rel="noopener">{title}</a>')


def yandex_order(doc, file):
    target = {
        "uslugi/avtovyshka-dlya-montazha-kondicionerov/index.html": (LIFT, "вышки для монтажа кондиционера"),
        "korotkobaznye-gorodskie-krany/index.html": (CRANE, "короткобазного автокрана"),
        "blog/paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora/index.html": (CRANE, "крана для узкого двора"),
        "avtokrany/index.html": (CRANE, "автокрана"),
        "blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/index.html": (CRANE, "автокрана для ФБС"),
        "blog/avtovyshka-dlya-remonta-dymohoda/index.html": (LIFT, "автовышки для доступа к дымоходу"),
        "avtovyshki/16-metrov/index.html": (LIFT, "автовышки 16 м"),
        "uslugi/razgruzka-konteynerov/index.html": (CRANE, "автокрана для контейнера"),
        "blog/vylet-avtovyshki-18-metrov-nagruzka-v-lyulke/index.html": (LIFT, "автовышки для фонарей"),
        "avtovyshki/18-metrov/index.html": (LIFT, "автовышки 18 м"),
        "uslugi/avtovyshka-dlya-zameny-svetilnikov/index.html": (LIFT, "автовышки для светильников"),
        "avtovyshki/index.html": (LIFT, "автовышки"),
        "avtovyshki/60-70-metrov/index.html": (LIFT, "автовышки 60 или 70 м"),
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

REQUEST_URL = "https://yandex.ru/business/widget/request/company/70687106645"


def rental_contacts(doc, path):
    guides = {
        'avtovyshki/na-chas/index.html': ('avtovyshka-na-dva-chasa-dlya-vyveski', 'Два часа на вывеску. Как сравнить короткий выезд со сменой'),
        'uslugi/razgruzka-fur/index.html': ('razgruzka-dvuh-fur-za-smenu-avtokrana', 'Как рассчитать время прибытия второй фуры'),
    }
    if path in guides:
        slug, label = guides[path]
        marker = '<div class="prose reveal">'
        assert marker in doc
        doc = doc.replace(marker, marker + f'<p><a href="/blog/{slug}/">{label}</a></p>', 1)
    if path in guides or path in ("geo/dolgoprudny/index.html", "geo/dolgoprudny/avtovyshki/index.html", "geo/reutov/avtokrany/index.html", "geo/egoryevsk/index.html", "avtovyshki/s-lyulkoy/index.html", "uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/index.html", "avtovyshki/24-metra/index.html", "avtokrany/80-tonn/index.html", "avtokrany/120-tonn/index.html", "avtokrany/70-tonn/index.html", "avtovyshki/40-metrov/index.html", "geo/lobnya/index.html", "geo/voskresensk/index.html", "geo/naro-fominsk/index.html", "geo/bronnitsy/index.html", "geo/taldom/index.html", "geo/podolsk/avtovyshki/index.html", "geo/podolsk/index.html", "geo/mytishchi/index.html", "uslugi/avtovyshka-dlya-montazha-kondicionerov/index.html") or path in (CRANE[1:] + 'index.html', LIFT[1:] + 'index.html') or any(
            path == f'blog/{slug}/index.html' for slug, _ in guides.values()):
        marker = '<form class="form" id="orderForm"'
        assert doc.count(marker) == 1, path
        line = (f'<p class="order-fallback"><a href="{REQUEST_URL}" '
                'target="_blank" rel="noopener noreferrer">Оставить заявку через Яндекс</a> без мессенджера. '
                'В комментарии укажите технику, адрес и дату. Если выбираете этот способ, форму ниже заполнять не нужно.</p>')
        doc = doc.replace(marker, line + chr(10) + '  ' + marker)
    return doc
