"""Конкретные задачи двух типов техники в одном городе. Примеры не означают участие в проектах."""

from urllib.parse import quote
import confirmed_shifts as packages
import city_crane_pair
import west_rental

import district_jobs
import district_sites
import crane_clock
import moscow_districts
from district_lifts import move_location
from city_lifts import CITIES, LIGHTING_FIELDS, intro as city_intro, rub


# Грузоподъёмность и число смен крана, высота и число смен вышки в примере.
PLANS = {
    **district_jobs.PLANS,
    **district_sites.PLANS,
    "kolomna": (25, 1, 18, 1),
    "zhukovskiy": (25, 1, 21, 1),
    "solnechnogorsk": (32, 1, 28, 1),
    "chekhov": (25, 1, 18, 1),
    "stupino": (32, 1, 21, 1),
    "sergiev-posad": (50, 1, 28, 1),
    "noginsk": (32, 1, 28, 1),
    "dmitrov": (32, 1, 28, 1),
    "kotelniki": (25, 1, 28, 1),
    "vidnoe": (25, 1, 45, 1),
    "istra": (25, 1, 28, 1),
    "korolev": (25, 1, 28, 1),
    "shchelkovo": (32, 1, 18, 1),
    "odincovo": (25, 1, 28, 1),
    "lyubercy": (25, 2, 28, 1),
    "reutov": (32, 1, 28, 1),
    "ramenskoe": (32, 1, 28, 2),
    "krasnogorsk": (32, 1, 28, 1),
    "himki": (25, 1, 28, 1),
}


# Другая организация работ или другой класс техники. Это взаимоисключающие сметы.
ALTERNATIVES = {
    **district_jobs.ALTERNATIVES,
    **district_sites.ALTERNATIVES,
    "kolomna": (25, 1, 18, 2, "Если второй двор доступен только на следующий день и нужна ещё одна смена вышки"),
    "zhukovskiy": (32, 1, 21, 1, "Если после проверки вылетов вместо 25 т согласован автокран 32 т"),
    "solnechnogorsk": (32, 1, 28, 2, "Если для освещения второго блока вышке нужна ещё одна смена"),
    "chekhov": (25, 1, 18, 2, "Если часть светильников доступна только на второй день"),
    "stupino": (32, 2, 21, 1, "Если для приёмки второй партии нужна ещё одна смена крана"),
    "sergiev-posad": (50, 2, 28, 1, "Если за секцией на хранении кран вернётся на второй день"),
    "noginsk": (32, 1, 28, 2, "Если вторые ворота доступны только на следующий день"),
    'reutov': (50, 1, 28, 1, 'Если для подъёма блока на крышу по грузовой таблице нужен кран 50 т'),
    'himki': (25, 1, 28, 2, 'Если доступ ко второму фасаду откроют на следующий день'),
    'korolev': (25, 1, 28, 2, 'Если у второго корпуса монтаж продолжится на следующий день'),
    'lyubercy': (25, 1, 28, 1, 'Если склад примет обе поставки за одну смену крана'),
    'odincovo': (25, 1, 21, 2, 'Если для водостока подходит вышка 21 м и к двум стенам подъезжают в разные дни'),
    'dmitrov': (32, 1, 28, 2, 'Если для второго ската нужна ещё одна смена вышки'),
    'kotelniki': (25, 1, 28, 2, 'Если монтаж у второго входа пройдёт завтра'),
    'vidnoe': (25, 1, 45, 2, 'Если на второй день нужна только вышка'),
    'istra': (25, 1, 28, 2, 'Если к дальним воротам вышка подъедет в другой день'),
    'krasnogorsk': (32, 1, 28, 2, 'Если во втором дворе вышка работает ещё одну смену'),
    'ramenskoe': (32, 1, 28, 3, 'Если вышка нужна и при приёмке ферм, и в два дня монтажа обшивки'),
    'shchelkovo': (32, 2, 18, 1, 'Если вторая фура придёт на следующий день и кран нужен ещё на смену'),
}


def scenarios(slug, cranes, lifts):
    base = district_jobs.JOBS[slug][2] if slug in district_jobs.JOBS else 'По графику из примера'
    if slug in district_sites.PLANS:
        base = "Если дополнительно нужен кран на одну смену" if district_sites.FIELDS[slug][0] == "lift" else "Если дополнительно нужна вышка на одну смену"
    def row(t, c, h, v, reason):
        total = rub(cranes[t] * c + lifts[h] * v)
        estimate = "" if slug in (packages.WITH_LOCAL | {"moskva"}) and (t, h) == (25, 28) else "от "
        return (f'<p>{reason} — <a href="/avtokrany/{t}-tonn/" data-shifts="{c}">кран {t} т</a> × {c} и '
                f'<a href="/avtovyshki/{h}-metrov/" data-shifts="{v}">вышка {h} м</a> × {v}. '
                f'<b>{estimate.capitalize()}{total}</b> без подачи.</p>'
                f'<p class="local-preset" hidden><a href="#order" data-local-plan="{t},{c},{h},{v}">'
                f'Выбрать вариант {estimate}{total}</a></p>')
    return ('<h3>Что изменится в смете</h3><p>Множитель показывает число полных смен каждой машины. '
            'Для заявки выберите один вариант. Подходящий класс проверим по условиям работ.</p>'
            + row(*PLANS[slug], base) + row(*ALTERNATIVES[slug]))


