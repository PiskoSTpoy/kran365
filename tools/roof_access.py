"""График подачи крана, доставки и доступа на кровлю в одной заявке."""
from html import escape
from mo_locations import AREAS


FILE = "uslugi/podem-na-kryshu/index.html"
EXAMPLE = (
    '<h3 id="grafik-zameny-na-krovle">Как согласовать замену чиллера и вывоз старого блока</h3>'
    '<p>Например, фура с новым чиллером приезжает в 8 утра. На крышу пускают с 10 до 14, '
    'а машину за старым блоком пропустят только в 16. Укажите в <a href="#order">заявке на автокран</a> '
    'все три интервала и место, где можно временно оставить оборудование. '
    'Если прямой перегруз невозможен, попросите отдельно оценить ожидание крана '
    'и повторную подачу. Стоимость вывоза старого блока уточните отдельно от аренды крана.</p>'
)


def field(key, label, example, extra=""):
    return f"""
    <div class="field ym-hide-content" style="margin-top:10px">
      <label for="{key}">{label}</label>
      <input class="input" id="{key}" maxlength="140" data-lift-detail="{label}"
             placeholder="{example}" autocomplete="off"{extra}>
    </div>"""


def enhance(doc):
    if 'id="f-roof-operation"' not in doc or 'id="f-roof-access"' in doc:
        raise ValueError("Ожидается исходная форма подъёма на кровлю")

    def replace(old, new):
        nonlocal doc
        if doc.count(old) != 1:
            raise ValueError(f"Проверьте шаблон {FILE} — {old}")
        doc = doc.replace(old, new, 1)

    places = {"Москва"} | {t for rows in AREAS.values() for _, _, town, _, names in rows for t in [town, *names]}
    options = "".join(f'<option value="{escape(t)}"></option>' for t in sorted(places))
    comment = '<div class="field" style="margin-top:12px"><label for="f-comment">Что нужно и на какой объект</label>'
    replace("    " + comment, field("f-order-area", "Город или посёлок", "Например, Мытищи", ' list="roof-towns"')
            + f'\n    <datalist id="roof-towns">{options}</datalist>'
            + field("f-order-address", "Адрес и въезд на объект", "Улица, дом, номер КПП")
            + field("f-order-window", "Дата и время подачи крана", "12 мая к 7 утра")
            + '\n    <div class="field ym-hide-content" style="margin-top:12px">'
              '<label for="f-comment">Оборудование и условия работы</label>')
    replace('placeholder="Техника или задача, адрес и дата"', 'placeholder="Например, чиллер на раме"')
    anchor = '<a href="#vedomost">Указать несколько грузов в ведомости</a>\n    </div>'
    replace(anchor, anchor + """
    <details class="ym-hide-content" style="margin-top:12px">
      <summary>Доставка, доступ на кровлю и вывоз</summary>
      <small>Заполните известные интервалы. Если дни разные, укажите даты.</small>"""
            + field("f-roof-arrival", "Прибытие машины с грузом", "12 мая с 8 до 9")
            + field("f-roof-access", "Доступ на кровлю", "С 10 до 14")
            + field("f-roof-removal", "Вывоз старого оборудования", "За блоком приедут в 16, КПП № 2")
            + '\n    </details>')
    replace('for="f-lift-window">График работы', 'for="f-lift-window">Продолжительность работы крана')
    replace('data-lift-detail="График работы" placeholder="Часы на объекте, число смен"',
            'data-lift-detail="Продолжительность работы крана" placeholder="Например, две смены"')
    marker = '<h2 id="chto-vhodit-v-podyom-oborudovaniya-na-krovlyu">'
    replace(marker, EXAMPLE + marker)
    return doc
