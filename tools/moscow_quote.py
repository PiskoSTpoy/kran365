"""Локальные ориентиры, условия въезда и поля заявки для /geo/moskva/."""
from html import escape
import re
import confirmed_shifts as shifts


# В листинге указана стартовая ставка конкретного класса, а не всего диапазона.
_PRICE_LINKS = (
    ("avtokrany", "25-tonn", "25 т"),
    ("avtovyshki", "18-metrov", "18 м"),
    ("manipulyatory", "3-tonn", "3 т по стреле"),
    ("ekskavatory", "mini-1-3", "мини 1,5–3 т"),
    ("samosvaly", "10-14-m3", "кузов 10–14 м³"),
)

_AREA = """<div id="order-area">
      <div class="field" style="margin-top:12px">
        <label for="f-order-area">Район или населённый пункт подачи</label>
        <input class="input" id="f-order-area" data-lift-detail="Место подачи" type="text" maxlength="100">
      </div>
    </div>
    """
_ADDRESS = """<div class="field" style="margin-top:12px">
      <label for="f-order-address">Адрес и точка въезда</label>
      <input class="input" id="f-order-address" data-lift-detail="Адрес и въезд" type="text" maxlength="200" placeholder="Улица, дом, корпус, КПП">
    </div>
    <div class="field" style="margin-top:12px">
      <label for="f-order-window">Дата и время подачи</label>
      <input class="input" id="f-order-window" data-lift-detail="Дата и время" type="text" maxlength="120" placeholder="Дата и удобное время въезда">
    </div>"""


def courtyard():
    """Сохраняем прежнюю ссылку из оглавления и внешних материалов."""
    return """<h2 id="mestnaya-osobennost">Габариты автокрана для въезда во двор в Москве</h2>
<p>У трёх автокранов в таблице одинаковая транспортная длина 12 м и ширина 2,55 м.
По высоте разница всего 36 мм. При этом у крана 32 т опорный контур меньше, чем у обеих других машин.
Поэтому для подачи во двор нужны два замера — проёма на въезде и свободной площадки для работы.</p>
<div class="ptable-wrap"><table class="ptable" style="min-width:0">
<thead><tr><th scope="col">Модель и класс</th><th scope="col">Высота в пути</th><th scope="col">Контур опор</th></tr></thead>
<tbody>
<tr><th scope="row"><a href="https://www.avtokran.ru/catalog/avtomobilnye-krany/avtokran-ivanovets-ks-45717k-1r/">Ивановец КС-45717К-1Р</a><br>25 т</th><td>3,936 м</td><td>5,43 × 6,00 м</td></tr>
<tr><th scope="row"><a href="https://www.gakz.ru/rus/catalog/32tonn/ks-55729-5b">Галичанин КС-55729-5В</a><br>32 т</th><td>3,900 м</td><td>4,75 × 5,80 м</td></tr>
<tr><th scope="row"><a href="https://www.gakz.ru/rus/catalog/50_tonn/ks-65715-2">Галичанин КС-65715-2 «ТАКСИ»</a><br>50 т</th><td>3,920 м</td><td>7,50 × 7,20 м</td></tr>
</tbody></table></div>
<p>Ссылки ведут на заводские характеристики. Размеры контура указаны для полностью выдвинутых опор.
Для 50 т приведены <a href="/avtokrany/50-tonn/#transportnye-gabarity-galichanin-50-t">габариты в минимальной транспортной комплектации</a> без гуська и противовесов.</p>
<p>Если въезд проходит под аркой, <a href="#f-crane-access">укажите в заявке размеры проёма и площадки</a>.
Приложите к сообщению фото въезда и схему поворота за аркой. До подачи нужно проверить фактические габариты машины, траекторию проезда и место под опоры с подкладками.
Одного сравнения с таблицей для подтверждения проезда и установки недостаточно.</p>"""