def lead(slug, prep, cranes, lifts):
    if slug in CITIES:
        return city_intro(slug, prep, cranes, lifts)
    t, _, h, _ = PLANS[slug]
    topic = {
        **district_jobs.LEADS,
        **district_sites.LEADS,
        "kolomna": "Добавьте до трёх дворов с графиком для автовышки.",
        "zhukovskiy": "Для разгрузки у дока можно сравнить две стоянки крана.",
        "solnechnogorsk": "Укажите въезды в Есипово. Вышка-вездеход по запросу.",
        "stupino": "Уточните площадку на Индустриальной и график поставок.",
        "chekhov": "Укажите время прибытия фуры и доступ к фасаду после разгрузки.",
        "sergiev-posad": "Сравните установку модулей с машин и повторный выезд из-за хранения.",
        "noginsk": "Укажите КПП и время доступа к докам. Сравните один и два выезда вышки.",
        "dmitrov": "Для грунтового подъезда запросите полный привод отдельно для крана или вышки.",
        "kotelniki": "Сравните один кран с переездом и два по адресам. Для вышки задайте график.",
        "vidnoe": "Для контейнера сравните 40 и 50 т. Вышку 26 м с раскладной люлькой подберём по запросу.",
        "istra": "В Дедовске сравните краны 25 и 32 т. Для фасада выберите вышку или запросите подбор.",
        "odincovo": "Для установки бытовки и ремонта водостока укажите въезд на участок.",
        "lyubercy": "Для склада укажите ворота разгрузки и часы доступа к рампе.",
        "reutov": "Для подъёма на крышу укажите массу блока, для работ с фасада — высоту креплений.",
        "ramenskoe": "Для монтажа ангара задайте разное число смен крана и вышки.",
        "krasnogorsk": "Для работ во дворе укажите точку разгрузки и сторону фасада.",
        "himki": "Для разгрузки станка и замены вывесок укажите корпус и КПП.",
    }[slug]
    if slug in packages.REGIONAL:
        crane = f"дорожный автокран 25 т — {rub(cranes[t])} за 8 часов" if t == 25 else f"автокран {t} т от {rub(cranes[t])} за смену"
        lift = f"автовышка 28 м — {rub(lifts[h])} за 8 часов" if h == 28 else f"автовышка {h} м от {rub(lifts[h])} за смену"
        desc = f"В {prep} {crane}, {lift} без подачи. {topic}"
    else:
        desc = (f"В {prep} смена автокрана {t} т — от {rub(cranes[t])}, автовышки {h} м — от {rub(lifts[h])} "
                f"без подачи. {topic}")
    return f"{topic} КРАН365 уточнит стоимость выезда по адресу и дате.", desc


def question(slug, lifts):
    if slug in district_sites.PLANS:
        return district_sites.question(slug, lifts)
    if slug in district_jobs.PLANS:
        return district_jobs.question(slug, lifts)
    shift = rub(lifts[28])
    pairs = {
        "kolomna": ("Как посчитать стоимость автовышки 18 м на два адреса в Коломне?",
                    f"Если оба адреса с переездом укладываются в одну смену, ставка за неё от {rub(lifts[18])}. Две полные смены по той же ставке стоят от {rub(2*lifts[18])}. Подачу и переезд считаем отдельно по маршруту."),
        "zhukovskiy": ("Сколько стоит автовышка 21 м в Жуковском для осмотра ворот?",
                       f"Смена с оператором и топливом стоит от {rub(lifts[21])} без подачи. Для короткого осмотра сообщите часы доступа к воротам. Минимальную оплату уточним отдельно."),
        "solnechnogorsk": ("Сколько стоят две смены автовышки 28 м в Солнечногорске?",
                          f"При обычном подъезде две смены по 8 часов стоят {rub(2*lifts[28])} без подачи. Оператор и топливо включены. Если нужен вездеход, подтвердим другую ставку по условиям подъезда."),
        "chekhov": ("Сколько стоит аренда автовышки 18 м в Чехове для замены освещения?",
                    f"Одна полная смена с оператором и топливом стоит от {rub(lifts[18])}, две — от {rub(2*lifts[18])}. При коротком доступе к светильникам запросите минимальную оплату. Подачу считаем отдельно."),
        "stupino": ("Как считается смена вышки 21 м для работы на двух сторонах корпуса в Ступине?",
                    f"Если обе стороны удаётся обслужить за одну смену, аренда с оператором и топливом стоит от {rub(lifts[21])} без подачи. Уточните, нужен ли выезд за территорию между точками и когда откроют второй проезд."),
        "sergiev-posad": (
            "Можно ли заказать кран и вышку в Сергиев Посад на разные дни?",
            f"Да. Например, смена автовышки 28 м на 8 часов стоит {shift} без подачи. Укажите отдельные даты разгрузки "
            "и высотных работ. Диспетчер уточнит стоимость выезда каждой машины и доступ к месту монтажа."),
        "noginsk": (
            "Как рассчитать выезд автовышки 28 м к двум воротам в Обухове?",
            f"Если обе точки доступны за одну смену на 8 часов, работа стоит {shift} без подачи. "
            "За две полные смены без подачи — " + rub(2*lifts[28]) + ". "
            "Укажите часы доступа у каждых ворот и время на переезд между ними."),
        "dmitrov": (
            "Как узнать цену автовышки-вездехода в Дмитровском округе?",
            "Выберите полный привод в разделе автовышки. Укажите высоту, нагрузку, график и покрытие последнего участка дороги. "
            "Для вездехода КРАН365 подтверждает цену и наличие отдельно от ставок обычных машин."),
        "kotelniki": (
            "Как заказать вышку в Котельниках, если даты выездов меняются?",
            "Выберите «Уточнить по графику» и перечислите адреса, число точек и часы доступа. КРАН365 уточнит минимальную оплату "
            "за выезд и условия для нескольких адресов в течение дня."),
        "vidnoe": (
            "Какая цена у автовышки 26 м с раскладной люлькой в Видном?",
            "Цена по запросу. Для проверки укажите ширину люльки в рабочем положении, нагрузку, высоту и расстояние до фасада. "
            "После уточнения модели диспетчер рассчитает смену и выезд к вашему дому."),
        "istra": (
            "Как заказать автовышку в Истре, если в заявке указано 22 м?",
            "Уточните, нужны ли 22 м до места работ или до пола люльки. Если нужен именно класс 22 м, "
            "запросите наличие и ставку отдельно. Для подбора по высоте нужны расстояние до фасада, выступ препятствия "
            "и нагрузка в люльке. Тарифы для 21 и 28 м не определяют цену 22 м."),
        "korolev": (
            "Как сравнить ночную стоянку и повторную подачу в Королёве?",
            f"Две смены по 8 часов стоят {rub(lifts[28] * 2)} с оператором и топливом без подачи и доплат. "
            "При одинаковой цене первого выезда сравните стоимость ночной стоянки и повторной подачи. Возможность оставить машину на ночь согласуйте с владельцем площадки."),
        "shchelkovo": (
            "Как рассчитать аренду автовышки для замены светильников в Щёлково?",
            f"Смена автовышки 18 м стоит от {rub(lifts[18])} без подачи. Для подбора укажите высоту светильников, "
            "доступ к каждой группе опор и нагрузку на люльку. Для короткого выезда запросите минимальную оплату."),
        "odincovo": (
            "Сколько стоит вызвать автовышку на два часа в Одинцово?",
            f"Короткий выезд рассчитываем по адресу и дате. Смена вышки 28 м стоит {shift} за 8 часов без подачи. "
            "Делить эту сумму на часы нельзя. Укажите, сколько займёт работа и на какое время можно занять проезд. "
            "Запросите минимальную оплату с выездом до участка."),
        "lyubercy": (
            "Можно ли вызвать автовышку к рампе в Люберцах между двумя фурами?",
            "Укажите, когда первая машина освободит док и к какому времени прибудет следующая. "
            "Нужно учесть время на въезд, установку и выезд вышки. По фото и размерам навеса проверим, "
            "можно ли подойти к светильникам со свободной стороны рампы."),
        "reutov": (
            "Как заказать автовышку в Реутове для работы над входом в магазин?",
            "Покажите на фото высоту креплений, глубину козырька и доступную стоянку. "
            "Укажите число монтажников, суммарную массу людей и инструмента и согласованные часы работы у входа. "
            "Если входов два, отметьте каждый, чтобы оценить необходимость перестановки."),
        "ramenskoe": (
            "Можно ли заказать кран на день, а автовышку на два дня в Раменском?",
            f"Да, укажите отдельные сроки. Две смены автовышки 28 м по 8 часов — {rub(lifts[28]*2)} "
            "без подачи. Смену крана считаем отдельно. Уточните, разрешена ли ночная стоянка вышки "
            "на объекте или на второй день нужен новый выезд."),
        "krasnogorsk": (
            "Как указать место работы автовышки во дворе в Красногорске?",
            "Назовите корпус и подъезд, покажите на фото нужный участок фасада и возможное место стоянки. "
            "Сообщите высоту рабочей точки и расстояние до неё по горизонтали. "
            "Если кран займёт тот же проезд, укажите время, когда он его освободит."),
        "himki": (
            "Как посчитать выезд автовышки на две стороны склада в Химках?",
            "Укажите высоту креплений и время доступа к каждому фасаду, а также маршрут между ними. "
            "Если для переезда нужен повторный пропуск, сообщите время оформления. "
            "От этого зависит, можно ли выполнить обе работы за одну смену."),
    }
    return pairs[slug]


