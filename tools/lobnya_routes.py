"""Переходы к примерам подачи автокрана и автовышки в Лобне."""

ROUTES = {
    "avtokrany/index.html": (
        "gabarity-avtokrana-dlya-vezda-i-ustanovki",
        '<p>При <a href="/geo/lobnya/#gruzovoy-vezd">подаче автокрана ко складу в Лобне</a> '
        'на Батарейной уточните маршрут до ворот. В схеме склада указано ограничение по высоте на одном из подъездов.</p>',
    ),
    "uslugi/razgruzka-fur/index.html": (
        "kak-soglasovat-podachu-na-sklad",
        '<p>Для <a href="/geo/lobnya/#gruzovoy-vezd">разгрузки фуры в Лобне</a> '
        'отметьте грузовые ворота и номер ангара. Уточните, можно ли подать кран до начала окна разгрузки.</p>',
    ),
    "avtovyshki/index.html": (
        "chto-vazhno-uchest-pri-vybore",
        '<p>Если нужно обслужить <a href="/geo/lobnya/#dva-fasada">два фасада за один выезд в Лобне</a>, '
        'укажите высоту и расстояние от стоянки до стены для каждой стороны здания.</p>',
    ),
    "avtovyshki/moskovskaya-oblast/index.html": (
        "goroda",
        '<li><a href="/geo/lobnya/#dva-fasada">Лобня.</a> Для двух фасадов укажите, '
        'когда нужно освободить первую площадку и во сколько откроют въезд ко второй.</li>',
    ),
    "geo/dolgoprudny/index.html": (
        "kran",
        '<p>Если после разгрузки нужен <a href="/geo/lobnya/">автокран в Лобне</a>, '
        'для расчёта переезда укажите время выезда из Долгопрудного и часы приёмки на втором складе.</p>',
    ),
}


def enhance(doc, rel_path):
    if rel_path not in ROUTES:
        return doc
    section, text = ROUTES[rel_path]
    if text in doc:
        return doc
    marker = f'id="{section}"'
    if doc.count(marker) != 1:
        raise ValueError(f"Проверьте раздел {section} в {rel_path}")
    start = doc.index(marker)
    if text.startswith("<li>"):
        pos = doc.index("</ul>", start)
    else:
        pos = doc.index("</p>", start) + len("</p>")
    return doc[:pos] + text + "\n" + doc[pos:]
