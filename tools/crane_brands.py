"""Указатель марок в каталоге и точные индексы для запроса подбора."""
import html
import re

# В каждой карточке сначала указан индекс, затем одно различие между вариантами.
BRANDS = {
    "ivanovec": ("ивановец ivanovets ivanovec", "КС-45717К · стрелы 21 и 30,7 м"),
    "galichanin": ("галичанин galichanin", "КС-55713 · шасси 6×4 и 6×6"),
    "klincy": ("клинцы klincy klintsy", "КС-55713 · стрелы 21 и 28 м"),
    "sany": ("сани санни саны", "STC250T5 · шасси 6×4 и 6×6"),
    "xcmg": ("икссмджи икссиэмджи", "Дорожные XCT и XCA100_S на спецшасси"),
    "zoomlion": ("зумлион зумлайон", "ZTC · стрела до 45 м у моделей 50 и 60 т"),
    "kato": ("като", "CR-250RV и SR-250R · ширина 2,395 и 2,62 м"),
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
        key = model.split(",")[0].split()[0]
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


def directory(brands, data, models):
    names = {slug: name for slug, name, _ in brands}
    if names.keys() != BRANDS.keys():
        raise ValueError("Проверьте список марок в каталоге")
    parts = [
        '<h2 id="avtokrany-po-markam">Автокраны по маркам и моделям</h2>',
        '<section class="brand-index" aria-labelledby="avtokrany-po-markam">',
        '<p>Если в проекте указана модель, сверьте её полный индекс. В карточках марок есть характеристики '
        'и ссылки на заводские документы. Наличие и комплектацию проверяем по адресу и дате.</p>',
        '<div class="brand-filter" hidden><label for="brand-query">Марка или индекс модели</label>',
        '<div><input type="search" id="brand-query" autocomplete="off" placeholder="КС-55713">',
        '<button type="button">Сбросить</button></div>',
        '<span role="status"></span></div><div class="brand-grid">',
    ]
    for slug, (aliases, note) in BRANDS.items():
        name = brand_name(slug, names[slug])
        parts.append(f'<div class="brand-tile" data-alias="{aliases}">'
                     f'<a href="/avtokrany/marki/{slug}/"><strong>{name}</strong><span>{note}</span></a>'
                     '<details hidden><summary>Выбрать модель</summary><div>')
        for index, model in enumerate(model_names(slug, name, data[slug])):
            label = (name + " " + model) if slug in {"galichanin", "klincy"} else model
            tonnes = catalog_class(slug, model, index, data[slug])
            parts.append(f'<a href="#order" data-class="{tonnes}" data-order-crane="{html.escape(label)}">{html.escape(model)}</a>')
        for model, tonnes, _ in secondary_models(slug, name, data[slug], models):
            label = name + " " + model if slug in {"galichanin", "klincy"} else model
            parts.append(f'<a href="#order" data-class="{tonnes}" data-order-crane="{html.escape(label)}">{html.escape(model)}</a>')
        parts.append('</div></details></div>')
    parts.append('</div><p class="brand-miss" hidden>Попробуйте часть индекса или '
                 '<a href="#order">пришлите обозначение из проекта для подбора</a>.</p></section>')
    return "".join(parts)