def details(slug):
    if slug == 'odincovo':
        return (
            '<h3>Вывеска на закруглённом фасаде в Одинцово</h3>'
            '<p>Например, <a href="https://minzhil.mosreg.ru/sobytiya/novosti-ministerstva/v-torgovom-centre-odinburg-zaversheny-monolitnye-raboty">ТЦ «Одинбург»</a> '
            'спроектирован в форме сектора кольца с паркингом под зданием. На таком фасаде расстояние '
            'от одной стоянки вышки до левого и правого края вывески может различаться. '
            'Отметьте на плане оба края и высоту креплений. У ответственного за объект уточните '
            'границы подземной части и условия размещения машины. Это поможет оценить число перестановок.</p>'
            f'<p><a href="/uslugi/avtovyshka-dlya-montazha-vyvesok/#order?place={quote("Одинцово")}">Добавить несколько точек монтажа</a></p>')
    if slug == 'lyubercy':
        return (
            '<h3>Разгрузка у дока или ворот в Токареве</h3>'
            '<p>В <a href="https://parametr.space/news/poluceno-razresenie-na-stroitel-stvo-pervoj-oceredi-promparka-tokarevo">промпарке «Токарево» в округе Люберцы</a> '
            'у каждого блока своя <a href="https://parametr.space/news/v-pervoj-oceredi-promparka-tokarevo-prodano-70-plosadej">зона погрузки с доком или воротами</a>. '
            'Для расчёта подачи укажите корпус, блок и номер дока. Согласуйте, куда автокран должен поставить груз '
            'и кто переместит его дальше внутрь здания. Если нужна вышка, приложите фото навеса '
            'и укажите, на сколько он выступает над рампой.</p>')
    if slug == 'reutov':
        return (
            '<h3>Как учесть въезд в паркинг при монтаже вывески</h3>'
            '<p>В проекте <a href="https://minzhil.mosreg.ru/sobytiya/novosti-ministerstva/parking-na-450-mashino-mest-stroyat-v-zhk-evo">паркинга ЖК «ЭВО» в Реутове</a> '
            'на первом этаже предусмотрены коммерческие помещения и автомойка. Для работы вышки на подобном объекте '
            'укажите, к какому помещению относится вывеска. Покажите на схеме полосу въезда и расстояние '
            'от согласованной стоянки до креплений. Если доступ возможен только до открытия, сообщите время освобождения проезда.</p>'
            f'<p><a href="/uslugi/avtovyshka-dlya-montazha-vyvesok/#order?place={quote("Реутов")}">Указать время для каждого фасада</a></p>')
    if slug == 'ramenskoe':
        return (
            '<h3>Подача на территорию промпарка в Игумнове</h3>'
            '<p><a href="https://realitek.ru/projects/ramenskiy/">Промышленно-логистический парк «Раменский»</a> '
            'находится в селе Игумново рядом со станцией Донино. В адресе укажите село, номер корпуса, '
            'грузовые ворота и контакт на КПП. Для автокрана, вышки и машины с фермами уточните, '
            'когда подать сведения для пропуска. Круглосуточная охрана не означает, что груз примут ночью.</p>'
            '<p><a href="#order" data-order-area="Игумново">Указать Игумново в заявке</a></p>')
    return ""

INQUIRY_HEIGHTS = (15, 16, 20, 22, 24, 25, 30)


