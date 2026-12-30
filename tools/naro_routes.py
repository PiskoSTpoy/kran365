"""Переходы к разгрузке, работе у фасада и графику техники в Наро-Фоминске."""

ROUTES = {
    "uslugi/razgruzka-fur/index.html": (
        "vezd-na-sklad",
        '<li>Для <a href="/geo/naro-fominsk/#kran">разгрузки фуры в Наро-Фоминске</a> '
        'укажите, к какому корпусу подъедет машина и куда нужно перенести груз.</li>',
    ),
    "avtokrany/25-tonn/index.html": (
        "tipovye-zadachi",
        '<p>Если разгрузку назначили на конкретное время, в <a href="/geo/naro-fominsk/#order">'
        'заявке на автокран в Наро-Фоминске</a> укажите отдельно время въезда крана и прибытия фуры.</p>',
    ),
    "uslugi/avtovyshka-dlya-montazha-vyvesok/index.html": (
        "neskolko-adresov-v-moskve-i-podmoskove",
        '<p>Если у магазинов разные часы открытия, уточните доступ к каждому входу. '
        '<a href="/geo/naro-fominsk/#vyshka">Пример заявки на автовышку для вывески у ТРЦ '
        'в Наро-Фоминске</a>.</p>',
    ),
    "uslugi/index.html": (
        "smeta-na-tehniku",
        '<p>Если вышка нужна только после разгрузки, '
        '<a href="/geo/naro-fominsk/#grafik">согласуйте график подачи крана и вышки '
        'на объект в Наро-Фоминске</a>.</p>',
    ),
    "geo/mozhaysk/index.html": (
        "kuda-eschyo-vyezzhaem-s-etogo-napravleniya",
        '<p>Если оборудование отправляют из Можайска, для '
        '<a href="/geo/naro-fominsk/#kran">заказа крана на разгрузку в Наро-Фоминске</a> '
        'укажите ожидаемое время прибытия и массу самого тяжёлого места.</p>',
    ),
}


def apply(path, doc):
    if path not in ROUTES:
        return doc
    section, text = ROUTES[path]
    if text in doc:
        return doc
    marker = f'id="{section}"'
    if doc.count(marker) != 1:
        raise ValueError(f"Проверьте раздел {section} в {path}")
    start = doc.index(marker)
    end = doc.index("<h2", start)
    if text.startswith("<li>"):
        pos = doc.index("</ul>", start, end)
    else:
        after = "</ul>" if section == "tipovye-zadachi" else "</p>"
        pos = doc.index(after, start, end) + len(after)
    return doc[:pos] + text + "\n" + doc[pos:]
