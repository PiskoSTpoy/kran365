"""Две стоянки для одного груза в узком дворе."""

YARD = "/blog/paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora/"
COMPARE = YARD + "#dve-stoyanki"
ROUTES = {
    "blog/kak-vybrat-avtokran/index.html": (
        '<h3 id="raschet-vyleta">',
        'Если кран можно поставить у ворот или внутри двора, повторите расчёт для каждой стоянки. '
        f'<a href="{COMPARE}">Запросите две сметы на подъём одного груза</a> '
        'и сравните общую стоимость с подачей.',
    ),
    "blog/kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita/index.html": (
        '<h2 id="dvor-po-ocheredi">',
        'Если машина с грузом не проходит под аркой, '
        f'<a href="{COMPARE}">сравните подъём автокраном от ворот и работу мини-крана во дворе</a>. '
        'Для второго варианта уточните, сколько стоит переместить груз от ворот к месту захвата.',
    ),
}


def _distance(name, station, point):
    return (
        '<div class="field" style="margin-top:8px">'
        f'<label for="f-{name}">{station} — вылет при {point}, м</label>'
        f'<input class="input" id="f-{name}" name="{name}" inputmode="decimal" maxlength="20" '
        f'aria-describedby="lift-reach-help" data-lift-detail="{station} — вылет при {point} (м)"></div>'
    )


def enhance(doc, rel_path):
    if rel_path in ROUTES:
        marker, text = ROUTES[rel_path]
        if f'href="{COMPARE}"' in doc:
            return doc
        if doc.count(marker) != 1:
            raise ValueError(f"Проверьте место ссылки на две стоянки в {rel_path}")
        return doc.replace(marker, f"<p>{text}</p>{marker}", 1)

    if rel_path != YARD.strip("/") + "/index.html" or 'id="f-yard-reach"' in doc:
        return doc

    link = '<a href="/korotkobaznye-gorodskie-krany/">Короткобазные городские краны в Москве и области</a>'
    if doc.count(link) != 1 or doc.count('id="f-lift-reach"') != 1 or 'id="f-lift-pickup"' in doc:
        raise ValueError("Проверьте ссылку на городские краны и форму для узкого двора")
    doc = doc.replace(link, '<a href="/korotkobaznye-gorodskie-krany/#sravnit-16-25">'
                            'Сравнить краны 16 и 25 т для работы во дворе</a>', 1)
    start = doc.index('<div class="field" style="margin-top:8px"><label for="f-lift-reach">')
    end = doc.index('</div>', start) + len('</div>')
    fields = (
        '<p id="lift-reach-help">Для каждой стоянки измерьте по горизонтали расстояние от оси вращения '
        'крана до центра груза при захвате и при установке. Неизвестные расстояния можно пропустить.</p>'
        + _distance("lift-pickup", "У ворот", "захвате")
        + _distance("lift-reach", "У ворот", "установке")
        + _distance("yard-pickup", "Во дворе", "захвате")
        + _distance("yard-reach", "Во дворе", "установке")
    )
    return doc[:start] + fields + doc[end:]