def extra_lift_choices(slug):
    town = {"shchelkovo": "Щёлково", "reutov": "Реутове", "ramenskoe": "Раменском",
            "balashiha": "Балашихе", "lyubercy": "Люберцах"}[slug]
    links = " · ".join(
        f'<a href="#order" data-local-mode="lift" data-class="{n}" style="white-space:nowrap">{n} м</a>'
        for n in INQUIRY_HEIGHTS
    )
    return (f'<h3 id="vysota-pod-zakaz">Другие высоты автовышек в {town}</h3>'
            f'<p>Выберите высоту для расчёта смены с оператором. Подачу по адресу укажем отдельно.</p><p>{links}</p>'
            '<p>В заявке можно изменить срок и указать тип стрелы. '
            'Диспетчер уточнит наличие и стоимость после проверки условий на объекте.</p>')


def _machine(key, label, rates, unit, extra, timed=False, fixed_class=None, inquiry=()):
    sizes = sorted(set(rates).union(inquiry)) if inquiry else rates
    classes = ''.join(
        f'<option value="{n}" data-inquiry>{n} {unit} · по запросу</option>' if n not in rates else
        f'<option value="{n}" data-price="{rate or ""}"{marker}>{n} {unit} · '
        f'{("" if marker else "от ") + rub(rate) if rate else "по запросу"}</option>'
        for n in sizes
        for rate in [rates.get(n)]
        for marker in [' data-shift-hours="8"' if n == fixed_class else ""])
    if key == 'crane':
        classes += '<option value="pair">Сравнить 25 и 32 т</option>'
    shifts = ''.join(f'<option>{i}</option>' for i in range(1, 61))
    short = '<option value="short">Несколько часов</option>' if key == 'lift' or timed else ''
    if timed:
        extra = crane_clock.CONTROLS + extra
    return f"""<fieldset class="local-unit" id="local-{key}" hidden>
      <legend>{label}</legend>
      <div class="field"><label for="local-{key}-class">Класс и цена за смену</label>
      <select class="input" id="local-{key}-class"><option value="">Нужен подбор</option>{classes}</select></div>
      <div class="field"><label for="local-{key}-shifts">{"Срок аренды крана" if timed else "Сколько смен нужно"}</label>
      <select class="input" id="local-{key}-shifts">{shifts}{short}<option value="long">Больше 60</option><option value="">Уточнить по графику</option></select></div>
      {extra}
      <div class="field"><label for="local-{key}-when">График этой машины</label>
      <input class="input" id="local-{key}-when" maxlength="100" placeholder="Дни и часы на объекте" data-local-detail="{label}, график"></div>
      <a class="local-card" id="local-{key}-card" data-local-card hidden></a>
    </fieldset>"""


def enhance(doc, slug, cranes, lifts, town):
    def once(before, after):
        nonlocal doc
        if doc.count(before) != 1:
            raise ValueError(f"Проверьте шаблон города {slug}: {before[:65]}")
        doc = doc.replace(before, after)

    if slug != "moskva":
        t, _, h, _ = PLANS[slug]
        example = scenarios(slug, cranes, lifts)
        marker = '<p><a href="#order">Рассчитать подачу автокрана</a>'
        if slug in district_jobs.PLANS:
            marker = '<h3 id="ceny-avtovyshek">'
            once(marker, example + marker)
        else:
            once(marker, example + marker.replace('href="#order"', 'href="#order" data-local-mode="crane"'))
        fixed = (slug in packages.CITIES or slug in {"odincovo", "lyubercy", "reutov"}
                 or (slug in packages.REGIONAL and (t, h) == (25, 28)))
        once('<div class="actions"><a class="btn btn--primary btn--lg" href="#order">', _header(doc, town, t, h, cranes, lifts, fixed))
    else:
        once('<div class="actions"><a class="btn btn--primary btn--lg" href="#order">', moscow_districts.header(cranes, lifts))
    if slug in ('balashiha', 'podolsk'):
        marker = '<small>По одной смене с оператором и топливом.'
        once(marker, '<div class="local-quick"><a href="#kran-25-32">Сравнить 25 и 32 т</a></div>' + marker)
    if slug == 'odincovo':
        once('<strong>Аренда за 8 часов</strong>', '<strong>Аренда за 8 часов</strong>'
             '<div class="local-quick"><a href="#odincovo-50-60">Сравнить 50 и 60 т</a></div>')
    if slug in crane_clock.NOTES:
        point = '<h2 id="rayony-moskvy">' if slug == "moskva" else '<h2 id="avtovyshka">'
        if 'id="korotkaya-podacha"' not in doc:
            once(point, crane_clock.section(slug) + point)
        more = '</div><a class="btn btn--primary btn--lg" href="#order">'
        once(more, '<a href="#korotkaya-podacha">Автокран на несколько часов</a>' + more)
        doc = doc.replace('data-shifts="short">На несколько часов', 'data-shifts="short">Вышка на часы')
    doc = _order_fields(doc, slug, cranes, lifts)
    if slug == 'istra':
        once('</body>', '<script src="/assets/istra.js?v=1"></script>\n</body>')
    return doc


def _header(doc, town, t, h, cranes, lifts, fixed=False):
    with_rates = 'class="local-rates"' in doc
    prefix = "" if fixed else "от "
    if fixed:
        t, h = 25, 28
        assert (cranes[t], lifts[h]) == (packages.PRICES[packages.CRANE], packages.PRICES[packages.LIFT])
    crane_prefix = "" if t == 25 else prefix
    crane_pick = f'<a href="#order" data-local-mode="crane" data-class="{t}"><span>Автокран {t} т</span> <b>{crane_prefix}{rub(cranes[t])}</b></a>'
    lift_prefix = "" if h == 28 else prefix
    lift_pick = f'<a href="#order" data-local-mode="lift" data-class="{h}"><span>Автовышка {h} м</span> <b>{lift_prefix}{rub(lifts[h])}</b></a>'
    if with_rates:
        compare = (
            '<div class="local-quick"><a class="local-compare" href="#ceny-avtovyshek">Цены вышек</a>'
            f'<a class="local-hourly" href="/avtovyshki/#order?place={quote(town)}&amp;hours=0" '
            'data-local-pick="" data-shifts="short">На несколько часов</a></div>'
        )
        picks = (compare, lift_pick, crane_pick)
    else:
        picks = (crane_pick, lift_pick)
    choices = "\n      ".join(picks)
    return f"""<div class="actions local-actions">
    <div class="local-start">
      <strong>Аренда за {"8 часов" if fixed else "смену"}</strong>
      {choices}
      <a href="#order" data-local-mode="both" data-class="{t},{h}"><span>Обе машины</span> <b>{prefix}{rub(cranes[t]+lifts[h])}</b></a>
      <small>По одной смене с оператором и топливом. Подача отдельно.</small>
    </div><a class="btn btn--primary btn--lg" href="#order">"""


