"""Ссылки на расчёт подачи техники в Воскресенск и Белоозёрский."""

NEARBY = "kuda-eschyo-vyezzhaem-s-etogo-napravleniya"

ROUTES = {
    "avtokrany/25-tonn/index.html": (
        "chto-soobschit-dlya-raschyota",
        '<p>Если оборудование нужно погрузить в Воскресенске и снять с машины в Белоозёрском, '
        'укажите вылет для каждой площадки. <a href="/geo/voskresensk/#kran">Как запросить '
        'автокран на погрузку и разгрузку по двум адресам</a>.</p>',
    ),
    "avtovyshki/moskovskaya-oblast/index.html": (
        "goroda",
        '<li><a href="/geo/voskresensk/#vyshka">Воскресенск и Белоозёрский.</a> '
        'Для работ на двух фасадах укажите, сколько времени нужно бригаде по каждому адресу '
        'и когда можно подъехать ко второму зданию.</li>',
    ),
    "geo/ramenskoe/index.html": (
        NEARBY,
        '<p>Если после Раменского нужна <a href="/geo/voskresensk/">автовышка в Воскресенске</a>, '
        'укажите время окончания работ в Раменском и высоту второй точки на фасаде.</p>',
    ),
    "geo/kolomna/index.html": (
        NEARBY,
        '<p>Если груз отправляют из Коломны, в <a href="/geo/voskresensk/#order">заявке на разгрузку '
        'автокраном в Воскресенске</a> укажите время прибытия машины и приложите фото места разгрузки.</p>',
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
    end = doc.find("<h2", start)
    limit = len(doc) if end < 0 else end
    if text.startswith("<li>"):
        pos = doc.index("</ul>", start, limit)
    else:
        pos = doc.index("</p>", start, limit) + len("</p>")
    return doc[:pos] + text + "\n" + doc[pos:]
