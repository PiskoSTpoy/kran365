"""Поиск места подачи для двух услуг. Названия округов по перечню Минэкономики МО за 2026 год."""
from html import escape
import json
from pathlib import Path
from urllib.parse import quote

AREAS = json.loads(Path(__file__).with_name("mo_districts.json").read_text("utf8"))
INDEX = "/geo/moskovskaya-oblast/#okruga"
# Подбор конкретной модели, условия выезда и расчёт подачи остаются за диспетчером.


def rub(n):
    return f'{n:,} ₽'.replace(',', ' ')


def route_places(include_moscow=True):
    names = {name for rows in AREAS.values() for _, _, town, _, aliases in rows for name in (town, *aliases)}
    if include_moscow:
        import moscow_districts
        names.add('Москва')
        names.update(moscow_districts.location(name, group['district'])
                     for group in moscow_districts.DISTRICTS for _, name in group['areas'])
    return names


def route_fields(doc):
    names = route_places(include_moscow='id="mo-choice"' not in doc)
    options = ''.join(f'<option value="{escape(town)}"></option>' for town in sorted(names))
    if doc.count('id="f-order-area"') != 1:
        raise ValueError("Проверьте поле города подачи")
    doc = doc.replace('id="f-order-area"', 'id="f-order-area" list="mo-route-towns"')
    tip = ('<small>При смене карточки крана сохраняются место из списка, '
           'смены и стоянка между ними. Адрес, параметры груза и подачу укажите в выбранной карточке.</small>')
    start = doc.index('>', doc.index('id="f-order-area"')) + 1
    doc = doc[:start] + f'<datalist id="mo-route-towns">{options}</datalist>' + tip + doc[start:]
    return doc.replace('</body>', '<script src="/assets/mo-crane-route.js?v=3"></script>\n</body>')


def lift_prices(lifts):
    rows = []
    for h, rate in sorted(lifts.items()):
        price = (rub(rate) + " за 8 часов" if h == 28 else f"от {rub(rate)}") if rate else "по запросу"
        costs = ''
        for days, term in ((1, "1 смена"), (2, "2 смены")):
            total = (("" if h == 28 else "от ") + rub(rate * days)) if rate else "Уточнить"
            costs += (f'<td><a data-mo-days="{days}" data-mo-size="{h}" '
                      f'href="/avtovyshki/{h}-metrov/#order?shifts={days}" '
                      f'aria-label="Автовышка {h} м, {term}, {total}">{total}</a></td>')
        rows.append(f'<tr><th scope="row"><a href="/avtovyshki/{h}-metrov/" data-mo-height="{h}" '
                    f'data-price="{price}">{h} м</a></th>{costs}</tr>')
    return f"""
    <h3 id="ceny-vyshek-mo">Сколько стоит автовышка в Московской области</h3>
    <p>Нажмите на сумму за одну или две смены. В заявку перейдут высота вышки, срок и выбранный населённый пункт. Если срок пока неизвестен, выберите ссылку с высотой.</p>
    <div class="ptable-wrap"><table class="ptable">
    <caption>У вышки 28 м смена длится 8 часов. Оператор и топливо включены. Подача и доплаты отдельно. <a href="/pricing.md">Прайс КРАН365</a></caption>
    <thead><tr><th scope="col">Вышка</th><th scope="col">1 смена</th><th scope="col">2 смены</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table></div>"""


LOCAL_EXAMPLES = {
    "Орехово-Зуево": ("orehovo-zuevo", "Кто разгружает оборудование"),
    "Клин": ("kran-i-avtovyshka-v-klinu", "Склад и фасад"),
    "Видное": ("podacha-avtokrana-v-vidnom", "Въезд и работа у дома"),
    "Долгопрудный": ("podacha-avtokrana-v-dolgoprudnom", "Разгрузка на складе"),
}