def _chassis(key, title):
    return f"""<div class="field"><label for="drive-{key}">{title}, условия подъезда</label>
      <select class="input" id="drive-{key}" data-local-detail="{title}, шасси">
        <option value="">Обычный подъезд</option><option value="Нужен полный привод">Полный привод</option>
        <option value="Нужна проверка проезда">Проверить проезд</option>
      </select>
      <small>Полный привод и сложный проезд рассчитываем отдельно.</small></div>"""


def _truss_plan():
    def trip(key, title, time_id):
        return f"""<div class="field">
            <label for="{time_id}">{title} · дата и время прибытия</label>
            <input class="input" id="{time_id}" data-local-detail="{title}, прибытие" maxlength="100"></div>
          <div class="field">
            <label for="truss-{key}-length">Длина фермы, м</label>
            <input class="input" id="truss-{key}-length" data-local-detail="{title}, длина фермы (м)" inputmode="decimal" maxlength="16"></div>
          <div class="field">
            <label for="truss-{key}-mass">Масса самой тяжёлой фермы с оснасткой, т</label>
            <input class="input" id="truss-{key}-mass" data-local-detail="{title}, масса с оснасткой (т)" data-crane-mass inputmode="decimal" maxlength="16"></div>
          <div class="field">
            <label for="truss-{key}-method">Куда подать ферму</label>
            <select class="input" id="truss-{key}-method" data-local-detail="{title}, приёмка">
              <option value="">Уточнить</option><option>На складирование</option><option>Сразу на монтаж</option>
            </select></div>"""

    return f"""<details id="truss-plan" class="ym-hide-content">
        <summary>График поставки ферм</summary>
        <div class="field">
          <label for="truss-trips">Сколько рейсов планируется</label>
          <select class="input" id="truss-trips" data-local-detail="Поставка ферм">
            <option value="">Один рейс</option><option>Два или больше</option>
          </select>
          <small>За одну смену можно принять несколько рейсов, если позволяет график. Количество смен укажите отдельно.</small>
        </div>
        {trip('first', 'Первый рейс', 'arrival-time')}
        <div id="truss-last" hidden>
          {trip('last', 'Последний рейс', 'truss-last-time')}
        </div>
        <div class="field">
          <label for="arrival-point">Место складирования и время других рейсов</label>
          <input class="input" id="arrival-point" data-local-detail="Складирование и другие рейсы" maxlength="180">
          <small>Для более тяжёлой фермы в промежуточном рейсе укажите массу с оснасткой в разделе «Параметры груза и подъёма». Для подбора проверим вылеты и грузовую характеристику крана.</small>
        </div>
        <button type="button" class="btn btn--ghost" id="truss-reset">Очистить график</button>
      </details>"""


