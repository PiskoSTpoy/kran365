"""Сравнение смен и передача выбора в городскую заявку или в карточку конкретной высоты."""
from html import escape
from urllib.parse import quote

CITIES = {"korolev", "reutov", "shchelkovo"}


def rub(n):
    return f'{n:,} ₽'.replace(',', ' ')


def intro(slug, prep, cranes, lifts):
    lead = {
        "korolev": "КРАН365 подберёт вышку 18–50 м для фасада или вывески. Для разгрузки у корпуса укажите КПП и массу груза.",
        "reutov": f"В Реутове автовышка 28 м стоит {rub(lifts[28])} за 8 часов с оператором и топливом. Подача отдельно. Для монтажа вывески над входом укажите высоту креплений и выступ козырька.",
        "shchelkovo": "КРАН365 подберёт вышку для замены светильников и автокран для разгрузки фур. Укажите график каждой машины.",
    }[slug]
    focus = {
        "korolev": "Сравните стоянку и выезд на второй день.",
        "reutov": "Уточните время доступа к витрине или кровле.",
        "shchelkovo": "Сравните смены для склада и уличного освещения.",
    }[slug]
    if slug == "reutov":
        return lead, (f"Автовышка 28 м в Реутове — {rub(lifts[28])} за 8 часов с оператором и топливом. "
                      f"Вышка 21 м — от {rub(lifts[21])} за смену. Подача отдельно. Сравните вылет над козырьком.")
    if slug == "shchelkovo":
        rates = f"Автовышка 18 м от {rub(lifts[18])}, автокран 32 т от {rub(cranes[32])}"
    else:
        t = 25 if slug == "korolev" else 32
        rates = f"Автовышка 28 м от {rub(lifts[28])}, автокран {t} т от {rub(cranes[t])}"
    return lead, f"{rates} за смену в {prep}. Подача отдельно. {focus}"


def _quote(city, height, count, rate, fixed=False):
    query = f"place={quote(city)}&amp;shifts={count}"
    price = f"от {rub(rate * count)}" if rate else "По запросу"
    if fixed and height == 28:
        price = rub(rate * count)
    term = "одна смена" if count == 1 else "две смены"
    label = f"{city}, автовышка {height} м, {term}, {price.lower()}"
    return (f'<td><a href="/avtovyshki/{height}-metrov/#order?{query}" '
            f'data-local-pick="{height}" data-shifts="{count}" aria-label="{escape(label)}">{price}</a></td>')


def _table(city, lifts, fixed=False):
    rows = []
    for h, rate in sorted(lifts.items()):
        rows.append(
            f'<tr><th scope="row"><a href="/avtovyshki/{h}-metrov/#place={quote(city)}">{h} м</a></th>'
            + _quote(city, h, 1, rate, fixed) + _quote(city, h, 2, rate, fixed) + '</tr>')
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
<p>Две смены по одной ставке стоят <strong>{rub(rate * 2)}</strong> до подачи и доплат.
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


LIGHTING_FIELDS = """<div class="field">
  <label for="sh-poles">Сколько опор</label>
  <input class="input" id="sh-poles" inputmode="numeric" maxlength="6" data-local-detail="Опор освещения">
</div>
<div class="field">
  <label for="sh-lamps">Сколько светильников нужно заменить</label>
  <input class="input" id="sh-lamps" inputmode="numeric" maxlength="6" data-local-detail="Светильников к замене">
  <small>Например, на четырёх опорах по два светильника. Если меняете все, укажите 4 опоры и 8 светильников.</small>
</div>
<div class="field">
  <label for="sh-team">Кто меняет светильники</label>
  <select class="input" id="sh-team" data-local-detail="Замена светильников">
    <option value="">Уточнить позже</option>
    <option>Свои электрики</option>
    <option>Нужно уточнить возможность и цену работ электриков отдельно</option>
  </select>
</div>"""