def orehovo():
    return """
<h2 id="orehovo-zuevo">Разгрузка оборудования автокраном в Орехово-Зуеве</h2>
<p>Согласуйте со складом, кто снимет оборудование с машины и где его примут. Если склад берёт на себя всю разгрузку, повторно заказывать её не нужно.</p>
<p>Например, <a href="https://kabanovopark.ru/about/">парк «Кабаново»</a> находится в деревне Кабаново Орехово-Зуевского округа. При <a href="https://kabanovopark.ru/storages/">ответственном хранении</a> оператор указывает погрузку и разгрузку среди своих услуг. Для арендованного помещения условия могут отличаться. Проверьте по договору, примут ли ваш груз и разрешён ли въезд сторонней техники.</p>
<p>Если нужен автокран, укажите массу груза с оснасткой, вылет при заборе и установке и номер ворот. Для перемещения внутри цеха отдельно согласуйте <a href="/uslugi/takelazhnye-raboty/">такелажные работы</a>.</p>
<div id="oz-handoff" hidden>
  <label for="oz-town">Куда подать кран</label>
  <select class="input" id="oz-town" autocomplete="off">
    <option value="">Выберите место</option>
    <option>Орехово-Зуево</option>
    <option value="д. Кабаново, Орехово-Зуевский округ">Деревня Кабаново</option>
  </select>
  <fieldset>
    <legend>Кто принимает груз</legend>
    <label><input type="radio" name="oz-task" value="truck">Склад примет груз на площадке. Нужен кран для разгрузки с машины</label>
    <label><input type="radio" name="oz-task" value="next">Склад разгрузит машину. Нужен только следующий подъём</label>
    <label><input type="radio" name="oz-task" value="done">Склад выполнит всё сам</label>
    <label><input type="radio" name="oz-task" value="unknown">Ещё не договорились</label>
  </fieldset>
  <p id="oz-tip" role="status"></p>
  <button class="btn btn--primary" type="button" id="oz-add" hidden>Добавить задачу в заявку</button>
</div>"""


def klin(cranes, lifts):
    town = quote("Клин")
    return f"""
<h2 id="kran-i-avtovyshka-v-klinu">Разгрузка и монтаж у складских ворот в Клину</h2>
<p>Если нужны работы на нескольких стоянках, <a href="/geo/klin/#grafik">рассчитайте время аренды вышки в Клину</a>. Для общей заявки на две машины <a href="#klin-vorota">укажите ворота склада</a>.</p>
<p>Если оборудование привезут на склад, уточните у получателя, где его примут — на земле или у ворот дока. Например, <a href="https://klinarenda.ru/industrialnyj-park-klin-1/">парк «Клин 1» на Волоколамском шоссе, 4</a> указывает уровень пола 1,1 м. Для расчёта у конкретных ворот нужны отметка приёмки, масса груза с оснасткой и расстояния от стоянки крана до кузова и места разгрузки.</p>
<h3>Сколько стоит аренда автовышки в Клину для работ у ворот</h3>
<p>Если груз уже на месте, в смету можно включить только вышку с оператором. Для 21 м ориентир за смену от <strong>{rub(lifts[21])}</strong> без подачи и доплат. Укажите высоту крепежа от площадки машины, глубину рампы и номер ворот. Высота склада из описания здания не даёт отметку крепления на фасаде.</p>
<h3>Сколько заложить на разгрузку и работу на фасаде</h3>
<p>Допустим, разгрузка займёт одну смену, а на следующий день бригада закрепит вывеску над воротами. Для вышки укажите высоту креплений от места стоянки и насколько выступает козырёк. Приложите фото въезда со стороны дороги.</p>
<ul><li><a href="/avtokrany/25-tonn/#rent?place={town}&amp;shifts=1">Дорожный автокран 25 т на 8 часов в Клину</a> — {rub(cranes[25])}.</li>
<li><a href="/avtovyshki/21-metrov/#order?place={town}&amp;shifts=1">Автовышка 21 м на смену в Клину</a> — от {rub(lifts[21])}.</li></ul>
<p>Если оба класса подходят, работа двух машин стоит от <strong>{rub(cranes[25]+lifts[21])}</strong> с операторами и топливом. Подачу каждой машины и доплаты считают отдельно. Для монтажа до открытия склада можно <a href="/avtovyshki/#order?place={town}&amp;hours=0">сравнить короткий выезд вышки с полной сменой</a>.</p>
<h3 id="klin-vorota">Какой въезд указать для обеих машин в Клину</h3>
<p>В описаниях парков «Клин 1» и <a href="https://klinarenda.ru/industrialnyj-park-klin-2/">«Клин 2»</a> указаны секционные ворота и уравнительные платформы. Сообщите, с какой стороны кран принимает груз и у каких ворот вышке нужен доступ к фасаду. Если рампа выступает к проезду, укажите её глубину. Уточните у склада время въезда для каждой машины.</p>
<div id="klin-entry" hidden>
  <div class="klin-grid">
    <label>Объект в Клину<select id="klin-park" class="input" autocomplete="off">
      <option value="">Уточню адрес</option><option>Клин 1</option><option>Клин 2</option><option>Другой объект</option>
    </select></label>
    <label>Корпус или склад<input class="input" id="klin-building" maxlength="90" placeholder="Номер или название" autocomplete="off"></label>
    <label>Сторона подъезда<input class="input" id="klin-side" maxlength="100" placeholder="Например, со двора" autocomplete="off"></label>
    <label>КПП и ворота<input class="input" id="klin-gate" maxlength="120" placeholder="Где встречают технику" autocomplete="off"></label>
    <label>Рампа у фасада<input class="input" id="klin-ramp" maxlength="90" placeholder="Выступ в метрах или без рампы" autocomplete="off"></label>
    <label>Когда разрешён въезд<input class="input" id="klin-slot" maxlength="140" placeholder="Даты и часы для каждой машины" autocomplete="off"></label>
  </div>
  <p>Поля необязательные. Улицу и дом укажите в заявке. При смене города данные въезда удалятся.</p>
  <button type="button" class="btn btn--primary" id="klin-add">Добавить въезд к заявке на обе машины</button>
  <small>Сохраним выбранные классы и сроки. Если техника ещё не выбрана, можно запросить подбор.</small>
</div>
<p hidden><a href="#order" data-mo-plan="25,1,21,1" data-order-area="Клин">Выбрать как в примере — 25 т и 21 м по одной смене в Клину</a></p>"""


