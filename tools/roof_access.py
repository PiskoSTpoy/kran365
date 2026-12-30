"""График подачи крана, доставки и доступа на кровлю в одной заявке."""
from html import escape
from mo_locations import route_places


FILE = "uslugi/podem-na-kryshu/index.html"
EXAMPLE = (
    '<h3 id="sklad-kpp">Как заказать подъём оборудования на кровлю работающего склада</h3>'
    '<p>Запросите у склада схему въезда для автокрана и фуры. У них могут быть разные КПП. '
    'Например, у <a href="/geo/ramenskoe/#bykovo-kpp">склада в Быкове</a> грузовой въезд находится в соседнем посёлке. '
    'Отметьте на схеме место разгрузки и ворота, которые должны остаться свободными.</p>'
    '<p>В <a href="#order">заявке</a> укажите три времени — когда пропустят кран, когда подойдёт фура и когда бригада сможет принять груз на крыше. '
    'Если фура должна уйти раньше, попросите отдельно рассчитать разгрузку на площадку и повторный подъём с неё.</p>'
    '<p>Если вместе с краном приедет машина с противовесом, предусмотрите для неё отдельное время у ворот. '
    'В <a href="/avtokrany/strela-70-metrov/#sborka-krana">примере аренды крана со стрелой 70 м</a> '
    'на подъём остаётся шесть часов из десяти, пока открыт въезд.</p>'
    '<h3 id="podzemnyy-parking">Что указать, если под двором находится паркинг?</h3>'
    '<p>Попросите у управляющей компании план подземной части и сведения о допустимых нагрузках на перекрытие. '
    'Отметьте место приёмки на крыше и запасную стоянку крана за границей паркинга. '
    'Для каждой стоянки укажите вылет до груза и до точки приёмки. При смене стоянки подбор крана нужно проверить заново. '
    'Размещение техники требует согласования с ответственными за объект.</p>'
    '<p>Если для крепления воздуховода нужна ещё и автовышка, у неё может быть своя стоянка. '
    'В <a href="#raschet-smen-na-obekte">расчёте смен</a> выберите для вышки «Подобрать» и укажите расстояния '
    'до места крепления от двух возможных стоянок. Вылеты автокрана заполняйте отдельно.</p>'
    '<h3 id="grafik-zameny-na-krovle">Как согласовать замену чиллера и вывоз старого блока</h3>'
    '<p>Например, фура с новым чиллером приезжает в 8 утра. На крышу пускают с 10 до 14, '
    'а машину за старым блоком пропустят только в 16. Укажите в <a href="#order">заявке на автокран</a> '
    'все три интервала и место, где можно временно оставить оборудование. '
    'Если прямой перегруз невозможен, попросите отдельно оценить ожидание крана '
    'и повторную подачу. Стоимость вывоза старого блока уточните отдельно от аренды крана. '
    '<a href="#pauzy-krana">Посчитать возможное ожидание крана по времени доступа и вывоза</a>.</p>'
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
         f'Да. Например, одна смена <a href="/avtokrany/50-tonn/">автокрана 50 т</a> стоит от {rub(cranes[50])}. '
         f'Две смены <a href="/avtovyshki/28-metrov/">автовышки 28 м</a> по {rub(lifts[28])} обойдутся в {rub(2*lifts[28])}. '
         f'Вместе — от {rub(cranes[50]+2*lifts[28])}. Если обе машины нужны лишь на одну смену, сумма составит от '
         f'{rub(cranes[50]+lifts[28])}. Оба расчёта без подачи и доплат. Для сметы укажите даты работы каждой машины, '
         "точку приёмки груза и место работы бригады. Подходящие модели проверим по схеме объекта."),
    ]


