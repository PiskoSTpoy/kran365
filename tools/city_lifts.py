"""Сравнение смен и передача выбора в городскую заявку или в карточку конкретной высоты."""
from html import escape
from urllib.parse import quote

CITIES = {"korolev", "reutov", "shchelkovo"}


def rub(n):
    return f'{n:,} ₽'.replace(',', ' ')


def intro(slug, prep, cranes, lifts):
    lead = {
        "korolev": "КРАН365 подберёт вышку 18–50 м для фасада или вывески. Для разгрузки у корпуса укажите КПП и массу груза.",
        "reutov": "КРАН365 подберёт вышку для работы над козырьком и рассчитает аренду крана для подъёма на кровлю.",
        "shchelkovo": "КРАН365 подберёт вышку для замены светильников и автокран для разгрузки фур. Укажите график каждой машины.",
    }[slug]
    focus = {
        "korolev": "Сравните стоянку и выезд на второй день.",
        "reutov": "Уточните время доступа к витрине или кровле.",
        "shchelkovo": "Сравните смены для склада и уличного освещения.",
    }[slug]
    if slug == "shchelkovo":
        rates = f"Автовышка 18 м от {rub(lifts[18])}, автокран 32 т от {rub(cranes[32])}"
    else:
        t = 25 if slug == "korolev" else 32
        rates = f"Автовышка 28 м от {rub(lifts[28])}, автокран {t} т от {rub(cranes[t])}"
    return lead, f"{rates} за смену в {prep}. Подача отдельно. {focus}"


def _quote(city, height, count, rate):
    query = f"place={quote(city)}&amp;shifts={count}"
    price = f"от {rub(rate * count)}" if rate else "По запросу"
    term = "одна смена" if count == 1 else "две смены"
    label = f"{city}, автовышка {height} м, {term}, {price.lower()}"
    return (f'<td><a href="/avtovyshki/{height}-metrov/#order?{query}" '
            f'data-local-pick="{height}" data-shifts="{count}" aria-label="{escape(label)}">{price}</a></td>')


def _table(city, lifts):
    rows = []
    for h, rate in sorted(lifts.items()):
        rows.append(
            f'<tr><th scope="row"><a href="/avtovyshki/{h}-metrov/#place={quote(city)}">{h} м</a></th>'
            + _quote(city, h, 1, rate) + _quote(city, h, 2, rate) + '</tr>')
    return (
        '<p>Выберите сумму, чтобы указать высоту и срок в заявке. По ссылке в первом столбце '
        'можно посмотреть характеристики вышки.</p>'
        '<table class="local-rates"><thead><tr><th scope="col">Вышка</th>'
        '<th scope="col">1 смена</th><th scope="col">2 смены</th></tr></thead><tbody>'
        + ''.join(rows) + '</tbody></table>'
        '<p>В ставку входят оператор и топливо. Стоимость подачи, число выездов и доплаты '
        'согласуем отдельно. Две смены посчитаны по одинаковой ставке.</p>'
        f'<p><a href="/avtovyshki/#order?place={quote(city)}&amp;hours=0" data-local-pick="" '
        'data-shifts="short">Запросить вышку на несколько часов</a>. Сообщите время начала и окончания работ. '
        'Минимальную оплату уточним по адресу и дате.</p>')


def _parking(rate):
    return f'''<section id="stoyanka-28">
<h3>Автовышка 28 м в Королёве на два дня с ночной стоянкой или повторной подачей</h3>
<p>Две смены по одной ставке стоят от <strong>{rub(rate * 2)}</strong> до подачи и доплат.
Если первый выезд стоит одинаково, разница в сметах равна разнице между платой за ночь и повторным выездом.</p>
<p>Например, у <a href="https://tc-gelios-korolev.ru/">ТЦ «Гелиос» на проспекте Космонавтов, 20А</a>
есть наземная парковка. Для работ на таком объекте заранее уточните у администрации,
разрешат ли оставить вышку до утра и когда её пропустят на второй день.</p>
<div id="kl-compare" hidden data-rate="{rate}">
<p id="kl-help">Введите только согласованные суммы в целых рублях. Бесплатную услугу отметьте нулём.
Если стоимость пока неизвестна, оставьте поле пустым и запросите расчёт.</p>
<div class="kl-prices">
<label>Первая подача, ₽<input id="kl-first" class="input ym-disable-keys" inputmode="numeric" autocomplete="off" maxlength="12" aria-describedby="kl-help"></label>
<label>Стоянка за ночь, ₽<input id="kl-night" class="input ym-disable-keys" inputmode="numeric" autocomplete="off" maxlength="12" aria-describedby="kl-help"></label>
<label>Повторная подача, ₽<input id="kl-again" class="input ym-disable-keys" inputmode="numeric" autocomplete="off" maxlength="12" aria-describedby="kl-help"></label>
</div>
<output id="kl-result" aria-live="polite" for="kl-first kl-night kl-again"></output>
<label>Что включить в заявку
<select class="input" id="kl-plan"><option>Сравнить оба варианта</option>
<option>Ночная стоянка</option><option>Повторная подача</option></select></label>
<button class="btn btn--primary" id="kl-apply" type="button">В заявку на две смены</button>
</div></section>'''