def _access_windows():
    return '''<section id="okna-u-vezda">
<h3>Когда подавать кран и автовышку к одним воротам в Щёлково</h3>
<p>Если фура займёт проезд с 09:00 до 11:30, а бригаде нужен доступ к светильникам с 11:00 до 13:00,
оба графика затрагивают одни и те же 30 минут. Сообщите диспетчеру, какой интервал можно сдвинуть.</p>
<p>На <a href="https://ischelkovo.ru/">генплане парка «iЩелково»</a> найдите участок получателя.
Даже если обе машины едут через <a href="https://ischelkovo.ru/contact/">центральный въезд со стороны Хотовского проезда</a>,
уточните, нужны ли им одни ворота у корпуса. Для сравнения укажите время именно у этих ворот.</p>
<div id="sh-times" hidden>
<p>Время по Москве в пределах одного дня. Включите заезд, перестановки и освобождение проезда.</p>
<fieldset><legend>Фура и разгрузка автокраном</legend>
<div><label>Заезд<input id="sh-truck-start" type="time" class="input ym-disable-keys"></label>
<label>Выезд<input id="sh-truck-end" type="time" class="input ym-disable-keys"></label></div></fieldset>
<fieldset><legend>Автовышка у светильников</legend>
<div><label>Заезд<input id="sh-lift-start" type="time" class="input ym-disable-keys"></label>
<label>Выезд<input id="sh-lift-end" type="time" class="input ym-disable-keys"></label></div></fieldset>
<output id="sh-result" aria-live="polite" for="sh-truck-start sh-truck-end sh-lift-start sh-lift-end"></output>
<button type="button" class="btn btn--primary" id="sh-apply" disabled>Добавить график в заявку на обе машины</button>
<p>Согласуйте очерёдность с принимающей стороной. Часы у ворот не определяют число оплачиваемых смен.</p>
</div></section>'''


def _reutov_compare(lifts):
    return f'''<section id="kozyrek-21-28">
<h3>Вышка 21 или 28 м для работы над козырьком</h3>
<p>Автовышка 28 м в Реутове стоит <strong>{rub(lifts[28])} за 8 часов</strong>, две такие смены — {rub(2*lifts[28])}. В цену входят оператор и топливо. Подачу рассчитываем отдельно.</p>
<p>Для вышки 21 м уточните длительность смены. Если за те же 8 часов ставка составит {rub(lifts[21])}, разница без подачи будет {rub(lifts[28]-lifts[21])}. Чтобы проверить, хватит ли меньшей вышки, сообщите высоту креплений, выступ козырька, расстояние от стоянки до стены и общий вес людей с инструментом.</p>
<div class="rt-models"><div>
<strong>21 м · от {rub(lifts[21])} за смену</strong>
<p>У коленчатой вышки <a href="https://multitelgroup.com/en/Piattaforme/mx-210/">Multitel MX 210</a>
рабочая высота до 21,2 м, горизонтальный вылет до 9,8 м, нагрузка в люльке до 200 кг.</p>
</div><div>
<strong>28 м · {rub(lifts[28])} за 8 часов</strong>
<p>У <a href="https://www.palfinger.com/europe/en/our-products/aerial-platforms/aerial-work-platforms/models/p-280-ck.html">PALFINGER P 280 CK</a>
рабочая высота до 28 м, горизонтальный вылет до 18,8 м, нагрузка в люльке до 300 кг.</p>
</div></div>
<p>Цены указаны для классов вышек. Модели приведены для примера. Высота, вылет и нагрузка указаны как отдельные пределы.
Доступ к точке проверим по диаграмме конкретной машины, наличие уточним на дату работ.</p>
<div id="rt-choice" hidden>
<button type="button" id="rt-apply" class="btn btn--primary">Запросить сравнение 21 и 28 м</button>
<p>В заявке будет одна вышка с подбором класса. Если выбран заказ на обе машины, параметры крана сохранятся.</p>
</div></section>'''


