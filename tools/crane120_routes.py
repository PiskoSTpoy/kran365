"""Переходы к расчёту аренды 120 т из карточек марок, стрелы и смежных классов."""

URL = "/avtokrany/120-tonn/"

ROUTES = {
    "avtokrany/marki/sany/index.html": (
        "Стоимость смены STC1200T5 и подачи КРАН365 рассчитывает по запросу.",
        f'Стоимость смены <a href="{URL}#stc1200t5">SANY STC1200T5 на 120 т</a> '
        'и подачи КРАН365 рассчитывает по запросу.',
    ),
    "avtokrany/marki/liebherr/index.html": (
        'У Liebherr есть отдельная <a href="/avtokrany/200-tonn/#pasportnye-harakteristiki-modeley">200-тонная модель LTM 1200-5.1</a>.',
        'У Liebherr есть отдельная <a href="/avtokrany/200-tonn/#pasportnye-harakteristiki-modeley">200-тонная модель LTM 1200-5.1</a>. '
        f'Если нужен Liebherr на 120 т, проверьте в проекте индекс <a href="{URL}#ltm1120">LTM 1120-4.1</a>.',
    ),
    "avtokrany/strela-70-metrov/index.html": (
        "Для этого крана класса 120 т запросите две суммы",
        f'Для <a href="{URL}#stc1200t5">автокрана SANY 120 т</a> запросите две суммы',
    ),
    "avtokrany/100-tonn/index.html": (
        'можно оценить <a href="/avtokrany/150-tonn/">кран на 150 тонн</a>.',
        f'можно оценить <a href="{URL}">автокран на 120 тонн</a> или '
        '<a href="/avtokrany/150-tonn/">кран на 150 тонн</a>.',
    ),
    "avtokrany/150-tonn/index.html": (
        "Схему 7+1 и стоимость дополнительных часов согласуйте до заказа.",
        "Схему 7+1 и стоимость дополнительных часов согласуйте до заказа. "
        'Если по грузовой таблице подходит и кран 120 т, '
        f'<a href="{URL}#smeta-120">сравните для него смену 7+1 и 8 часов на объекте</a>.',
    ),
    "avtokrany/200-tonn/index.html": (
        'Если в задаче задана длина, смотрите <a href="/avtokrany/strela-70-metrov/">примеры моделей со стрелой 70 м</a>.',
        'Если в задаче задана длина, смотрите <a href="/avtokrany/strela-70-metrov/">примеры моделей со стрелой 70 м</a>. '
        'Для той же длины основной стрелы можно '
        f'<a href="{URL}#order">запросить проверку SANY STC1200T5 на 120 т</a> по массе груза и вылету.',
    ),
}


def apply(rel_path, doc):
    if rel_path not in ROUTES:
        return doc
    marker, replacement = ROUTES[rel_path]
    if replacement in doc:
        return doc
    if doc.count(marker) != 1:
        raise ValueError(f"Проверьте место ссылки на автокран 120 т в {rel_path}")
    return doc.replace(marker, replacement, 1)
