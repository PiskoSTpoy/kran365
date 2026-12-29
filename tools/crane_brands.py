"""Указатель марок в каталоге и точные индексы для запроса подбора."""
import html
import re

# В каждой карточке сначала указан индекс, затем одно различие между вариантами.
BRANDS = {
    "ivanovec": ("ивановец ivanovets ivanovec", "КС-45717К · стрелы 21 и 30,7 м"),
    "galichanin": ("галичанин galichanin", "КС-55713 · шасси 6×4 и 6×6"),
    "klincy": ("клинцы klincy klintsy", "КС-55713 · стрелы 21 и 28 м"),
    "sany": ("сани санни саны", "STC250T5 · STC300T5 · STC550T5"),
    "xcmg": ("икссмджи икссиэмджи", "Дорожные XCT и XCA100_S на спецшасси"),
    "zoomlion": ("зумлион зумлайон", "ZTC · стрела до 45 м у моделей 50 и 60 т"),
    "kato": ("като", "CR-250RV и SR-250R · сравнение габаритов и смет"),
    "grove": ("гроув грув", "GMK4100 и GMK4100L-1 · стрелы 52 и 60 м"),
    "liebherr": ("либхер либхерр либхэр", "LTM 1100 · стрелы 52, 60 и 62 м"),
    "terex": ("терекс демаг тадано", "Индексы Demag AC и Tadano"),
}


def brand_name(slug, name):
    return {"kato": "KATO", "terex": "Terex Demag"}.get(slug, name)


def model_names(slug, name, data):
    if data.get("order_models"):
        return tuple(data["order_models"])
    prefix = "" if slug in {"galichanin", "klincy"} else brand_name(slug, name) + " "
    labels = [html.unescape(re.sub("<[^>]*>", "", r[0])).strip() for r in data["lineup"]]
    return tuple(prefix + m for m in labels + list(data.get("other_models", ())))


def source_url(slug, model, data):
    # Подписи могут перечислять несколько моделей. Сопоставляем только целый индекс.
    # Для Demag метрические параметры опубликованы под новым обозначением Tadano.
    if slug == "terex":
        options = data["order_models"]
        key = options[options.index(model) + 1]
    elif slug == "kato":
        key = model if model.startswith("SR-250R PREMIUM") else model.split(",")[0].split()[0]
    else:
        key = model
    token = re.compile(r"(?<![\w.-])" + re.escape(key) + r"(?![\w.-])")
    for caption, url in data["sources"]:
        if token.search(caption):
            return url
    raise ValueError(f"Нет источника для {slug} {model}")


def catalog_class(slug, model, index, data):
    # В классы переносим только значения из карточек марок. Остальные идут по запросу.
    if slug == "terex":
        index //= 2  # В каждой паре индекс Demag и его обозначение у Tadano.
    if index < len(data["lineup"]):
        value = data["lineup"][index][1]
        return int(re.match(r"^(\d+) т\b", value)[1])
    if slug == "sany" and model == "SANY SAC600T":
        return 60
    return ""


def secondary_models(slug, name, data, models):
    """Дополняем список марки моделями, опубликованными на страницах классов."""
    prefix = brand_name(slug, name) + " "
    short = slug in {"galichanin", "klincy"}
    existing = set(model_names(slug, name, data))
    for tonnes, label, boom in models:
        label = label.replace("«Галичанин» ", "Галичанин ")
        if not label.startswith(prefix):
            continue
        model = label.removeprefix(prefix) if short else label
        if model not in existing:
            existing.add(model)
            yield model, tonnes, boom


def chassis_by_model(slug, name, data):
    # Только явно записанная колёсная формула в строке именно этой машины.
    # Не выводим привод из номера КамАЗа, названия серии или габаритов.
    result = {}
    if slug in {"ivanovec", "galichanin", "klincy", "sany"}:
        for model, row in zip(model_names(slug, name, data), data["lineup"]):
            match = re.search(r"(?:КАМАЗ-\d+|Урал-\d+|Шасси) \(?([468]×[2468])\b", row[-1], re.I)
            if match:
                result[model] = match[1]
    if slug == "galichanin":
        # Дополнительные исполнения из таблицы GALICHANIN_25T_GRAFIT на странице 25 т.
        result["КС-55713-1В-4 «Графит»"] = "6×4"
        result["КС-55713-5В-4 «Графит»"] = "6×6"
    return result


def directory(brands, data, models):
    names = {slug: name for slug, name, _ in brands}
    if names.keys() != BRANDS.keys():
        raise ValueError("Проверьте список марок в каталоге")
    parts = [
        '<h2 id="avtokrany-po-markam">Автокраны по маркам и моделям</h2>',
        '<section class="brand-index" aria-labelledby="avtokrany-po-markam">',
        '<p>Если в проекте указана модель, сверьте её полный индекс. В карточках марок есть характеристики '
        'и ссылки на заводские документы. Наличие и комплектацию проверяем по адресу и дате.</p>',
        '<div class="brand-filter" hidden><label for="brand-query">Марка, модель, грузоподъёмность или шасси</label>',
        '<div><input type="search" id="brand-query" autocomplete="off" placeholder="КС-55713 или 25 т 6×6">',
        '<button type="button">Сбросить</button></div>',
        '<small>По запросу «вездеход» показаны модели с подтверждённым приводом 6×6 или 8×8.</small>',
        '<span role="status"></span></div><div class="brand-grid">',
    ]
    for slug, (aliases, note) in BRANDS.items():
        name = brand_name(slug, names[slug])
        parts.append(f'<div class="brand-tile" data-alias="{aliases}">'
                     f'<a href="/avtokrany/marki/{slug}/"><strong>{name}</strong><span>{note}</span></a>'
                     '<details hidden><summary>Выбрать модель</summary><div>')
        chassis = chassis_by_model(slug, name, data[slug])
        choices = [(model, catalog_class(slug, model, i, data[slug]))
                   for i, model in enumerate(model_names(slug, name, data[slug]))]
        choices.extend((model, tonnes) for model, tonnes, _ in secondary_models(slug, name, data[slug], models))
        for model, tonnes in choices:
            label = name + " " + model if slug in {"galichanin", "klincy"} else model
            drive = chassis.get(model)
            attr = f' data-chassis="{drive}"' if drive else ''
            spec = (f' · {tonnes} т' if tonnes else '') + (f' · {drive}' if drive else '')
            parts.append(f'<a href="#order" data-class="{tonnes}" data-order-crane="{html.escape(label)}"'
                         f'{attr}>{html.escape(model)}{spec}</a>')
        parts.append('</div></details></div>')
    parts.append('</div><p class="brand-miss" hidden>Попробуйте часть индекса или '
                 '<a href="#order">пришлите обозначение из проекта для подбора</a>.</p></section>')
    return "".join(parts)
