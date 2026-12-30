"""Автовышка в Талдомском округе. График на двух адресах и общая форма заказа."""
from html import escape

import confirmed_shifts as shifts
from mo_locations import AREAS, rub


URL = "/geo/taldom/"
FILE = "geo/taldom/index.html"
H1 = "Аренда автовышки в Талдоме и Талдомском округе"
TITLE = "Аренда автовышки в Талдоме, Вербилках и Запрудне | КРАН365"
DESC = (f"Автовышка 28 м в Талдоме — {rub(shifts.PRICES[shifts.LIFT])} за 8 часов с оператором и топливом без подачи. "
        "Рассчитайте, хватит ли смены на два адреса с переездом.")
TOWNS = next((town, *aliases) for rows in AREAS.values()
             for code, _, town, _, aliases in rows if code == "46778000")
SOURCE = "https://mosreg.ru/download/document/1365888#page=179"


def lead(rates):
    return (f"В КРАН365 аренда автовышки 28 м в Талдоме стоит {rub(rates[28])} за 8 часов с оператором и топливом. "
            "Подача оплачивается отдельно. Если бригада работает по двум адресам, "
            "проверьте, сколько времени останется на монтаж после переезда и перестановок.")


def faqs():
    rate = shifts.PRICES[shifts.LIFT]
    return [
        ("Сколько стоит выезд автовышки в Вербилки и Запрудню за один день?",
         f"Если для обоих адресов подходит вышка 28 м и вы укладываетесь в одну смену, аренда в КРАН365 стоит {rub(rate)} за 8 часов с оператором и топливом. "
         f"При двух полных сменах аренда стоит {rub(2 * rate)}. Подачу, порядок оплаты переезда и возможную переработку согласуем по маршруту."),
        ("Можно ли заказать автовышку только в Запрудню или Вербилки?",
         "Да. Выберите посёлок в качестве первого адреса. В заявке укажите улицу, номер дома, "
         "въезд, дату и часы доступа. Расчёт на два адреса можно пропустить. "
         "Свободную машину и стоимость подачи уточняют на нужную дату."),
        ("Как запросить цену на несколько часов в Талдоме?",
         "В заявке отметьте «Нужно на несколько часов». Сообщите время от въезда до освобождения "
         "площадки. Попросите отдельно указать минимальный заказ и стоимость подачи по адресу."),
        ("Что делать, если второй объект доступен только на следующий день?",
         "Укажите даты и часы для каждого адреса. Попросите сравнить две подачи с вариантом, "
         "при котором машина остаётся между сменами на согласованной стоянке. "
         "Уточните цену переезда между объектами и условия ожидания."),
    ]


def _minutes(key, title):
    return f"""<div class="field">
<label for="td-{key}">{title}, мин</label>
<input id="td-{key}" type="text" class="input ym-disable-keys" autocomplete="off"
 inputmode="numeric" style="min-width:0" aria-describedby="td-help">
</div>"""


