"""Условия перевозки балласта, выбор шасси и сравнение смет для вывески."""

BALLAST = "/krany-na-spetsshassi-all-terrain/#ballast-90"
CHASSIS = "/krany-na-spetsshassi-all-terrain/#do-45"
SIGN = "/geo/reutov/#kozyrek-21-28"

ROUTES = {
    "avtokrany/90-tonn/index.html": (
        BALLAST,
        "и стоимость доставки балласта.</p>",
        'и стоимость доставки балласта. При нагрузке 12 т на ось Liebherr LTM 1090-4.2 может везти '
        f'до 8,8 т из полного комплекта 22,5 т. <a href="{BALLAST}">Как посчитать массу противовеса '
        'для отдельной перевозки</a>.</p>',
    ),
    "avtokrany/strela-60-metrov/index.html": (
        BALLAST,
        "Уточните массу противовеса для каждого предложения и сколько стоит его перевозка.",
        'Уточните массу противовеса для каждого предложения и сколько стоит его перевозка. '
        'Если для Liebherr LTM 1090-4.2 нужен полный балласт 22,5 т, а на самом кране поедут 8,8 т, '
        f'включите в смету <a href="{BALLAST}">перевозку оставшихся 13,7 т противовеса</a> в обе стороны.',
    ),
    "avtokrany/marki/sany/index.html": (
        CHASSIS,
        'Модель SAC1000 производитель относит к <a href="/krany-na-spetsshassi-all-terrain/">кранам All Terrain</a>.',
        'Модель SAC1000 производитель относит к <a href="/krany-na-spetsshassi-all-terrain/">кранам All Terrain</a>. Если в проекте указано спецшасси, '
        f'уточните перед заказом, <a href="{CHASSIS}">чем отличаются STC и All Terrain</a>.',
    ),
    "avtokrany/40-tonn/index.html": (
        CHASSIS,
        'Для сравнения посмотрите <a href="/avtokrany/50-tonn/">автокраны 50 т</a>.',
        'Если в заявке на 40 т задан тип шасси, уточните, '
        f'<a href="{CHASSIS}">подойдёт ли автокран STC или требуется All Terrain</a>. '
        'Для сравнения посмотрите <a href="/avtokrany/50-tonn/">автокраны 50 т</a>.',
    ),
    "avtovyshki/21-metrov/index.html": (
        SIGN,
        "По одной отметке крепежа нельзя подтвердить, что MX 210 подойдёт.</p>",
        'По одной отметке крепежа нельзя подтвердить, что MX 210 подойдёт.</p>'
        '<p>Допустим, обе вышки подходят, но с перестановками для одной нужны две смены, а для другой хватит одной. '
        f'<a href="{SIGN}">Сравните полные сметы для вышек 21 и 28 м в Реутове</a> с учётом подачи.</p>',
    ),
}


def apply(path, doc):
    if path not in ROUTES:
        return doc
    href, old, new = ROUTES[path]
    if f'href="{href}"' in doc:
        return doc
    if doc.count(old) != 1:
        raise ValueError(f"Проверьте место ссылки {href} на странице {path}")
    return doc.replace(old, new, 1)