def picker(cranes, lifts, cities):
    sections = []
    ids = set()
    for region, records in AREAS.items():
        cards = []
        for code, district, town, restricted, aliases in records:
            if code in ids or not code.isdigit():
                raise ValueError(code)
            ids.add(code)
            slug = cities.get(town)
            name = escape(town)
            area = escape(district)
            extra = ('<span class="mo-town__alias">' + ' · '.join(map(escape, aliases)) + '</span>') if aliases else ''
            if restricted:
                extra += '<strong class="mo-permit">ЗАТО · заранее уточните допуск</strong>'
            info = f'<a href="/geo/{slug}/">Условия подачи</a>' if slug else ''
            if not info and town in LOCAL_EXAMPLES:
                anchor, label = LOCAL_EXAMPLES[town]
                info = f'<a href="#{anchor}">{label}</a>'
            cards.append(f'<li id="mo-{code}" data-mo-item data-town="{name}" data-district="{area}">'
                         f'<a class="mo-town" href="#mo-choice" data-mo-pick>{name}</a>'
                         f'<span class="mo-district">{area}</span>{extra}{info}</li>')
        sections.append(f'<details class="mo-group"><summary>{region} ({len(cards)})</summary>'
                        f'<ul class="mo-towns">{"".join(cards)}</ul></details>')
    if len(ids) != 56:
        raise ValueError("Проверьте перечень округов")
    anchors = ''.join(f'<span id="mo-{tonnes}t"></span>' for tonnes in cranes)
    anchors += ''.join(f'<span id="mo-{height}m"></span>' for height in lifts)
    return f"""
{anchors}<h2 id="okruga">Аренда автокрана и автовышки по округам Подмосковья</h2>
<p>Чтобы поднять груз, укажите массу и вылет автокрана. Для работы с фасадом нужны высота точки, расстояние от места стоянки и вес людей с инструментом в люльке. Сумму за подачу каждой машины уточняем по адресу въезда.</p>
<div class="mo-picker" data-mo-picker>
  <div class="mo-search" hidden>
    <label for="mo-query">Город, посёлок или округ</label>
    <div class="mo-row"><input type="search" id="mo-query" class="input" placeholder="Например, Истра или Ленинский" maxlength="80" autocomplete="off">
    <button type="button" id="mo-reset">Сбросить</button></div>
    <small role="status" id="mo-status">Выберите место подачи из 56 округов или введите часть названия.</small>
  </div>
  <div class="mo-list">{''.join(sections)}</div>
  <div id="mo-choice" tabindex="-1">
    <strong id="mo-selected">Расчёт смены в Московской области</strong>
    <p id="mo-instructions">Для точной сметы укажите населённый пункт, улицу и рабочий въезд. Для закрытой территории уточните порядок допуска машины и экипажа.</p>
    <div class="mo-actions">
      <a href="#raschet-za-mkad" id="mo-crane"><b>Автокран</b><span id="mo-class">25 т, дорожный — {rub(cranes[25])} за 8 часов</span><span>Рассчитать с подачей ↓</span></a>
      <a href="/avtovyshki/" id="mo-lift"><b>Автовышка</b><span id="mo-height">Пример для 18 м — от {rub(lifts[18])} за смену без подачи и доплат</span><span id="mo-lift-action">Выбрать высоту →</span></a>
    </div>
    <p id="mo-ruza-row" hidden><a id="mo-ruza" href="/geo/ruza/">Расчёт вышки для Рузского округа</a></p>
    <p id="mo-egoryevsk-row" hidden><a id="mo-egoryevsk" href="/geo/egoryevsk/">Заказать автовышку в Егорьевске с учётом времени въезда на склад</a></p>
    <p id="mo-taldom-row" hidden><a id="mo-taldom" href="/geo/taldom/">Рассчитать выезд автовышки по двум адресам в Талдомском округе</a></p>
    <a id="mo-both" href="#order" hidden>Рассчитать кран и вышку на один объект ↓</a>
{lift_prices(lifts)}
    <p id="vyezd-22"><strong>Сколько стоит автовышка 22 м с подачей за МКАД?</strong> Ставку и выезд рассчитываем по запросу. Если водосток находится на высоте 22 м, укажите отступ от фасада до стоянки. Для двора с аркой измерьте высоту и ширину проезда. <a id="mo-gate" href="/avtovyshki/22-metra/#proezd-22">Проверить въезд автовышки 22 м</a>.</p>
    <small>Цены за работу без выезда и возврата. Наличие и ставку согласуем на дату заказа. Если вашего посёлка нет в списке, укажите его в заявке.</small>
  </div>
</div>
"""