def prose(rates, date):
    price = shifts.PRICES[shifts.LIFT]
    if rates.get(28) != price:
        raise ValueError("Нужна подтверждённая цена автовышки 28 м за 8 часов")
    first = ''.join(f'<option>{escape(t)}</option>' for t in TOWNS)
    second = ''.join(f'<option{" selected" if t == "Вербилки" else ""}>{escape(t)}</option>' for t in TOWNS)
    return f"""
<h2 id="vyezd">Куда подать автовышку в Талдомском округе</h2>
<p>Для выезда в Талдом, Темпы или посёлок Северный укажите населённый пункт и рабочий въезд.
Если магазин находится в <a href="{SOURCE}" target="_blank" rel="noopener noreferrer">Вербилках или Запрудне</a>,
напишите в заявке название посёлка и адрес магазина. Приложите к сообщению фото фасада со стороны стоянки.</p>
<div id="td-picker" class="field ym-hide-content" hidden>
<label for="td-first">Населённый пункт первого адреса</label>
<select id="td-first" class="input ym-disable-keys" autocomplete="off">{first}<option value="">Другой пункт в заявке</option></select>
</div>
<p>Для одного адреса <a href="#order">укажите место работы и запросите подачу</a>.
Для двух точек заполните расчёт ниже.</p>

<h2 id="marshrut">Хватит ли одной смены на два адреса</h2>
<p>Допустим, утром бригада меняет вывеску в Вербилках, а после обеда обслуживает светильники
в Запрудне. Уточните, когда разрешат занять вторую площадку. Если после переезда придётся
ждать, добавьте это время к установке машины и перестановкам.</p>
<p>Из 480 минут смены вычтите переезд между объектами, установку, перестановки и ожидание.
Сравните остаток с суммой времени работы бригады на двух адресах. Время переезда укажите
по своему маршруту. Уточните у диспетчера, как переезд будет учтён в смете.</p>
<div id="td-calc" class="price-terms ym-hide-content" data-rate="{price}" hidden>
<div class="field">
<label for="td-second">Населённый пункт второго адреса</label>
<select id="td-second" class="input ym-disable-keys" autocomplete="off">{second}</select>
</div>
<div class="field" style="margin-top:10px">
<label for="td-address">Второй адрес, въезд и часы доступа (необязательно)</label>
<input type="text" class="input ym-disable-keys" id="td-address" maxlength="180" autocomplete="off">
</div>
<p id="td-help">Время работы укажите без переезда и ожидания. Если дополнительное время не нужно, поставьте 0.</p>
<div class="price-terms__cols" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:12px">
{_minutes("work-a", "Работы по первому адресу")}
{_minutes("work-b", "Работы по второму адресу")}
{_minutes("travel", "Переезд между адресами")}
{_minutes("setup", "Установка, перестановки и ожидание на двух объектах")}
</div>
<p id="td-result" role="status" aria-atomic="true"></p>
<div style="display:flex;flex-wrap:wrap;gap:8px">
<button type="button" class="btn btn--primary" id="td-apply" style="white-space:normal" disabled>Перенести маршрут в заявку</button>
<button type="button" class="btn btn--ghost" id="td-clear">Очистить расчёт</button>
</div>
<p class="price-terms__note">В заявке укажите первый адрес и дату. Перенос маршрута не меняет выбранную высоту и число смен.</p>
</div>

<h2 id="ceny">Сколько стоит автовышка в Талдоме на одну и две смены</h2>
<p>По <a href="/kran365-avtovyshki.csv">прайсу КРАН365 от {escape(shifts.DATE_RU)}</a>
для <a href="/avtovyshki/28-metrov/">автовышки 28 м</a> работа за одну смену 8 часов
стоит <strong>{rub(price)}</strong>, за две полные смены — <strong>{rub(2 * price)}</strong>.
Включены оператор и топливо. Подачу по каждому адресу, переезд и возможные доплаты уточняйте отдельно.</p>
<p>Если бригаде достаточно нескольких часов на втором объекте, сравните продление первой смены
и <a href="/avtovyshki/na-chas/">короткий выезд с отдельной подачей</a>. Чтобы сопоставить предложения,
укажите для обеих точек высоту работы, расстояние от стоянки до фасада и общий вес людей с инструментом.
<a href="/avtovyshki/moskovskaya-oblast/#podacha">Как посчитать подачу по Московской области</a>.</p>"""


def enhance(doc):
    if 'id="f-taldom-route"' in doc:
        return doc
    marker = '<div class="platform-plan">'
    if doc.count(marker) != 1 or doc.count('id="f-platform-place"') != 1:
        raise ValueError("Проверьте форму заявки на вышку в Талдоме")
    doc = doc.replace('id="f-platform-place"', 'id="f-platform-place" value="Талдом"')
    doc = doc.replace('placeholder="Например, Одинцово"', 'placeholder="Например, Вербилки"')
    doc = doc.replace(marker, """<div id="td-in-order" class="ym-hide-content" hidden>
<div class="field">
<label for="f-taldom-route">Маршрут по двум адресам</label>
<textarea id="f-taldom-route" class="input ym-disable-keys" rows="6" readonly data-lift-detail="Маршрут вышки"></textarea>
</div>
<p><a href="#marshrut">Изменить расчёт</a></p>
<button type="button" class="btn btn--ghost" id="td-remove">Убрать маршрут</button>
</div>""" + marker)
    return doc.replace('</body>', '<script src="/assets/taldom.js?v=1"></script>\n</body>')