def enhance(doc, rate, date, rate50):
    """Дополняет HTML после формирования оглавления и разметки FAQ."""
    price = f"{rate:,}".replace(",", " ") + " ₽"
    price50 = f"{rate50:,}".replace(",", " ") + " ₽"
    date = escape(date)

    def replace_once(marker, replacement):
        nonlocal doc
        if doc.count(marker) != 1:
            raise ValueError(f"Москва: проверьте шаблон {marker[:70]}")
        doc = doc.replace(marker, replacement)

    doc = doc.replace('/assets/pages.css"', '/assets/pages.css?v=2"')
    lead = re.search(r'<p class="lead">.*?</p>', doc, re.S)
    if lead is None:
        raise ValueError("Москва: не найден вводный абзац")
    replace_once(lead[0], (
        '<p class="lead">Выберите район и даты. Закажите кран и вышку по отдельности или на разные дни. <a href="#podacha-v-centr">Подача в центр</a> · '
        '<a href="#ceny-avtovyshek">Цены на 7 высот</a>.</p>'
    ))
    marker = '<li><a href="/korotkobaznye-gorodskie-krany/">'
    replace_once(marker, '<li><a href="/avtokrany/50-tonn/#pasportnye-harakteristiki-modeley">'
                 'Автокраны 50 т для Москвы — сравнение шести моделей</a></li>' + marker)

    for area, text in (
        ("Новая Москва", "Рассчитать подачу по адресу в Новой Москве"),
        ("Зеленоград", "Рассчитать подачу автокрана в Зеленограде"),
    ):
        replace_once(f'<a href="#order">{text}</a>',
                     f'<a data-order-area="{area}" href="#order">{text}</a>')

    replace_once(
        '<p>В таблице указаны стартовые ориентиры по видам техники. '
        'Подачу и итоговую цену рассчитываем по адресу, технике и условиям работы.</p>',
        f'<p>По <a href="/pricing.md">прайсу КРАН365</a> дорожный автокран 25 т и автовышка 28 м '
        f'оплачиваются за 8 часов с оператором и топливом. Ставки подтверждены {shifts.STAMP}. '
        f'Для остальных классов указаны ориентиры от {date} года. Подача отдельно.</p>'
    )
    for group, model, label in _PRICE_LINKS:
        row_start = doc.index(f'<tr><td><a href="/{group}/"')
        row = doc[row_start:doc.index("</tr>", row_start)]
        suffix = "ориентир за смену для 25 т" if group == "avtokrany" else "/ смена"
        if suffix not in row:
            raise ValueError(f"Москва: не найдена ставка {group}")
        updated = row.replace(suffix, f'за смену, <a href="/{group}/{model}/">{label}</a>')
        if group == "avtokrany":
            updated = re.sub(r'<b>от [\d\s]+ ₽</b>', f'<b>{price}</b>', updated).replace('за смену,', 'за 8 часов, дорожный кран')
        replace_once(row, updated)

    marker = '<h2 id="mestnaya-osobennost">'
    replace_once(marker, (
        f'<p>Дорожный автокран 25 т стоит {price} за 8 часов с машинистом и топливом. '
        f'Ориентир для <a href="/avtokrany/50-tonn/#podacha-i-smeny">автокрана 50 т</a> — от {price50} за смену. Подача отдельно. Для 6×6 запросите смету. '
        '<a href="/avtokrany/#autocrane-estimate">Рассчитать несколько смен</a>.</p>' + marker))
    return add_location_fields(doc)


def add_location_fields(doc, city="", *, area=True):
    """Общие поля Москвы и области. Город можно изменить, сохранив адрес и время."""
    def replace_once(marker, replacement):
        nonlocal doc
        if doc.count(marker) != 1:
            raise ValueError(f"Поля адреса: проверьте шаблон {marker[:70]}")
        doc = doc.replace(marker, replacement)

    doc = doc.replace('<aside class="aside reveal" id="order">',
                      '<aside class="aside reveal" id="order" style="position:static">')
    marker = '<div class="field" style="margin-top:12px"><label for="f-comment">'
    fields = _AREA + _ADDRESS if area else _ADDRESS.replace(
        "Улица, дом, корпус, КПП", "Город, улица, дом, КПП")
    if city:
        fields = fields.replace('id="f-order-area"', f'id="f-order-area" value="{escape(city)}"')
    replace_once(marker + "Что нужно и на какой объект", fields + "\n    " + marker + "Техника и задача")
    replace_once('placeholder="Техника или задача, адрес и дата"', 'placeholder="Например, разгрузить фуру"')
    return doc
