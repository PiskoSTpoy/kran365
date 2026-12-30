"""Переходы от длины стрелы, марки и соседних классов к подбору 80 т."""

URL = "/avtokrany/80-tonn/"
BOOM = URL + "#strela-80"
PRICE = URL + "#stoimost-arendy-za-smenu"

ROUTES = {
    "avtokrany/60-tonn/index.html": (
        '<h2 id="kogda-nuzhen-drugoy-tonnazh">Когда нужен другой тоннаж</h2>',
        '<h2 id="kogda-nuzhen-drugoy-tonnazh">Когда нужен другой тоннаж</h2>'
        '<p>В заявке «кран 60» уточните единицу измерения. Если по проекту нужна именно основная стрела '
        f'от 60 м, сравните <a href="{BOOM}">Grove GMK4080L класса 80 т</a> с другими вариантами по одной схеме. '
        'Если задана грузоподъёмность 60 т, укажите реальную массу груза и оба вылета. '
        'Ставка с этой страницы относится к классу 60 т.</p>',
    ),
    "avtokrany/strela-50-metrov/index.html": (
        "Для Grove GMK4080-3 класса 80 т стоимость рассчитываем отдельно.",
        f'Для <a href="{PRICE}">Grove GMK4080-3 и SANY STC800 класса 80 т</a> стоимость рассчитываем отдельно.',
    ),
    "avtokrany/strela-60-metrov/index.html": (
        '<span>Класс 80 т. У <a href="/avtokrany/strela-50-metrov/',
        f'<span><a href="{BOOM}">Класс 80 т</a>. У <a href="/avtokrany/strela-50-metrov/',
    ),
    "avtokrany/marki/grove/index.html": (
        '<li><a href="/avtokrany/90-tonn/#pasportnye-harakteristiki-modeley">',
        f'<li><a href="{BOOM}">Grove 80 т — сравнение GMK4080-3 и GMK4080L</a>. '
        'У первой модели основная стрела до 51 м, у второй — до 60 м.</li>'
        '<li><a href="/avtokrany/90-tonn/#pasportnye-harakteristiki-modeley">',
    ),
    "avtokrany/70-tonn/index.html": (
        '<a href="/avtokrany/60-tonn/">60 т</a>, 70 т и <a href="/avtokrany/90-tonn/">90 т</a>',
        f'<a href="/avtokrany/60-tonn/">60 т</a>, 70 т, <a href="{URL}">80 т</a> и '
        '<a href="/avtokrany/90-tonn/">90 т</a>',
    ),
    "avtokrany/90-tonn/index.html": (
        'Полный комплект нужен не для каждой задачи.</p>',
        'Полный комплект нужен не для каждой задачи. Если по той же схеме подходит '
        f'и <a href="{PRICE}">автокран 80 т</a>, сравните стоимость смены, подачи '
        'и перевозки противовеса в обе стороны для каждой машины.</p>',
    ),
}


def apply(path, doc):
    if path not in ROUTES:
        return doc
    marker, replacement = ROUTES[path]
    if replacement in doc:
        return doc
    if doc.count(marker) != 1:
        raise ValueError(f"Проверьте место ссылки на автокран 80 т в {path}")
    return doc.replace(marker, replacement, 1)