def budget(lifts, metal=False):
    legend = "Автовышка для монтажников" if metal else "Автовышка для бригады на фасаде"
    height = "Высота узла крепления" if metal else "Высота рабочей точки на фасаде"
    batch = """
    <div class="field ym-hide-content" style="margin:14px 0">
      <label for="steel-batch">Масса всей партии металлоконструкций, т</label>
      <input id="steel-batch" class="input" inputmode="decimal" autocomplete="off" maxlength="12"
             placeholder="Необязательно, например 20" aria-describedby="steel-batch-hint">
      <small id="steel-batch-hint">Для расчёта доли аренды крана на тонну. Укажите суммарную массу деталей без оснастки. Для подбора крана заполните ведомость по отдельным подъёмам.</small>
      <p data-batch-result role="status" hidden></p>
      <label for="steel-pieces" style="display:block;margin-top:12px">Количество деталей в партии, шт.</label>
      <input id="steel-pieces" class="input ym-disable-keys" inputmode="numeric" autocomplete="off"
             maxlength="7" placeholder="Например, 4" aria-describedby="steel-pieces-hint" style="scroll-margin-top:100px">
      <small id="steel-pieces-hint">Считайте все детали, в том числе одинаковые. Повторный подъём одной детали число деталей не меняет.</small>
      <p data-pieces-result role="status" hidden></p>
      <details style="margin:14px 0">
        <summary>Выгодно ли заказать кран отдельно от монтажа?</summary>
        <p>Сопоставьте сметы на один объём работ при одинаковых условиях по НДС. Введите массу партии выше и разницу между двумя предложениями подрядчика. Используйте этот расчёт, если все остальные расходы совпадают.</p>
        <label for="steel-deduction">На сколько дешевле монтаж без крана подрядчика, ₽/т</label>
        <input id="steel-deduction" class="input ym-disable-keys" inputmode="decimal" maxlength="12" autocomplete="off" placeholder="Например, 4000">
        <p data-deduction-result role="status"></p>
        <small>Условия подрядчика и результат сравнения не попадут в заявку.</small>
      </details>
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
        <div class="price-terms__cols">
          <label class="field">{height}, м
            <input id="roof-lift-height" class="input ym-disable-keys" inputmode="decimal"
                   data-lift-spec="{height}, м" autocomplete="off" maxlength="24">
          </label>
          <label class="field">Люди, инструмент и материалы в люльке, всего кг
            <input id="roof-lift-load" class="input ym-disable-keys" inputmode="decimal"
                   data-lift-spec="Нагрузка в люльке, кг" autocomplete="off" maxlength="24">
          </label>
        </div>
        <p style="margin:10px 0 4px">Расстояние по горизонтали от стоянки вышки до одной и той же точки работы</p>
        <div class="price-terms__cols">
          <label class="field">От первой стоянки, м
            <input id="roof-lift-distance" class="input ym-disable-keys" inputmode="decimal"
                   data-lift-spec="От первой стоянки, м" autocomplete="off" maxlength="24">
          </label>
          <label class="field">От второй, если есть, м
            <input id="roof-lift-other" class="input ym-disable-keys" inputmode="decimal"
                   data-lift-spec="От второй стоянки, м" autocomplete="off" maxlength="24">
          </label>
        </div>
        <small>Заполните известные параметры. Если указаны обе стоянки, включим в заявку сравнение вариантов. Доступ люльки проверяют по рабочей диаграмме конкретной машины. Подачу считаем отдельно.</small>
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

    places = route_places()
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
            'При замене <a href="#pauzy-krana">оцените паузы в работе крана</a>, а после получения сметы '
            '<a href="#ozhidanie-ili-vyezd">сравните оплату ожидания и повторного выезда</a>.</p>'
            '<p><a href="#order" data-roof-task="Спуск оборудования">Заказать кран для спуска</a> · '
            '<a href="#order" data-roof-task="Замена оборудования">Указать условия замены чиллера</a> · '
            '<a href="#raschet-smen-na-obekte">Посчитать смены крана и вышки</a></p>' + first)
    marker = '<details class="ym-hide-content" style="margin-top:12px">\n      <summary>Доставка, доступ на кровлю и вывоз</summary>'
    replace(marker, '''<div id="rv-transferred" class="ym-hide-content" hidden style="margin:12px 0">
      <label for="f-rv-time">График замены для запроса сметы</label>
      <textarea id="f-rv-time" class="input ym-disable-keys" data-lift-detail="График замены" readonly rows="6" style="height:auto"></textarea>
      <a href="#pauzy-krana">Изменить время</a>
      <button type="button" class="btn btn--ghost" id="rv-remove-time">Убрать график</button>
    </div>'''
            '<fieldset id="roof-down" class="ym-hide-content" hidden style="margin:16px 0;padding:0;border:0;min-width:0">'
            '<legend>Спуск старого оборудования</legend>'
            + field("f-down-from", "Откуда забрать блок на крыше", "У венткамеры, в 6 м от края")
            + field("f-down-to", "Куда опустить блок", "На машину или на площадку у ворот")
            + field("f-down-ready", "Кто и когда подготовит блок к спуску", "Бригада заказчика, к 11 часам")
            + field("f-down-extra", "Что отдельно учесть в смете", "Например, такелаж и вывоз")
            + '<small>Демонтаж, монтаж и вывоз в ставку крана не входят. Возможность и цену дополнительных работ уточним.</small>'
            '</fieldset>' + marker)
    return doc


def _waiting():
    def clock(key, label):
        return (f'<label class="field" style="min-width:0">{label}'
                f'<input id="rv-{key}" type="time" class="input ym-disable-keys" '
                'autocomplete="off" style="min-width:0;max-width:100%" step="60"></label>')

    return f"""
