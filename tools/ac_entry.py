"""Переходы от задачи на объекте к заявке на подходящую технику."""

AC = "/uslugi/avtovyshka-dlya-montazha-kondicionerov/"

# Раздел, после какого элемента добавить переход, текст.
ROUTES = {
    "blog/podem-lyudey-v-lyulke-avtokrana-fnp-461-pp-235-241/index.html": (
        "chto-vybrat-vmesto-avtokrana-s-lyulkoy-dlya-raboty-na-vysote", "p",
        '<p>Если нужно поднять только монтажников, '
        '<a href="/avtovyshki/#order">запросите автовышку с люлькой</a>. '
        'Укажите число человек и их общий вес с инструментом.</p>'
        '<p>Если в Москве нужно ещё и поднять груз, в '
        '<a href="/geo/moskva/#order">заявке на две машины</a> выберите «Автокран и автовышка». '
        'Для крана укажите массу груза с оснасткой, для вышки — высоту работы монтажников.</p>',
    ),
    "uslugi/podem-na-kryshu/index.html": (
        "kakaya-tehnika-nuzhna-dlya-podyoma-oborudovaniya-na-krovlyu", "p",
        '<p>Если после подъёма оборудования на крышу бригаде нужно закрепить трассу кондиционера '
        f'на фасаде, <a href="{AC}">запросите автовышку для монтажников</a>. '
        'Отметьте, где трасса поворачивает за угол здания.</p>',
    ),
    "geo/moskva/index.html": (
        "avtovyshka", "p",
        '<p>Если витрина магазина выходит на улицу, а наружный блок расположен во дворе, '
        f'в <a href="{AC}">заявке на вышку для монтажа кондиционера в Москве</a> '
        'отметьте на схеме нужную стену и ближайший к ней въезд.</p>',
    ),
    "avtovyshki/18-metrov/index.html": (
        "dlya-kakih-rabot-podhodit", "ul",
        '<p>Если наружный блок стоит сбоку от арки, измерьте, как далеко от него сможет встать машина. '
        f'Для <a href="{AC}">подбора автовышки к кондиционеру во дворе</a> '
        'укажите также высоту креплений от уровня стоянки.</p>',
    ),
    "avtovyshki/28-metrov/index.html": (
        "dlya-kakih-rabot-podhodit", "ul",
        f'<p>Для <a href="{AC}">монтажа кондиционера над пристройкой</a> '
        'покажите на фото сбоку край её кровли и место крепления блока. '
        'Укажите высоту пристройки и расстояние от стены до края кровли.</p>',
    ),
    "blog/razgruzka-chillera-avtokranom/index.html": (
        "kak-poluchit-sopostavimyy-raschyot-arendy", "p",
        '<p>Если на том же объекте меняют наружные блоки сплит-систем, '
        f'<a href="{AC}">запросите отдельно автовышку для замены кондиционеров на фасаде</a>. '
        'Уточните, когда монтажники смогут занять площадку после разгрузки чиллера.</p>',
    ),
}


def enhance(doc, rel_path):
    if rel_path not in ROUTES:
        return doc
    section, tag, text = ROUTES[rel_path]
    if text in doc:
        return doc
    marker = f'id="{section}"'
    if doc.count(marker) != 1:
        raise ValueError(f"Проверьте раздел {section} в {rel_path}")
    start = doc.index(marker)
    end = doc.index(f"</{tag}>", start) + len(tag) + 3
    return doc[:end] + text + doc[end:]