def pair_form(doc, lifts):
    options = ''.join(f'<option value="{h}" data-rate="{rate or ""}">{h} м</option>'
                      for h, rate in sorted(lifts.items()))
    group = f"""
    <div id="oz-attached" class="ym-hide-content" hidden>
      <strong id="oz-summary"></strong>
      <input id="oz-operation" type="hidden" data-lift-detail="Задача автокрана">
      <div class="field">
        <label for="oz-point">Где передают груз</label>
        <input class="input" id="oz-point" maxlength="150" autocomplete="off" placeholder="Например, площадка у ворот № 4">
      </div>
      <a href="#orehovo-zuevo">Изменить задачу</a>
      <button type="button" id="oz-clear">Убрать задачу</button>
    </div>
    <div class="mo-pair" hidden>
      <label class="mo-check"><input id="mo-pair-on" type="checkbox">Нужны и автокран, и автовышка</label>
      <input type="hidden" id="mo-mode" value="both">
      <fieldset id="mo-pair-fields" hidden disabled>
        <legend>Две машины на один адрес</legend>
        <div class="mo-line">
          <div class="field"><label for="mo-tonnes">Автокран</label><select class="input" id="mo-tonnes"></select></div>
          <div class="field"><label for="mo-days">Смен крана</label><input class="input" id="mo-days" type="number" min="1" max="60" step="1" required value="1"></div>
        </div>
        <div class="mo-line">
          <div class="field"><label for="mo-metres">Автовышка</label><select id="mo-metres" class="input"><option value="">Подобрать</option>{options}</select></div>
          <div class="field" id="mo-full"><label for="mo-period">Смен вышки</label><input id="mo-period" class="input" type="number" min="1" max="9999" step="1" required value="1"></div>
          <div class="field" id="mo-short" hidden><label for="mo-hours">Часов</label><select id="mo-hours" class="input">
            <option value="0">Уточню</option>{''.join(f'<option>{n}</option>' for n in range(1,8))}</select></div>
        </div>
        <label class="mo-check"><input type="checkbox" id="mo-hourly">Вышка на несколько часов</label>
        <div class="field"><label for="mo-when">Когда нужна вышка</label>
          <input id="mo-when" class="input" maxlength="100" placeholder="Вт, с 9 утра"></div>
        <div class="field"><label for="mo-access">Высота, вылет и нагрузка в люльке</label>
          <input id="mo-access" class="input" maxlength="200" placeholder="18 м, отступ 5 м, 180 кг"></div>
        <output id="mo-sum" aria-live="polite"></output>
        <small>В <a href="#raschet-za-mkad">калькуляторе подачи</a> и его печатной смете учитывается только кран. Стоимость выезда вышки уточним отдельно.</small>
      </fieldset>
      <input id="mo-pair-text" type="hidden" data-lift-detail="Обе машины">
    </div>"""
    marker = '<div class="field"><label for="f-phone">'
    if doc.count(marker) != 1:
        raise ValueError('Не найдено место для расчёта двух машин')
    return (doc.replace(marker, group + marker)
            .replace('data-lift-detail="Расчёт подачи для проверки"', 'data-lift-detail="Расчёт подачи для проверки (автокран)"')
            .replace('>Подача по вашим данным<', '>Подача автокрана по вашим данным<')
            .replace('>Техника и число смен<', '>Автокран и число смен<')
            .replace('>Дата и время подачи<', '>Дата и время подачи крана<')
            .replace('>Параметры подъёма, если известны<', '>Параметры подъёма краном, если известны<'))