def _order_fields(doc, slug, cranes, lifts):
    def once(before, after):
        nonlocal doc
        if doc.count(before) != 1:
            raise ValueError(f"Проверьте форму города {slug}: {before[:65]}")
        doc = doc.replace(before, after)

    start = doc.rindex('<fieldset', 0, doc.index('id="f-lift-mass"'))
    end = doc.index('</fieldset>', start) + len('</fieldset>')
    old = doc[start:end]
    crane_params = old[old.index('</legend>') + len('</legend>'):-len('</fieldset>')].strip()
    crane_params = crane_params.replace('data-lift-detail=', 'data-local-detail=')
    overnight = """<div data-local-stay hidden><div class="field">
      <label for="local-overnight">Кран между сменами</label>
      <select class="input" id="local-overnight">
        <option value="">Уточнить по адресу</option>
        <option value="Остаётся на объекте">Остаётся на объекте</option>
        <option value="Уезжает после смены и возвращается">Повторный выезд</option>
      </select></div></div>"""
    if 'id="f-lift-window"' in doc:
        # Оставляем подробный расчёт со скачиванием. Классы и смены в заявке общие.
        first = doc.index('<div id="rental-plan"')
        end = doc.index('</div>', doc.index('id="f-lift-window"')) + len('</div>')
        extra = doc[doc.rindex('<div class="field"', first, end):end]
        crane_params += extra.replace('data-lift-detail=', 'data-local-detail=')
        doc = doc[:first].rstrip() + doc[end:]
    if 'id="f-crane-access"' in doc:
        field = doc.index('id="f-crane-access"')
        start = doc.rindex('<div class="field"', 0, field)
        end = doc.index('</div>', field) + len('</div>')
        crane_params += doc[start:end].replace('data-lift-detail=', 'data-local-detail=')
        doc = doc[:start].rstrip() + doc[end:]
    if slug in ('balashiha', 'pushkino'):
        field = doc.index('id="f-drive"')
        start = doc.rindex('<div class="field"', 0, field)
        end = doc.index('</div>', field) + len('</div>')
        overnight += doc[start:end].replace('data-lift-detail=', 'data-local-detail=')
        doc = doc[:start].rstrip() + doc[end:]
    if slug in ("domodedovo", "pushkino", "shchelkovo", "vidnoe", "odincovo", "dmitrov", "kotelniki", "reutov", "korolev", "sergiev-posad", "noginsk", "solnechnogorsk", "chekhov", "stupino", "kolomna", "zhukovskiy", "krasnogorsk", "lyubercy", "ramenskoe") or slug in district_sites.PLANS:
        crane_params = crane_params.replace("Рабочий вылет", "Вылет при установке")
        crane_params += west_rental.ORIGIN
    if slug == "odincovo":
        crane_params += west_rental.MOVE.replace('data-lift-detail=', 'data-local-detail=')
    crane_details = overnight + city_crane_pair.extra(slug) + f'<details><summary>Параметры груза и подъёма</summary>{crane_params}</details>'
    if slug in ("reutov", "korolev"):
        field_label = ("Когда прибудет фура и как оформить пропуск" if slug == "reutov"
                       else "Грузовой КПП, корпус и время прибытия перевозчика")
        crane_details += f"""<div class="field">
        <label for="local-receiver">{field_label}</label>
        <input class="input ym-disable-keys" id="local-receiver" maxlength="180" data-local-detail="Приём груза и въезд">
        </div>"""
    lift_details = """<label class="local-time-compare" hidden>
      <input type="checkbox" id="local-time-compare" disabled>
      <span>Сравнить короткий выезд вышки с полной сменой по этому адресу</span></label>
      <details><summary>Люлька и доступ к фасаду</summary>
      <div class="field"><label for="f-local-height">Высота рабочей точки, м</label>
      <input class="input" id="f-local-height" aria-describedby="local-lift-check" data-local-detail="Высота рабочей точки (м)" inputmode="decimal" maxlength="16"></div>
      <p id="local-lift-check" role="status" hidden></p>
      <div class="field"><label for="f-local-distance">От стоянки до фасада, м</label>
      <input class="input" id="f-local-distance" data-local-detail="От стоянки до фасада (м)" inputmode="decimal" maxlength="16"></div>
      <div class="field"><label for="f-local-people">Человек в люльке</label>
      <input class="input" id="f-local-people" data-local-detail="Человек в люльке" inputmode="numeric" maxlength="12"></div>
      <div class="field"><label for="f-local-load">Люди и инструмент вместе, кг</label>
      <input class="input" id="f-local-load" data-local-detail="Нагрузка в люльке (кг)" inputmode="decimal" maxlength="16"></div>
      <div class="field"><label for="f-local-obstacle">Что мешает подъезду</label>
      <input class="input" id="f-local-obstacle" data-local-detail="Помехи у фасада" placeholder="Козырёк, ограда, деревья" maxlength="140"></div>
    </details>"""
    once('    ' + old + '\n', '')
    mode = """<div id="local-summary" tabindex="-1">
      <span id="local-selection"></span>
      <strong id="local-subtotal"></strong>
      <a id="local-contact" href="#f-phone">Перейти к телефону и адресу</a>
    </div>
    <div class="field local-mode">
      <label for="local-mode">Какая техника нужна</label>
      <select class="input" id="local-mode">
        <option value="">Помогите выбрать</option><option value="crane">Автокран</option>
        <option value="lift">Автовышка</option><option value="both">Автокран и автовышка</option>
      </select></div>"""
    if slug == "reutov":
        crane_details = """<div class="field"><label for="roof-edge">От края крыши до центра блока, м</label>
          <input class="input" inputmode="decimal" id="roof-edge" data-local-detail="Отступ блока от края кровли (м)" maxlength="20">
          <small>Вылет от оси крана укажите в параметрах подъёма.</small></div>""" + crane_details
    if slug == "sergiev-posad":
        crane_details = """<div class="field"><label for="site-job">Порядок монтажа</label>
          <select class="input" id="site-job" data-local-detail="Порядок монтажа">
            <option value="">Нужен подбор</option>
            <option>Сразу с машины</option>
            <option>Повторный подъём с площадки хранения</option>
          </select></div>
          <div class="field"><label for="section-order">Секции и график машин</label>
          <input class="input" id="section-order" data-local-detail="Секции и график машин"
            placeholder="Три блока, третий на хранение" maxlength="200"></div>""" + crane_details
        lift_details = """<div class="field"><label for="site-ready">Когда откроют доступ к креплениям</label>
          <input class="input" id="site-ready" data-local-detail="Доступ к креплениям" maxlength="120"></div>""" + lift_details
    if slug == "noginsk":
        crane_details = """<div class="field"><label for="site-receiver">Получатель и место передачи груза</label>
          <input class="input" id="site-receiver" data-local-detail="Получатель и место передачи" maxlength="160"></div>""" + crane_details
        lift_details = """<div class="field"><label for="site-job">Доступ к воротам</label>
          <select class="input" id="site-job" data-local-detail="Доступ к воротам">
            <option value="">Уточнить по графику</option>
            <option>Оба дока в один день</option><option>Доки в разные дни</option>
          </select></div>
          <div class="field"><label for="dock-first">Первый док и часы доступа</label>
          <input class="input" id="dock-first" data-local-detail="Первый док" maxlength="120" placeholder="Ворота 4, до 11 утра"></div>
          <div class="field"><label for="dock-next">Второй док и часы доступа</label>
          <input class="input" id="dock-next" data-local-detail="Второй док" maxlength="120" placeholder="Ворота 9, завтра с 10"></div>""" + lift_details
    arrivals = {
        "krasnogorsk": ("Отступ блока от края кровли и высота парапета, м", "Когда свободен проезд во двор"),
        "lyubercy": ("Корпус, номер дока и положение фуры", "Расписание фур и свободный интервал у рампы"),
    }
    if slug == "ramenskoe":
        crane_details = _truss_plan() + crane_details
        lift_details += """
        <div class="field ym-hide-content" id="ram-graph" hidden>
          <label for="ram-plan">График обшивки</label>
          <input class="input" id="ram-plan" readonly data-local-detail="Обшивка">
          <a href="#tehnika-i-tseny">Пересчитать площадь и срок</a>
          <button type="button" class="btn btn--ghost" id="ram-remove">Убрать график</button>
        </div>"""
        lift_details = """<div class="field ym-hide-content" hidden>
          <label for="truss-lift-stay">Вышка между сменами</label>
          <select class="input" id="truss-lift-stay" data-local-detail="Вышка между сменами">
            <option value="">Уточнить по адресу</option>
            <option>Остаётся на объекте</option><option>Повторный выезд</option>
          </select>
          <small>Ночную стоянку и стоимость повторной подачи согласуем отдельно.</small>
        </div>""" + lift_details
        lift_details += """
        <div class="field">
          <a class="local-card" data-ram-lights href="/uslugi/avtovyshka-dlya-zameny-svetilnikov/#order?place=Раменское">Рассчитать вышку для фонарей по участкам</a>
          <small>Отдельная заявка на вышку. Перейдут место из списка и срок до 60 смен или запрос на часы.
          Адрес, высоты и отступы укажите заново. Автокран останется в этой форме.</small>
        </div>"""
        once('</body>', '<script src="/assets/ramenskoe.js?v=3"></script>\n</body>')
    if slug in arrivals:
        place, time = arrivals[slug]
        crane_details = f"""<div class="field"><label for="arrival-point">{place}</label>
          <input id="arrival-point" class="input" data-local-detail="{place}" maxlength="180"></div>
          <div class="field"><label for="arrival-time">{time}</label>
          <input id="arrival-time" class="input" data-local-detail="{time}" maxlength="140"></div>""" + crane_details
        if slug == "lyubercy":
            lift_details = """<div class="field"><label for="ramp-slot">Док и время между фурами</label>
              <input id="ramp-slot" class="input" data-local-detail="Док и время для вышки" maxlength="120"></div>""" + lift_details
    if slug in district_sites.FIELDS:
        machine, fields = district_sites.fields(slug)
        if machine == "crane":
            crane_details = fields + crane_details
        else:
            lift_details = fields + lift_details
    if slug == "shchelkovo":
        lift_details = LIGHTING_FIELDS + lift_details
    if slug == "domodedovo":
        crane_details = """<details class="ym-hide-content"><summary>Разгрузка у цеха и такелаж</summary>
          <div class="field"><label for="dmd-drop">Куда кран ставит груз</label>
            <input class="input" id="dmd-drop" data-local-detail="Место разгрузки краном" maxlength="150"
              placeholder="Например, перед воротами № 2"></div>
          <div class="field"><label for="dmd-entry">Въезд автокрана в цех</label>
            <select class="input" id="dmd-entry" data-local-detail="Въезд автокрана в цех">
              <option value="">Не указано</option>
              <option>Запрещён</option>
              <option>Разрешён</option>
              <option>Нужно согласовать</option>
              <option>Не требуется</option>
            </select></div>
          <div class="field"><label for="dmd-truck">Положение фуры и габариты груза</label>
            <input class="input" id="dmd-truck" data-local-detail="Положение фуры и габариты груза" maxlength="160"
              placeholder="Вдоль стены, ящик 3 × 1,5 × 2 м"></div>
          <div class="field"><label for="dmd-rigging">Кто переместит груз после разгрузки</label>
            <select class="input" id="dmd-rigging" data-local-detail="Такелаж после разгрузки">
              <option value="">Не указано</option>
              <option value="Нужна отдельная смета на работу такелажников">Запросить смету на такелаж</option>
              <option>Принимает бригада заказчика</option>
              <option>Перемещение не требуется</option>
            </select>
            <small>Такелаж в ставку автокрана не входит.</small></div>
          <div class="field"><label for="dmd-route">Конечная точка внутри цеха и размеры проёма</label>
            <input class="input" id="dmd-route" data-local-detail="Путь внутри цеха" maxlength="200"
              placeholder="До линии сборки 18 м, проём 3 × 3 м"></div>
          <small>Массу с оснасткой и вылеты укажите в параметрах груза и подъёма.</small>
        </details>""" + crane_details
    if slug == "zhukovskiy":
        crane_details = """<div class="field"><label for="zh-dock">Док и основная стоянка крана</label>
          <input class="input" id="zh-dock" data-local-detail="Док и основная стоянка" maxlength="120" placeholder="Ворота № 3, слева от фуры">
          <small>Вылеты для основной стоянки укажите в параметрах груза и подъёма.</small></div>
          <div class="field"><label for="zh-alt">Вторая стоянка и вылеты при заборе и установке, м</label>
          <input class="input" id="zh-alt" data-local-detail="Вторая стоянка и вылеты (забор, установка)" maxlength="140" placeholder="Справа от фуры, забор 8 м, установка 9 м">
          <small>Если стоянка одна, оставьте поле пустым.</small></div>""" + crane_details
    if slug == "chekhov":
        crane_details = """<div class="field"><label for="ch-arrival">Прибытие фуры к КПП</label>
          <input class="input" id="ch-arrival" data-local-detail="Прибытие фуры" maxlength="90" placeholder="Например, к 8 утра"></div>
          <div class="field"><label for="ch-ready">Когда готовы принять груз</label>
          <input class="input" id="ch-ready" data-local-detail="Готовность места разгрузки" maxlength="120" placeholder="Номер дока и время доступа"></div>
          <div class="field"><label for="ch-wait">Где согласовано ожидание</label>
          <input class="input" id="ch-wait" data-local-detail="Место ожидания" maxlength="140" placeholder="Площадка или уточнить"></div>""" + crane_details
    if slug in ("dmitrov", "solnechnogorsk"):
        crane_details = _chassis('crane', 'Кран') + crane_details
        lift_details = _chassis('lift', 'Вышка') + lift_details
    if slug == "kotelniki":
        crane_details = """<div class="field"><label for="route-job">Где нужен кран</label>
          <select class="input" id="route-job">
            <option value="">Одна площадка</option><option value="move">Один с переездом</option>
            <option value="two">Два крана</option>
          </select></div>
          <div id="route-other" hidden>
            <div class="field"><label for="route-address">Другой адрес и часы работ</label>
            <input class="input" id="route-address" data-local-detail="Другой адрес и время" maxlength="220"></div>
            <div class="field"><label for="route-data">Второй объект, груз и вылет</label>
            <input class="input" id="route-data" data-local-detail="Другой объект, условия" maxlength="220"></div>
            <div class="field" id="route-count"><label for="route-days">Смен второго крана того же класса</label>
            <select class="input" id="route-days">""" + ''.join(f'<option>{i}</option>' for i in range(1, 61)) + """
              <option value="">Уточнить</option></select></div>
            <small>Для разных классов запросите отдельную смету на второй адрес.</small>
          </div>""" + crane_details
        lift_details = """<div class="field"><label for="lift-stops">Адреса, точки и часы доступа</label>
          <textarea id="lift-stops" class="input" rows="2" maxlength="420" data-local-detail="Точки работы вышки"></textarea>
        </div>""" + lift_details
    if slug == "vidnoe":
        crane_details = """<div class="field">
          <label for="f-container">Тип контейнера</label>
          <select class="input" id="f-container" data-local-detail="Контейнер">
            <option value="">Уточнить или пропустить</option>
            <option>40 футов с грузом</option><option>40 футов пустой</option>
            <option>20 футов с грузом</option><option>20 футов пустой</option>
          </select>
        </div>
        <div class="field"><label for="f-gross">Масса брутто, т</label>
          <input class="input" id="f-gross" maxlength="16" inputmode="decimal" data-local-detail="Масса брутто (т)">
          <small>По документам на груз. Массу с оснасткой укажите отдельно, если она известна.</small>
        </div>""" + crane_details
        lift_details = """<div class="field">
          <label for="f-basket">Исполнение люльки</label>
          <select class="input" id="f-basket" data-local-detail="Люлька">
            <option value="">Уточнить</option><option>Раскладная</option><option>Стандартная</option>
          </select>
        </div>
        <div class="field"><label for="f-basket-width">Нужная ширина люльки, м</label>
          <input class="input" id="f-basket-width" inputmode="decimal" maxlength="16" data-local-detail="Ширина люльки (м)">
        </div>""" + lift_details
    if slug == "istra":
        crane_details = '''<div class="field">
          <label for="istra-crane">Какие сметы сравнить</label>
          <select class="input" id="istra-crane" data-local-detail="Варианты крана">
            <option value="">По параметрам груза</option>
            <option value="Один кран. Сравнить 25 и 32 т с основной стрелой от 31 м, если подходят обе модели. Указать длину стрелы, подачу и цену с НДС или без НДС.">25 и 32 т, стрела от 31 м</option>
            <option value="Сравнить короткий выезд и смену. Указать минимальную оплату, часы на месте, ожидание и подачу.">Короткий выезд и смена</option>
          </select>
          <small>Для сравнения укажите график, массу с оснасткой и вылет. Итоги по вариантам подтвердим отдельно.</small>
        </div>''' + crane_details
    if slug == 'odincovo':
        lift_details = west_rental.LIFT + lift_details
    inquiry = (22,) if slug == 'korolev' else ()
    if slug in {"ramenskoe", "reutov", "shchelkovo", "balashiha", "lyubercy"}:
        inquiry = INQUIRY_HEIGHTS
        lift_details = """<div class="field">
          <label for="local-lift-boom">Предпочтение по стреле автовышки</label>
          <select class="input" id="local-lift-boom" data-local-detail="Предпочтение по стреле автовышки">
            <option value="">Нужен подбор</option>
            <option>Телескопическая</option><option>Коленчатая</option><option>Комбинированная</option>
          </select></div>""" + lift_details
    controls = (mode + _machine('crane', 'Автокран', cranes, 'т', crane_details, slug in crane_clock.NOTES,
                               fixed_class=25 if slug in (packages.WITH_LOCAL | {"moskva"}) else None)
                + _machine('lift', 'Автовышка', lifts, 'м', lift_details,
                           fixed_class=28 if slug in (packages.WITH_LOCAL | {"moskva"}) else None, inquiry=inquiry) + """
    <output id="local-total" aria-live="polite"></output>
    <input id="local-quote" type="hidden" data-lift-detail="Запрос по технике">
    <p id="local-note">Подачу по адресу и условия смены уточним отдельно. Выбор класса не подтверждает, что машина подходит для работы.</p>""")
    marker = '<div class="field"><label for="f-phone">'
    if slug == 'krasnogorsk':
        pair = '<option value="pair">Сравнить 25 и 32 т</option>'
        controls = controls.replace(pair, pair + '<option value="courtyard">Сравнить 25 и 40 т</option>')
    if slug == 'odincovo':
        pair = '<option value="pair">Сравнить 25 и 32 т</option>'
        controls = controls.replace(pair, pair + '<option value="heavy">Сравнить 50 и 60 т</option>')
    if slug == 'reutov':
        pair = '<option value="pair">Сравнить 25 и 32 т</option>'
        controls = controls.replace(pair, pair + '<option value="roof">Сравнить 32 и 50 т</option>')
    if slug == 'vidnoe':
        pair = '<option value="pair">Сравнить 25 и 32 т</option>'
        controls = controls.replace(pair, pair + '<option value="container">Сравнить 40 и 50 т</option>')
        needle = '<option value="28" data-price='
        controls = controls.replace(needle, '<option value="26" data-inquiry>26 м · по запросу</option>' + needle)
    once(marker, controls + '\n    ' + marker)
    once('Техника и задача</label>', 'Что нужно сделать</label>')
    once('placeholder="Например, разгрузить фуру"', 'placeholder="Опишите задачу и условия въезда"')
    doc = moscow_districts.move_area(doc) if slug == "moskva" else move_location(doc)
    version = 6
    once('</head>', f'<link rel="stylesheet" href="/assets/local-rental.css?v={version}">\n</head>')
    if slug == "moskva":
        once('<a href="#rayony-moskvy" class="msk-back">', '<small id="local-transfer" role="status"></small>'
             '<a href="#rayony-moskvy" class="msk-back">')
        once('</head>', '<link rel="stylesheet" href="/assets/moscow-districts.css?v=1">\n</head>')
        once('</body>', '<script src="/assets/moscow-districts.js?v=1"></script>\n</body>')
    else:
        once('/assets/app.js?v=18', '/assets/app.js?v=21')
    if slug == 'shchelkovo':
        once('От стоянки до фасада, м</label>', 'От стоянки до опоры или фасада, м</label>')
        once('data-local-detail="От стоянки до фасада (м)"', 'data-local-detail="От стоянки до опоры или фасада (м)"')
        once('Люди и инструмент вместе, кг</label>', 'Люди, инструмент и материалы вместе, кг</label>')
        once('data-local-detail="Помехи у фасада"', 'data-local-detail="Помехи на подъезде"')
    rental_version = 25 if slug in packages.REGIONAL else 23 if slug == "krasnogorsk" else 22 if slug in (packages.WITH_LOCAL | {"moskva"}) else 20
    once('</body>', f'<script src="/assets/local-rental.js?v={rental_version}"></script>\n</body>')
    return doc