<h3 id="pauzy-krana">Сколько автокран может ждать при замене чиллера?</h3>
<p>Допустим, кран готов к 08:00, а начать работу на крыше можно с 10:00.
В 14:00 все подъёмы закончены и старый блок готов к погрузке внизу. Машину за ним пропустят в 16:00.
Если кран остаётся на объекте и других работ нет, получится две паузы по 2 часа.</p>
<p>Укажите время одного дня по Москве. Отсчёт идёт с момента готовности крана после установки.
Возможная пауза до начала работ или перед погрузкой может входить в смену.
Какие часы оплачиваются дополнительно, уточните в смете. Для разных дат укажите график в <a href="#order">заявке</a>.</p>
<div class="price-terms ym-hide-content" id="rv-time" hidden>
<div class="price-terms__cols">{clock('ready', 'Кран готов к работе')}{clock('start', 'Можно начать работы на крыше')}</div>
<div class="price-terms__cols">{clock('finish', 'Осталось только погрузить старый блок')}{clock('truck', 'Машина готова принять блок')}</div>
<p><output id="rv-pauses" for="rv-ready rv-start rv-finish rv-truck" aria-live="polite"></output></p>
<button class="btn btn--primary" type="button" style="white-space:normal;height:auto;max-width:100%" id="rv-apply-time" disabled>Добавить график замены в заявку</button>
<p id="rv-time-status" role="status"></p>
</div>"""


def compare_visits(cranes, date):
    """Один и тот же класс для двух вариантов замены. Подача и ожидание только по смете."""
    rate = cranes[50]

    def money(value):
        return f"{value:,} ₽".replace(",", " ")

    def line(key, label):
        return (f'<label class="field">{label}<input id="rv-{key}" class="input ym-disable-keys" '
                'autocomplete="off" inputmode="decimal" maxlength="18"></label>')

    return _waiting() + f"""
<h3 id="ozhidanie-ili-vyezd">Когда при замене чиллера второй выезд крана дешевле ожидания?</h3>
<p>Если старый блок можно забрать только вечером, попросите две сметы. Сравните одну общую смену
с доплатой за ожидание и два выезда по смене на одном классе крана. Оба графика и возможность работы
согласуйте с диспетчером. Считайте только те часы, которые по вашей смете оплачиваются сверх смены.</p>
<p>По <a href="/kran365-avtokrany.csv">прайсу КРАН365 от {escape(date)} года</a> для
<a href="/avtokrany/50-tonn/">крана 50 т</a> одна смена стоит от {money(rate)}, две — от {money(2*rate)}.
При одинаковой ставке за смену повторный выезд дешевле, когда доплата за ожидание превышает
стоимость второй смены плюс разницу в подаче и других расходах. Сравнивайте одинаковый объём работ на одних условиях по НДС.</p>
<p><strong>Пример расчёта для крана 50 т.</strong> Допустим, подача с возвратом обходится в 3 000 ₽ за выезд,
а других доплат нет. При ставке {money(rate)} за смену расходы сравняются, когда ожидание обойдётся
в {money(rate + 3000)}. Если в смете за ожидание указано меньше, выгоднее один выезд. Сумма за подачу в примере условная.</p>
<div id="roof-visits" class="price-terms ym-hide-content" hidden>
<p id="rv-pick"><a href="#steel-budget" id="rv-task">Выбрать замену оборудования и класс крана</a>.
В расчёте выше укажите одну общую смену или по смене одного класса на каждый этап.</p>
<p id="rv-class"></p>
<fieldset id="rv-lines" hidden style="min-width:0;margin:0;padding:0;border:0">
<legend>Условия из вашей сметы</legend>
<p>Введите суммы в рублях. Если доплаты нет, укажите 0. Если сумма неизвестна, оставьте поле пустым.
Сравниваем только автокран, без автовышки и стоимости самого оборудования.</p>
<strong>Один выезд</strong>
<div class="price-terms__cols">{line('one','Подача и возврат, ₽')}{line('extra','Прочие доплаты без ожидания, ₽')}</div>
<div class="price-terms__cols">{line('hours','Оплачиваемое ожидание, ч')}{line('rate','Тариф ожидания, ₽/ч')}</div>
<strong>Два выезда</strong>
<div class="price-terms__cols">{line('both','Подача и возврат за оба выезда, ₽')}{line('more','Все доплаты за два выезда, ₽')}</div>
<button type="button" id="rv-clear" class="btn btn--ghost">Очистить условия выездов</button>
</fieldset>
<p role="status" id="rv-result" style="white-space:pre-line"></p>
<button type="button" class="btn btn--ghost" id="rv-save" hidden>Скачать сравнение в CSV</button>
</div>
<script defer src="/assets/roof-visits.js?v=2" data-price-date="{escape(date)}"></script>"""