def projects(cranes, lifts):
    return f"""
<h2 id="smena-na-obekte">Сколько стоят смены крана и вышки на одном объекте</h2>
<p>Сравнить варианты можно до согласования маршрута. В примерах ниже указана только работа техники по <a href="/pricing.md">прайсу КРАН365</a>. Примеры показывают бюджет, класс машины уточняем по параметрам объекта.</p>
<h3>Истра и Дмитров. Монтаж на частном участке</h3>
<p>Для участка за Икшей <a href="/geo/dmitrov/#polnyy-privod">укажите требования к шасси крана и автовышки в Дмитровском округе</a>.</p>
<p>Если водосток находится за пристройкой, посмотрите <a href="/geo/istra/#vodostok-22">пример заявки на вышку в Истре</a>. Для склада в Дедовске можно <a href="/geo/istra/#strela-31-dedovsk">сравнить краны 25 и 32 т</a>.</p>
<p>Для разгрузки плит у ворот укажите массу самой тяжёлой плиты, расстояние от стоянки до места укладки и ширину поворота в посёлок. Если после монтажа требуется закрепить водосток с автовышки, сообщите высоту карниза и расстояние от забора до дома.</p>
<p>Одна смена <a href="/avtokrany/25-tonn/">автокрана 25 т</a> и одна смена <a href="/avtovyshki/18-metrov/">вышки 18 м</a> обойдутся от {rub(cranes[25]+lifts[18])} до подачи. Если доступ к фасаду откроют позже, для второй машины можно указать отдельный день.</p>
<p hidden><a href="#order" data-mo-plan="25,1,18,1">Выбрать кран 25 т и вышку 18 м на одну смену</a></p>
<h3>Сергиев Посад и Ногинск. Монтаж оборудования</h3>
<p>Для объекта в Пересвете <a href="/geo/sergiev-posad/#sekcii">сравните установку секций с машин и повторный подъём</a>.
В Богородском округе <a href="/geo/noginsk/#okna-dokov">рассчитайте смены у двух складских доков</a>.</p>
<p>Если кран разгружает модуль котельной, а монтажникам нужен доступ к креплениям с фасада, пришлите чертёж модуля с массой и отметками установки. Для вышки отдельно укажите, насколько выступает навес над дверью.</p>
<p>При двух сменах <a href="/avtokrany/50-tonn/">крана 50 т</a> и одной смене <a href="/avtovyshki/28-metrov/">вышки 28 м</a> работа стоит от {rub(cranes[50]*2+lifts[28])}. Если между сменами кран уезжает, запросите расчёт двух выездов.</p>
<p hidden><a href="#order" data-mo-plan="50,2,28,1">Выбрать две смены крана 50 т и одну смену вышки 28 м</a></p>
<h3>Видное и Котельники. Вывески и фасады</h3>
<p>Для обслуживания нескольких зданий <a href="/geo/kotelniki/#grafik-vyshek">запросите вышку в Котельниках по графику</a>. Для разгрузки посмотрите <a href="/geo/kotelniki/#dva-krana">расчёт на два адреса</a>.</p>
<p>Для нескольких вывесок на одном здании отметьте позиции машины со стороны каждого входа. Сравните длительность доступа к фасадам. Одна смена <a href="/avtovyshki/32-metrov/">автовышки 32 м</a> стоит от {rub(lifts[32])}, две в разные дни — от {rub(lifts[32]*2)}. Подачу согласуйте по числу выездов. Если подъём груза краном не нужен, закажите только вышку.</p>
"""


