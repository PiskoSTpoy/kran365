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


def questions(cranes, lifts):
    def rub(value):
        return f"{value:,} ₽".replace(",", " ")

    return [
        ("Как заказать автокран для демонтажа оборудования с крыши на высоте 26 м?",
         "Выберите «Спуск оборудования». Укажите высоту кровли от стоянки крана, массу блока с оснасткой, "
         "место забора и точку разгрузки. По одной высоте 26 м нельзя определить длину стрелы или стоимость. "
         "Для сметы нужны ещё вылеты в обеих точках и время готовности блока к спуску. "
         "Демонтаж и вывоз не входят в ставку автокрана."),
        ("Сколько стоит заменить чиллер на кровле за одну смену?",
         f"Если для спуска старого и подъёма нового блока согласован один автокран 50 т на одну смену, "
         f"ориентир за работу крана — от {rub(cranes[50])}. За две отдельные смены того же класса — от {rub(2*cranes[50])}. "
         "Подачу, оснастку, демонтаж и вывоз старого блока считают отдельно. Нужны масса каждого блока и время доступа к кровле."),
        ("Можно ли заказать кран на крышу и вышку для фасада на разные сроки?",
         f"Да. Например, автокран 50 т на одну смену и автовышка 28 м на две смены стоят вместе от "
         f"{rub(cranes[50]+2*lifts[28])} без подачи и доплат. Для расчёта укажите даты работы каждой машины, "
         "точку приёмки груза и место работы бригады. Подходящие модели проверим по схеме объекта."),
    ]


def budget(lifts, metal=False):
    legend = "Автовышка для монтажников" if metal else "Автовышка для бригады на фасаде"
    hint = ("Укажите нужную высоту, расстояние до места крепления, нагрузку в люльке и часы доступа."
            if metal else "Укажите высоту, отступ от фасада, нагрузку в люльке и часы доступа.")
    batch = """
    <div class="field ym-hide-content" style="margin:14px 0">
      <label for="steel-batch">Масса всей партии металлоконструкций, т</label>
      <input id="steel-batch" class="input" inputmode="decimal" autocomplete="off" maxlength="12"
             placeholder="Необязательно, например 20" aria-describedby="steel-batch-hint">
      <small id="steel-batch-hint">Для расчёта доли аренды крана на тонну. Укажите суммарную массу деталей без оснастки. Для подбора крана заполните ведомость по отдельным подъёмам.</small>
      <p data-batch-result role="status" hidden></p>
    </div>""" if metal else ""
    options = ''.join(f'<option value="{h}" data-rate="{rate or ""}">{h} м</option>'
                      for h, rate in lifts.items())
    shifts = ''.join(f'<option value="{n}">{n}</option>' for n in range(1, 11))
    return f"""
    <fieldset style="padding:0;border:0;min-width:0;margin:14px 0">
      <legend style="font-weight:700">{legend}</legend>
      <div class="price-terms__cols">
        <label class="field">Класс вышки<select id="roof-lift" class="input">
          <option value="">Не нужна</option><option value="match">Подобрать</option>{options}
        </select></label>
        <div id="roof-lift-term" hidden>
          <label class="field">Срок вышки в сменах<select id="roof-lift-shifts" class="input">
            <option value="">Уточнить</option><option value="hours">Несколько часов</option>{shifts}
          </select></label>
        </div>
      </div>
      <div id="roof-lift-site" class="ym-hide-content" hidden>
        <label class="field" style="margin-top:10px">Когда и где нужна вышка
          <input class="input" id="roof-lift-point" autocomplete="off" maxlength="180"
                 placeholder="Дата и место работы">
        </label>
        <small>{hint} Подачу каждой машины согласуем отдельно.</small>
      </div>
    </fieldset>{batch}"""


def enhance(doc, lifts):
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
    replace(anchor, '<a href="#raschet-smen-na-obekte">Посчитать смены крана и вышки</a>' + anchor + """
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
    replace('/assets/steel-list.js?v=3', '/assets/steel-list.js?v=4')
    replace('<h3>Расчёт смен по этапам</h3>', '''<h3>Расчёт смен по этапам</h3>
    <label class="field">Что нужно сделать на кровле
      <select class="input" id="roof-work"></select>
    </label>
    <p id="roof-help" role="status"></p>''')
    result = '<p role="status" data-budget-result>'
    replace(result, budget(lifts) + result)
    replace('Высота подъёма, м</label><input class="input" id="f-lift-height"',
            'Отметка кровли от стоянки, м</label><input class="input" id="f-lift-height"')
    replace('data-lift-detail="Высота подъёма (м)"', 'data-lift-detail="Отметка кровли от стоянки (м)"')
    first = '<h2 id="oborudovanie-na-krovlyu">'
    replace(first, '<h2 id="spusk-oborudovaniya-s-kryshi">Спуск оборудования с крыши и замена чиллера</h2>'
            '<p>Если старый блок можно опустить прямо на машину, в расчёте достаточно этапа «Спуск с кровли». '
            'Если машина приедет позже, укажите место временной разгрузки и запросите цену повторной погрузки. '
            'При замене сравните одну общую смену с двумя отдельными выездами.</p>'
            '<p><a href="#order" data-roof-task="Спуск оборудования">Заказать кран для спуска</a> · '
            '<a href="#order" data-roof-task="Замена оборудования">Указать условия замены чиллера</a> · '
            '<a href="#raschet-smen-na-obekte">Посчитать смены крана и вышки</a></p>' + first)
    marker = '<details class="ym-hide-content" style="margin-top:12px">\n      <summary>Доставка, доступ на кровлю и вывоз</summary>'
    replace(marker, '<fieldset id="roof-down" class="ym-hide-content" hidden style="margin:16px 0;padding:0;border:0;min-width:0">'
            '<legend>Спуск старого оборудования</legend>'
            + field("f-down-from", "Откуда забрать блок на крыше", "У венткамеры, в 6 м от края")
            + field("f-down-to", "Куда опустить блок", "На машину или на площадку у ворот")
            + field("f-down-ready", "Кто и когда подготовит блок к спуску", "Бригада заказчика, к 11 часам")
            + field("f-down-extra", "Что отдельно учесть в смете", "Например, такелаж и вывоз")
            + '<small>Демонтаж, монтаж и вывоз в ставку крана не входят. Возможность и цену дополнительных работ уточним.</small>'
            '</fieldset>' + marker)
    return doc