def section(slug, city, prep, cranes, lifts, price_date):
    if slug not in CITIES:
        return ""
    if slug == "korolev":
        case = (
            '<h3 id="cena-28">Сколько стоят две смены автовышки 28 м в Королёве</h3>'
            f'<p>В КРАН365 смена автовышки 28 м на 8 часов с оператором и топливом стоит {rub(lifts[28])}, '
            f'две — <strong>{rub(lifts[28] * 2)}</strong> без подачи и доплат. Если работы идут два дня подряд, '
            '<a href="#stoyanka-28">сравните ночную стоянку и повторный выезд</a>.</p>'
            '<p>Уточните, на какой высоте должен стоять монтажник. Например, у '
            '<a href="https://www.palfinger.com/europe/en/our-products/aerial-platforms/aerial-work-platforms/models/p-280-ck.html">'
            'PALFINGER P 280 CK</a> рабочая высота 28 м, а пол люльки поднимается до 26 м. '
            'Это пример техники этого класса. Конкретную модель и доступ к точке на нужном вылете проверим по заявке.</p>'
            '<h3>Две витрины в один день или одна вышка на два дня</h3>'
            '<p>Допустим, нужно заменить две вывески на разных сторонах здания. '
            'Если две бригады должны работать одновременно по восемь часов, запросите две машины. '
            'Если работы можно провести по очереди, сравните с одной вышкой на два дня.</p>'
            f'<p>Если обеим бригадам подходит вышка 28 м и ставка та же, аренда в обоих вариантах стоит {rub(2 * lifts[28])}. '
            'В первом варианте добавьте подачу каждой машины и проверьте, есть ли два места для установки. '
            'Во втором уточните условия стоянки или повторного выезда. Наличие двух машин и доступ к '
            'обеим точкам подтверждаем по заявке.</p>'
            '<p>Например, для объекта у ТЦ «Ривер Парк» на Советской, 42А на '
            '<a href="https://river-park.info/shema/">схеме этажей</a> можно отметить нужные помещения. '
            'В <a href="https://river-park.info/karta/">маршрутах для посетителей</a> есть пешеходный мост. '
            'Для расчёта подачи пришлите точку въезда техники, часы допуска от администрации и фото '
            'обеих вывесок с улицы. Для каждой стороны <a href="/video/kak-vybrat-avtovyshku-dlya-fasada/">'
            'проверьте высоту от уровня стоянки</a>.</p>'
            '<p>Для ремонта шва на фасаде в Юбилейном отметьте верхнюю и нижнюю точки работ. '
            'Пришлите расстояние от стоянки до стены и фото пристройки, если она мешает подъехать. '
            'Для нескольких подъездов укажите время доступа к каждому.</p>'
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
            '<p>В аренду входят вышка, оператор и топливо. Работа электриков, светильники и расходные материалы '
            'в ставку не входят. На одной опоре бывает несколько светильников. '
            '<a href="#order" data-local-mode="lift" data-class="18">Указать число опор и светильников для вышки 18 м</a>.</p>'
        )
        after = (
            '<h3 id="fonari-na-allee">Как заказать вышку для фонарей вдоль аллеи</h3>'
            '<p>В <a href="https://shhyolkovo.ru/news/preobrazhenie-parka/">Центральном парке Щёлкова</a> '
            'опоры освещения расположены вдоль велодорожки, на центральной аллее и у спортивных площадок. '
            'Для похожего объекта отметьте на плане, куда разрешён въезд техники и где заканчивается твёрдое покрытие.</p>'
            '<p>Допустим, к первым четырём фонарям можно подъехать по дороге, а два дальних стоят за газоном. '
            'Укажите высоту этих двух светильников и расстояние до них от ближайшей разрешённой стоянки. '
            f'Попросите <a href="/uslugi/avtovyshka-dlya-zameny-svetilnikov/#order?place={quote(city)}">'
            'сравнить работу с дороги и подачу вышки-вездехода</a>. Стоимость проезда по грунту и возможность заезда уточняют отдельно.</p>'
            '<h3>Светильники над зоной разгрузки</h3>'
            '<p>Если на одной площадке предстоит разгрузить две фуры и заменить светильники, '
            'укажите раздельные часы доступа для крана и вышки. '
            f'В примере с одной сменой крана 32 т и одной сменой вышки 18 м сумма от {rub(cranes[32] + lifts[18])} '
            'без подачи обеих машин.</p>'
        ) + _access_windows()
    else:
        case = (
            _reutov_compare(lifts)
            + '<h3>Как согласовать работу у двух входов</h3>'
            '<p>Например, на <a href="https://reutov-park.com/parking/">странице парковки ТРЦ «Реутов Парк»</a> '
            'на Носовихинском шоссе, 45 указаны первый и второй входы. Для заказа вышки одного адреса мало. '
            'Отметьте на фото нужную вывеску, а на схеме — согласованный с администрацией въезд для техники и место установки опор.</p>'
            '<p>Если вывески две, укажите, когда откроют въезд и к какому часу нужно освободить каждый проход. '
            'Попросите включить в расчёт уборку опор, переезд и повторную установку. Если до открытия магазина '
            'времени мало, сравните одну смену с двумя короткими выездами с учётом минимальной оплаты и подачи за каждый выезд.</p>'
        )
        after = ""
    if after:
        after += ('<p><a href="#order">Рассчитать подачу автокрана</a> · '
                  f'<a href="/avtovyshki/#place={quote(city)}">Сравнить все высоты</a></p>')
    return (
        f'<h2 id="avtovyshka">Аренда автовышки в {prep} на одну или две смены</h2>'
        + case +
        f'<h3 id="ceny-avtovyshek">Цены без подачи по <a href="/kran365-avtovyshki.csv" download>'
        f'прайсу{" КРАН365" if slug in {"korolev", "reutov"} else " от " + escape(price_date) + " года"}</a></h3>'
        + ('<p>Для вышки 28 м ставка за 8 часов подтверждена 29 декабря 2026 года. '
           'Цены других высот приведены для сравнения.</p>' if slug in {"korolev", "reutov"} else "")
        + _table(city, lifts, fixed=slug in {"korolev", "reutov"}) + after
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
                'Если светильники над разгрузочными воротами, <a href="/geo/shchelkovo/#okna-u-vezda">'
                'сверьте время работы вышки с заездом фуры</a>.</p>')
    return ""