# Задачи приведены как примеры условий заявки, без утверждений о выполненных работах.
LOCAL = {
    "moskva": (32, "Доступ к фасаду в Москве",
        "Если над входом есть козырёк, укажите, на сколько метров он выступает. Приложите схему двора с аркой и отметьте, с какой стороны можно подъехать к фасаду. Для работы с улицы сообщите, в какое время доступна площадка."),
    "balashiha": (28, "Автовышка в Балашихе для вывески",
        "Для замены вывески в Железнодорожном укажите адрес торговой точки и сторону здания. У въезда с парковки и со двора может различаться расстояние до вывески. Приложите фото со стороны предполагаемой стоянки."),
    "domodedovo": (21, "Освещение склада в Домодедово",
        "Для обслуживания светильников над воротами склада укажите номера секций, высоту и глубину навеса. Сообщите, когда у рампы нет фур и можно ли попасть к следующей секции без повторного проезда через КПП."),
    "korolev": (28, "Автовышка для ремонта фасада в Королёве",
        "Для ремонта шва между панелями в Юбилейном укажите верхнюю и нижнюю отметки работ. Уточните, есть ли между стоянкой и стеной пристройка. Если нужно переехать к другому подъезду, отметьте оба места на схеме."),
    "mytishchi": (32, "Работы над входной группой в Мытищах",
        "Для установки наружного освещения на Новомытищинском проспекте укажите расстояние от края парковки до стены. Отдельно отметьте ширину входного навеса и места для перестановки вышки вдоль фасада."),
    "podolsk": (28, "Аренда автовышки в Подольске для работы над воротами",
        "Для обслуживания ворот на складе в Климовске приложите план рамп и график отгрузок. Если первую рампу освободят утром, а вторую вечером, заранее уточните оплату ожидания или двух отдельных выездов."),
    "pushkino": (21, "Аренда автовышки в Пушкино для работ на кровле",
        "Для осмотра карниза в Мамонтовке укажите высоту кромки крыши и отступ дома от ограды. Если техника может встать только со стороны улицы, пришлите схему с положением забора, ворот и ближнего угла дома."),
    "shchelkovo": (18, "Обслуживание освещения в Щёлково",
        "Для замены светильников на территории предприятия укажите количество опор и расстояния между ними. Если часть опор стоит за складом, отметьте второй въезд и время доступа к нему."),
}


def local(slug, place, prep, lifts):
    if slug not in LOCAL:
        return ''
    h, title, task = LOCAL[slug]
    if slug == "balashiha":
        task += f' <a href="/uslugi/avtovyshka-dlya-montazha-vyvesok/#order?place={quote(place)}">Рассчитать вышку для замены вывески</a>.'
    elif slug == "pushkino":
        task += (f' Если нужно <a href="/uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/#order?place={quote(place)}">'
                 'убрать снег с крыши</a>, укажите длину карниза и время, когда двор будет свободен.')
    link = f'/avtovyshki/{h}-metrov/#order?place={quote(place)}'
    return (f'<h2 id="avtovyshka">{title}</h2><p>{task}</p>'
            + (f'<p>Аренда автовышки 28 м в {prep} стоит {rub(lifts[h])} за 8 часов без подачи. ' if h == 28 else
             f'<p>Ориентир для аренды автовышки {h} м в {prep} — от {rub(lifts[h])} за смену без подачи. ') +
            f'Высоту и вылет проверим с учётом нагрузки в люльке. <a href="{link}">Рассчитать вышку {h} м</a> '
            f'или <a href="/avtovyshki/#place={quote(place)}">сравнить все высоты</a>.</p>')

