"""Разметка Offer и узел организации.

Две правки, обе идемпотентные:

1. `businessFunction` у Offer. Значение по умолчанию в schema.org — Sell.
   Без явного businessFunction разметка цены формально объявляет ПРОДАЖУ
   техники за эту сумму, а не аренду. Значение выбирается по смыслу страницы,
   а не подставляется одно на всех (см. PROVIDE_SERVICE ниже).

2. Общий `@id` у организации. На странице два узла LocalBusiness: верхний
   (с @id, телефоном, адресом) и вложенный `provider` внутри Service — без @id.
   Для парсера это две РАЗНЫЕ организации: одна с реквизитами, вторая пустышка
   с тем же названием. Вложенный узел заменяется ссылкой на @id верхнего,
   и обе разметки схлопываются в одну сущность.

3. У основного узла организации единый список её внешних карточек.

Запуск:  python tools/fix_schema.py [--check]
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import htmlio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORG_ID = "https://kran365.ru/#business"
YANDEX_MAPS_URL = "https://yandex.ru/maps/org/kran365/70687106645/"
GOOGLE_MAPS_URL = "https://www.google.com/maps/place/KRAN365/data=!4m2!3m1!1s0x0:0x796b4384d598bdd1"
TWO_GIS_URL = "https://2gis.ru/moscow/firm/70000001116721863"
BUSINESS_PROFILE_URLS = (YANDEX_MAPS_URL, GOOGLE_MAPS_URL, TWO_GIS_URL)
BUSINESS_LEGAL_NAME = "Индивидуальный предприниматель Камнев Алексей Дмитриевич"
BUSINESS_TAX_ID = "500122677555"
BUSINESS_OGRNIP = "326508100525849"
OFFICE_ADDRESS = {
    "@type": "PostalAddress",
    "addressLocality": "Москва",
    "streetAddress": "проспект Андропова, 10",
    "postalCode": "115432",
    "addressCountry": "RU",
}
OFFICE_GEO = {"@type": "GeoCoordinates", "latitude": 55.694145, "longitude": 37.665695}
LEASE_OUT = "https://schema.org/LeaseOut"
PROVIDE_SERVICE = "https://schema.org/ProvideService"


def business_registration() -> dict:
    return {
        "legalName": BUSINESS_LEGAL_NAME,
        "taxID": BUSINESS_TAX_ID,
        "identifier": {"@type": "PropertyValue", "propertyID": "ОГРНИП", "value": BUSINESS_OGRNIP},
    }


def customer_contact_point(telephone: str) -> dict:
    weekdays = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    return {
        "@type": "ContactPoint",
        "telephone": telephone,
        "contactType": "customer service",
        "hoursAvailable": {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": [f"https://schema.org/{day}" for day in weekdays],
            "opens": "00:00",
            "closes": "23:59",
        },
    }

# ---------------------------------------------------------------------------
# Страницы, где заказчик покупает РЕЗУЛЬТАТ, а не машино-смену.
#
# Техника с оператором приезжает и уезжает, в распоряжение заказчика её не
# передают, а счёт выставляется за выполненную работу — это ProvideService.
# Всё остальное на сайте — аренда с экипажем (ГК РФ ст. 632): машина на смену
# поступает в распоряжение заказчика, он решает, что ею делать. Это LeaseOut.
#
# Отдельная группа — четыре страницы про подбор, поставку и монтаж крана,
# который остаётся у заказчика насовсем. Аренды там нет вообще, цены в Offer
# тоже нет (только priceCurrency + availability): предмет предложения —
# собственная услуга КРАН365 по подбору, организации поставки и шеф-монтажу.
# Поэтому ProvideService. Если владелец продаёт эти краны со своего склада как
# товар, значение нужно поменять на Sell — тогда линтер будет ругаться, но
# правдой будет Sell, а не LeaseOut.
# ---------------------------------------------------------------------------
PROVIDE_SERVICE_PAGES = {
    # услуги: демонтаж, монтаж, разгрузка, вывоз, установка, такелаж
    "uslugi",
    "uslugi/demontazh-zdaniy",
    "uslugi/montazh-angara",
    "uslugi/montazh-metallokonstrukciy",
    "uslugi/podem-na-kryshu",
    "uslugi/razgruzka-fur",
    "uslugi/takelazhnye-raboty",
    "uslugi/ustanovka-bytovki",
    "uslugi/ustanovka-septika",
    "uslugi/ustanovka-stolbov",
    "uslugi/vyvoz-grunta",
    # подбор + поставка + монтаж стационарного крана (не аренда)
    "kozlovye-krany",
    "kran-balki-konsolnye-krany",
    "mostovye-krany",
    "portalnye-krany",
}

LD_RE = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def slug(p: pathlib.Path) -> str:
    return p.parent.relative_to(ROOT).as_posix()


def business_function(page: str) -> str:
    return PROVIDE_SERVICE if page in PROVIDE_SERVICE_PAGES else LEASE_OUT


# Свойства, в которых старые шаблоны могли повторно назвать КРАН365
# узлом без @id. Явно описанная сущность, например редакция, сохраняет свой @id.
ORG_REFS = {"Service": ("provider",), "Article": ("author", "publisher")}


def patch_node(node: dict, page: str) -> bool:
    """Правит один узел JSON-LD на месте. True — если что-то изменилось."""
    changed = False
    node_type = str(node.get("@type"))
    if node_type == "LocalBusiness" and node.get("@id") == ORG_ID:
        profiles = list(BUSINESS_PROFILE_URLS)
        if node.get("sameAs") == profiles:
            return False
        node["sameAs"] = profiles
        return True

    if node_type not in ORG_REFS:
        return changed

    for prop in ORG_REFS[node_type]:
        val = node.get(prop)
        if isinstance(val, dict) and not val.get("@id") and val.get("@type") in ("LocalBusiness", "Organization"):
            node[prop] = {"@id": ORG_ID}
            changed = True

    if node_type != "Service":
        return changed

    offer = node.get("offers")
    if isinstance(offer, dict) and str(offer.get("@type")) == "Offer":
        want = business_function(page)
        if offer.get("businessFunction") != want:
            # businessFunction ставим первым ключом после @type: так его видно
            # глазами в исходнике, а не приходится искать в конце строки.
            rest = {k: v for k, v in offer.items() if k != "businessFunction"}
            node["offers"] = {"@type": rest.pop("@type"), "businessFunction": want, **rest}
            changed = True
    return changed


def merge_homepage_org(data: dict) -> bool:
    """Схлопнуть два узла организации на главной в один.

    На главной лежал @graph с двумя описаниями одной компании: Organization
    с @id …/#org (логотип, contactPoint) и LocalBusiness с @id …/#business
    (адрес, координаты, часы, приём оплаты). Разные @id — значит, для парсера
    это две разные организации, и ни у одной нет полного набора сведений.

    Остаётся LocalBusiness с @id …/#business: именно на него ссылаются
    остальные 168 страниц сайта. Свойства Organization переносятся в него,
    publisher у WebSite переводится на тот же @id. LocalBusiness — подтип
    Organization, так что ничего не теряется.
    """
    graph = data.get("@graph")
    if not isinstance(graph, list):
        return False

    org = next((n for n in graph if n.get("@id") == "https://kran365.ru/#org"), None)
    biz = next((n for n in graph if n.get("@id") == ORG_ID), None)
    if org is None or biz is None:
        return False

    for key, value in org.items():
        # Название берём короткое («КРАН365») — такое же, как на всех
        # остальных страницах; длинный вариант был описанием, а не именем.
        if key in ("@type", "@id"):
            continue
        biz.setdefault(key, value)
    biz["name"] = org.get("name", biz.get("name"))

    graph.remove(org)
    for node in graph:
        for prop in ("publisher", "author", "provider"):
            if isinstance(node.get(prop), dict) and node[prop].get("@id") == org["@id"]:
                node[prop] = {"@id": ORG_ID}
    return True


def patch_html(text: str, page: str) -> tuple[str, bool]:
    hit = False

    def repl(m: re.Match[str]) -> str:
        nonlocal hit
        open_tag, body, close_tag = m.groups()
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return m.group(0)
        nodes = data if isinstance(data, list) else [data]
        # Узлы главной лежат внутри @graph, а не отдельными скриптами.
        flat = [n for n in nodes if isinstance(n, dict)]
        for node in list(flat):
            inner = node.get("@graph")
            if isinstance(inner, list):
                flat += [x for x in inner if isinstance(x, dict)]
        # list(), а не any(): any останавливается на первом True и оставляет
        # остальные узлы страницы неисправленными.
        results = [patch_node(n, page) for n in flat]
        if isinstance(data, dict):
            results.append(merge_homepage_org(data))
        if not any(results):
            return m.group(0)
        hit = True
        return open_tag + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + close_tag

    return LD_RE.sub(repl, text), hit


def main() -> int:
    check = "--check" in sys.argv
    touched: list[str] = []
    kinds = {LEASE_OUT: 0, PROVIDE_SERVICE: 0}

    for p in sorted(ROOT.rglob("index.html")):
        page = slug(p)
        src = htmlio.read(p)
        if '"@type":"Service"' in src.replace(" ", ""):
            kinds[business_function(page)] += 1
        out, hit = patch_html(src, page)
        if hit:
            touched.append(page)
            if not check:
                htmlio.write(p, out)

    print(f"Service-страниц: {sum(kinds.values())} "
          f"(LeaseOut {kinds[LEASE_OUT]}, ProvideService {kinds[PROVIDE_SERVICE]})")
    print(("нужно поправить: " if check else "поправлено: ") + str(len(touched)))
    return 1 if (check and touched) else 0


if __name__ == "__main__":
    raise SystemExit(main())