def catalog_links(lifts):
    return (
        '<h3>Как сравнить выезды в Подмосковье</h3>'
        '<p>Если работа в двух дворах Коломны вместе с переездом займёт одну смену, '
        f'аренда автовышки 18 м обойдётся от {rub(lifts[18])}. Две смены по той же ставке — от {rub(2 * lifts[18])}. '
        'Подачу и переезд считаем отдельно. <a href="/geo/kolomna/#dvory-18">Указать два двора в Коломне '
        'и запросить вышку 18 м</a>. Для каждого адреса укажите задачу и часы доступа.</p>'
        '<p>Для ремонта у разных подъездов посмотрите '
        '<a href="/geo/korolev/#avtovyshka">расчёт по фасаду в Королёве</a>, '
        'для монтажа над входом — <a href="/geo/reutov/#avtovyshka">пример с козырьком в Реутове</a>. '
        'Если опоры освещения доступны в разные дни, '
        '<a href="/geo/shchelkovo/#avtovyshka">сравните графики работ в Щёлково</a>. Если у ворот ждут фуру, '
        '<a href="/geo/shchelkovo/#okna-u-vezda">проверьте время въезда обеих машин</a>.</p>'
        '<p>Если вышка 28 м нужна два дня подряд, <a href="/geo/korolev/#stoyanka-28">'
        'сравните ночную стоянку и второй выезд в Королёве</a> по согласованным суммам.</p>'
        '<p>Для склада в Клину <a href="/geo/moskovskaya-oblast/#kran-i-avtovyshka-v-klinu">'
        'сравните стоимость вышки 21 м и работы двух машин</a>. Для разгрузки краном и монтажа с вышки '
        '<a href="/geo/moskovskaya-oblast/#klin-vorota">укажите общие ворота и время въезда</a>.</p>'
    )