def delivery_link(machine):
    if machine == "вышки":
        return (f'<p>Для подачи автовышки за МКАД <a href="{INDEX}" data-platform-district>выберите город или округ Подмосковья</a>. '
                'Стоимость выезда зависит от адреса и даты. Если нужно объехать несколько фасадов, укажите последовательность остановок.</p>')
    return (f'<p><a href="{INDEX}">Найти город и рассчитать подачу автокрана по области</a>. '
            'Для разгрузки укажите КПП и время приёмки, для частного дома — въезд на участок и место стоянки машины.</p>')


def with_link(prose, machine, height=None, *, moscow=False):
    marker = '<h2>Частые вопросы</h2>'
    text = delivery_link(machine)
    if moscow:
        text = ('<p>Для объекта в городе <a href="/geo/moskva/#rayony-moskvy">'
                'выберите район Москвы и график крана или вышки</a>. '
                'Если техника нужна в разные дни, сроки можно указать отдельно.</p>' + text)
    if height == 28 and machine == "вышки":
        text += '<p>Для склада в Обухове <a href="/geo/noginsk/#doki">укажите время доступа к воротам и выберите число смен вышки 28 м</a>.</p>'
    if moscow and machine == "автокрана":
        text += ('<p>Для работ у складских ворот <a href="/geo/shchelkovo/#okna-u-vezda">'
                 'сверьте время разгрузки автокраном и замены светильников с вышки в Щёлково</a>.</p>')
        text += '<p>При доставке оборудования по частям <a href="/geo/sergiev-posad/#sekcii">сравните один и два выезда крана в Сергиево-Посадский округ</a>.</p>'
        text += ('<p>Если время приёмки ограничено, <a href="/geo/kotelniki/#dva-krana">сравните переезд одного крана и две машины в Котельниках</a>.</p>')
        text += ('<p>Для контейнера с грузом <a href="/geo/vidnoe/#konteyner-40">сравните смены кранов 40 и 50 т в Видном</a>. '
                 'Укажите массу брутто и точки подъёма.</p>')
    if machine == "вышки" and moscow:
        text += '<p><a href="/geo/dmitrov/#vezdehod-45">Вышка-вездеход 45 м в Белом Расте на несколько смен</a>.</p>'
        text += '<p><a href="/geo/vidnoe/#lyulka-26">Запросить в Видном вышку 26 м с раскладной люлькой</a>.</p>'
        text += ('<p>Если монтажнику нужно добраться до водостока над пристройкой, '
                 'посмотрите <a href="/geo/istra/#vodostok-22">как указать высоту 22 м и отступ от фасада в Истре</a>.</p>')
    if height == 18:
        text += ('<p>Для работ вдоль дороги <a href="/geo/serpuhov/#liniya-osveshcheniya">посчитайте стоянки у опор в Серпухове</a>. '
                 'Для вывески над въездом <a href="/geo/volokolamsk/#vyveska-chismena">уточните вылет до креплений в Чисмене</a>.</p>')
        text += ('<p>Когда бригада работает у нескольких домов, '
                 '<a href="/geo/kolomna/#dvory">соберите до трёх дворов Коломны в одну заявку на вышку</a>.</p>')
        text += ('<p>Если проезд освободят между поставками, <a href="/geo/chekhov/#avtovyshka">'
                 'запросите короткий выезд вышки в Чехове</a>.</p>')
        text += ('<p>Если опоры доступны в разные дни, <a href="/geo/shchelkovo/#avtovyshka">'
                 'сравните одну и две смены вышки 18 м в Щёлково</a>. Уточните стоимость повторной подачи.</p>'
                 '<p>Для замены светильников у общих ворот <a href="/geo/shchelkovo/#okna-u-vezda">'
                 'проверьте, свободен ли въезд по графику разгрузки</a>.</p>')
    elif height == 21:
        text += ('<p>Если нужно обработать стыки после монтажа, <a href="/geo/mozhaysk/#montazh-moduley">укажите разные даты для крана и вышки в Можайске</a>. '
                 'Для работ с двух сторон корпуса <a href="/geo/elektrostal/#dva-fasada">сравните две смены вышек 21 и 28 м в Электростали</a>.</p>')
        text += ('<p>Для осмотра навеса у доков <a href="/geo/stupino/#industrialnaya">'
                 'уточните площадку на Индустриальной в Ступине или Шматове</a>.</p>')
        text += ('<p>На складе в Клину нужно разгрузить оборудование и установить светильники? '
                 '<a href="/geo/moskovskaya-oblast/#klin-vorota">Укажите корпус и ворота для крана и вышки</a>.</p>')
    elif height == 28:
        text += ('<p>Если до фасада можно добраться только по грунту, '
                 '<a href="/geo/solnechnogorsk/#vezdehod">запросите автовышку-вездеход в Солнечногорске</a>.</p>')
        text += ('<p>Для работы у двух подъездов <a href="/geo/korolev/#avtovyshka">сравните графики вышки в Королёве</a>. '
                 'При двух сменах <a href="/geo/korolev/#stoyanka-28">проверьте разницу между стоянкой и повторной подачей</a>. '
                 'Если под витриной козырёк, посмотрите <a href="/geo/reutov/#avtovyshka">пример выбора между 21 и 28 м в Реутове</a>.</p>')
        text += ('<p>Если светильники меняют с нескольких стоянок, <a href="/geo/klin/#grafik">'
                 'рассчитайте, хватит ли одной смены автовышки в Клину</a> с учётом перестановок.</p>')
    if height:
        text = text.replace("#okruga", f"#mo-{height}m")
    return prose.replace(marker, text + marker, 1) if marker in prose else prose + text