def section(slug, city, prep, cranes, lifts, price_date):
    if slug not in CITIES:
        return ""
    if slug == "korolev":
        case = (
            '<p>Для ремонта шва на фасаде в Юбилейном отметьте верхнюю и нижнюю точки работ. '
            'Пришлите расстояние от стоянки до стены и фото пристройки, если она мешает подъехать. '
            'Для нескольких подъездов укажите время доступа к каждому.</p>'
            '<p>Например, если для первого подъезда по высоте, вылету и нагрузке подходит вышка 28 м, '
            f'одна смена стоит от {rub(lifts[28])}. Если ко второму подъезду можно попасть только '
            f'на следующий день, две смены обойдутся от {rub(lifts[28] * 2)} без подачи.</p>'
        )
        after = _parking(lifts[28]) + (
            '<h3>К какому входу подать вышку для монтажа вывески</h3>'
            '<p>В <a href="https://minzhil.mosreg.ru/sobytiya/novosti-ministerstva/gotovnost-pervogo-korpusa-zhk-kosmicheskii-kvartal-v-koroleve-prevysila">проекте первого корпуса ЖК «Космический Квартал»</a> '
            'шесть секций со сквозными подъездами, а магазины запланированы с внешней стороны дома. '
            'На таком объекте одного номера подъезда мало. Укажите секцию, номер помещения и сторону здания. '
            'Отметьте на фото витрину и высоту креплений.</p>'
            f'<p><a href="/uslugi/avtovyshka-dlya-montazha-vyvesok/#order?place={quote(city)}">'
            'Запросить вышку для вывесок по нескольким адресам</a></p>'
            '<h3>Если нужно разгрузить оборудование и обеспечить доступ к фасаду</h3>'
            '<p>Для разгрузки у проходной и монтажа с люльки запросите две позиции. '
            f'Например, по одной смене крана 25 т и вышки 28 м стоят от {rub(cranes[25] + lifts[28])} '
            'без подачи. Для проверки крана укажите массу оборудования с оснасткой и вылет.</p>'
        )
    elif slug == "shchelkovo":
        case = (
            '<p>Для замены светильников на предприятии в Щёлково разделите опоры на группы по въездам. '
            'Если часть находится за складом, укажите, можно ли проехать к ним по территории '
            'или нужен второй пропуск. Для каждой группы нужны высота светильников и расстояние '
            'от возможной стоянки до опоры.</p>'
            f'<p>Если бригада успевает обслужить обе группы за одну смену на вышке 18 м, ориентир от {rub(lifts[18])}. '
            f'Если склад освобождает проезд только на следующий день, две смены стоят от {rub(lifts[18] * 2)} '
            'без подачи. Уточните, потребуется ли повторный выезд.</p>'
        )
        after = (
            '<h3>Светильники над зоной разгрузки</h3>'
            '<p>Если на одной площадке предстоит разгрузить две фуры и заменить светильники, '
            'укажите раздельные часы доступа для крана и вышки. '
            f'В примере с одной сменой крана 32 т и одной сменой вышки 18 м сумма от {rub(cranes[32] + lifts[18])} '
            'без подачи обеих машин.</p>'
        )
    else:
        case = (
            '<p>Для работы у магазина в Реутове укажите, когда можно занять место у входа. '
            'Если выезд нужен до открытия, запросите минимальную оплату. Для второго фасада уточните, '
            'можно ли переехать к нему в тот же день и сколько времени займёт доступ к стоянке.</p>'
            f'<p>Например, одна смена вышки 21 м стоит от {rub(lifts[21])}, а 28 м — от {rub(lifts[28])}. '
            f'Разница за смену — {rub(lifts[28] - lifts[21])}. Для проверки вылета над козырьком '
            'нужны его глубина, высота креплений и суммарная масса людей и инструмента в люльке.</p>'
        )
        after = ""
    if after:
        after += ('<p><a href="#order">Рассчитать подачу автокрана</a> · '
                  f'<a href="/avtovyshki/#place={quote(city)}">Сравнить все высоты</a></p>')
    return (
        f'<h2 id="avtovyshka">Аренда автовышки в {prep} на одну или две смены</h2>'
        + case +
        f'<h3 id="ceny-avtovyshek">Цены без подачи по <a href="/kran365-avtovyshki.csv" download>'
        f'прайсу от {escape(price_date)} года</a></h3>'
        + _table(city, lifts) + after
    )


def service_links(slug):
    if slug == "avtovyshka-dlya-montazha-vyvesok":
        return (
            '<p>Если входы есть с двух сторон здания, посмотрите '
            '<a href="/geo/korolev/#avtovyshka">пример заказа для витрины в Королёве</a>. '
            'Для работы над козырьком можно '
            '<a href="/geo/reutov/#avtovyshka">сравнить цены вышек 21 и 28 м в Реутове</a>.</p>'
        )
    if slug == "avtovyshka-dlya-zameny-svetilnikov":
        return ('<p>Если проезд к части опор откроют на следующий день, '
                '<a href="/geo/shchelkovo/#avtovyshka">сравните стоимость одной и двух смен в Щёлково</a>. '
                'Для расчёта подачи уточните, нужно ли вышке снова выезжать на объект.</p>')
    return ""


def catalog_links():
    return (
        '<h3>Как сравнить выезды в Подмосковье</h3>'
        '<p>Для ремонта у разных подъездов посмотрите '
        '<a href="/geo/korolev/#avtovyshka">расчёт по фасаду в Королёве</a>, '
        'для монтажа над входом — <a href="/geo/reutov/#avtovyshka">пример с козырьком в Реутове</a>. '
        'Если опоры освещения доступны в разные дни, '
        '<a href="/geo/shchelkovo/#avtovyshka">сравните графики работ в Щёлково</a>.</p>'
        '<p>Если вышка 28 м нужна два дня подряд, <a href="/geo/korolev/#stoyanka-28">'
        'сравните ночную стоянку и второй выезд в Королёве</a> по согласованным суммам.</p>'
        '<p>Для склада в Клину <a href="/geo/moskovskaya-oblast/#kran-i-avtovyshka-v-klinu">'
        'сравните стоимость вышки 21 м и работы двух машин</a>. Вторая машина нужна, '
        'если требуется отдельно разгрузить оборудование краном.</p>'
    )
