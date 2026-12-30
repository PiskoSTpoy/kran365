"""Переходы от места или задачи к расчётам выезда в Бронницы и Талдом."""

ROUTES = {
    "geo/ramenskoe/index.html": (
        "podacha-tehniki-v-ramenskom",
        'Если в накладной написано «Бронницы», проверьте, указан ли посёлок станции. '
        '<a href="/geo/bronnitsy/#gorod-ili-stanciya">Как различить два адреса при заказе крана</a>.',
    ),
    "geo/dmitrov/index.html": (
        "kuda-eschyo-vyezzhaem-s-etogo-napravleniya",
        'Для работ севернее Дмитрова можно <a href="/geo/taldom/#marshrut">рассчитать выезд автовышки '
        'в Вербилки и Талдом за одну смену</a>. Учтите время на переезд и повторную установку.',
    ),
    "uslugi/montazh-metallokonstrukciy/index.html": (
        "kak-soglasovat-podachu-na-neskolko-etapov",
        'Если вышка может заехать только после выезда крана, '
        '<a href="/geo/bronnitsy/#grafik">проверьте график для площадки с одними воротами на примере Бронниц</a>.',
    ),
    "avtovyshki/moskovskaya-oblast/index.html": (
        "goroda",
        'На юго-востоке области <a href="/geo/egoryevsk/#okna">сравните графики аренды автовышки в Егорьевске</a>, если к воротам склада подъехать можно только после погрузки. '
        'Для двух объектов на севере области <a href="/geo/taldom/#marshrut">сравните одну смену '
        'автовышки с двумя выездами в Талдомском округе</a>. '
        'Если перед вышкой у фасада работает кран, <a href="/geo/bronnitsy/#grafik">посчитайте время '
        'на смену техники у ворот в Бронницах</a>.',
    ),
    "uslugi/avtovyshka-dlya-zameny-svetilnikov/index.html": (
        "kogda-nuzhny-otdelnye-vyezdy",
        'Если светильники меняют на двух объектах, например в Запрудне и Вербилках, '
        '<a href="/geo/taldom/#marshrut">проверьте, сколько времени останется на работу после переезда</a>.',
    ),
}


def apply(path, doc):
    if path not in ROUTES:
        return doc
    anchor, text = ROUTES[path]
    marker = f'id="{anchor}"'
    if doc.count(marker) != 1:
        raise ValueError(f"Проверьте раздел {anchor} в {path}")
    pos = doc.index("</h2>", doc.index(marker)) + len("</h2>")
    return doc[:pos] + "\n<p>" + text + "</p>" + doc[pos:]