CRANE_TASKS = {
    16: "Для тесного двора укажите ширину ворот, высоту арки и место для разворота.",
    25: "Для разгрузки плит в СНТ приложите схему последнего поворота и отметьте дальнюю точку укладки.",
    32: "Если кран работает с дороги за оградой, отметьте, где будет стоять грузовик и как далеко находится точка монтажа.",
    40: "Для монтажа балок укажите массу с оснасткой, высоту опор и место складирования.",
    50: "Для монтажа вентиляции сообщите расстояние от предполагаемой стоянки до блока на кровле и высоту парапета.",
    60: "При разгрузке оборудования у склада сообщите габариты места приёмки, время прибытия фуры и номер ворот.",
    70: "Если нужно переставить машину между корпусами, приложите схему проезда и отметьте рабочие позиции.",
    90: "Укажите въезд для крана и место разгрузки противовеса. Отдельный рейс согласуйте до заказа.",
    100: "При монтаже на действующем производстве уточните очередь въезда тягача, автокрана и машин с оснасткой.",
    150: "Для длинной смены укажите время для сборки на месте и согласуйте число машин сопровождения груза.",
    200: "Для расчёта мобилизации приложите план площадки, перечень грузов и график их поступления.",
    250: "Согласуйте последовательность рейсов с балластом и оснасткой, площадку для сборки и порядок выезда.",
}


def crane_route(prose, tonnes):
    link = (f'<p><a href="/geo/moskovskaya-oblast/#mo-{tonnes}t">Выбрать округ для подачи автокрана {tonnes} т</a>. '
            f'{CRANE_TASKS[tonnes]} Стоимость выезда уточняем по адресу объекта.</p>')
    marker = '<h2>Частые вопросы</h2>'
    if tonnes in (25, 32):
        link += ('<p>Сравнить 25 и 32 т для одной задачи можно в заявке '
                 '<a href="/geo/balashiha/#kran-25-32">на разгрузку плит в Балашихе</a> или '
                 '<a href="/geo/podolsk/#kran-25-32">на работу по двум адресам в Подольске</a>.</p>')
    return prose.replace(marker, link + marker, 1) if marker in prose else prose + link
