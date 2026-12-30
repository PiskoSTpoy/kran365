"""Аренда автовышки в Долгопрудном, расчёт доступа к освещению."""
import re
import confirmed_shifts as shifts
import lift_terms
from mo_locations import rub

URL = '/geo/dolgoprudny/avtovyshki/'
FILE = URL[1:] + 'index.html'
RATE = shifts.PRICES[shifts.LIFT]
H1 = 'Аренда автовышки в Долгопрудном'
TITLE = f'{H1} — 28 м за {rub(RATE)} на 8 часов'
DESC = ('Автовышки 18, 22, 28 и 32 м с оператором в Долгопрудном. '
        'Рассчитайте время на замену светильников и запросите цены за короткий выезд и за смену с подачей.')
LEAD = (f'Автовышка 28 м стоит {rub(RATE)} за 8 часов с оператором и топливом. '
        'Подачу по Долгопрудному рассчитываем отдельно до места въезда. '
        'Для короткой работы в Хлебниково или Шереметьевском укажите часы доступа. '
        'КРАН365 уточнит минимальную оплату и наличие машины на вашу дату.')
FAQ = [
    ('Можно ли арендовать вышку на два часа в Хлебниково?',
     'Запросить такой выезд можно. Сначала согласуем, какая машина нужна, время въезда и выезда и минимальную оплату. '
     'Два часа доступа не гарантируют расчёт за два часа. Попросите две суммы с подачей до одних ворот — за короткий выезд и за смену.'),
    ('Входит ли замена светильников в ставку за вышку?',
     'В ставку на 8 часов для вышки 28 м входят оператор и топливо. Работу электриков и материалы в неё не включаем. '
     'Если своей бригады нет, отметьте в заявке «Нужны мастера». Возможность и стоимость уточним отдельно.'),
    ('Что указать для въезда со стороны Нового шоссе?',
     'Укажите адрес, ориентир у нужных ворот, время допуска и крайний срок выезда. '
     'Уточните у принимающей стороны, когда нужны данные машины и кто согласует место для опор.'),
]


def field(name, title, maximum, minimum=0):
    return (f'<div class="field"><label for="dp-{name}">{title}</label>'
            f'<input class="input ym-disable-keys" type="number" step="1" min="{minimum}" max="{maximum}" '
            f'inputmode="numeric" id="dp-{name}" required></div>')


def prose(rates, updated):
    return f"""
<h2 id="ceny">Сколько стоит автовышка с оператором в Долгопрудном</h2>
<div class="ptable-wrap"><table class="ptable"><caption>Стоимость одной смены без подачи</caption>
<thead><tr><th scope="col">Вышка</th><th scope="col">Смена</th><th scope="col">Что проверить до заказа</th></tr></thead>
<tbody>
<tr><th scope="row"><a href="/avtovyshki/18-metrov/#order?place=Долгопрудный">18 м</a></th>
<td>от {rub(rates[18])}</td><td>Для фонарей во дворе — проезд и расстояние от стоянки до опоры.</td></tr>
<tr><th scope="row"><a href="/avtovyshki/22-metra/#proezd-22?place=Долгопрудный">22 м</a></th>
<td>По запросу</td><td>Для вывески над козырьком — вылет, нагрузку в люльке и размеры ворот.</td></tr>
<tr><th scope="row"><a href="/avtovyshki/28-metrov/#order?place=Долгопрудный">28 м</a></th>
<td><strong>{rub(RATE)} за 8 ч</strong></td><td>Для освещения склада — высоту крайних точек и число стоянок.</td></tr>
<tr><th scope="row"><a href="/avtovyshki/32-metrov/#order?place=Долгопрудный">32 м</a></th>
<td>от {rub(rates[32])}</td><td>Для монтажа в Шереметьевском — покрытие двора и доступ для опор. Полный привод по отдельному расчёту.</td></tr>
</tbody></table></div>
<p>Для 18 и 32 м указаны ориентиры из <a href="/pricing.md">прайса от {updated} года</a>. Ставку и длительность смены уточним при подборе. Высота в таблице обозначает класс вышки. Возможность достать до светильника проверим по диаграмме машины с учётом вылета и нагрузки.</p>
<h2 id="dva-chasa">Сколько светильников можно заменить за два часа в Хлебниково</h2>
<p>Пример для проходной с въездом в 08:00 и выездом до 10:00. Из 120 минут вычитаем 30 на въезд и подготовку, 20 на сборы и выезд, ещё 10 на перестановку. На работу остаётся 60 минут. Если у бригады уходит 15 минут на светильник, она успеет заменить четыре. Для шести потребуется ещё 30 минут.</p>
<p>Введите свой график на один день. Кнопка перенесёт его в форму для сравнения короткого выезда и смены. Укажите суммарное время всех перестановок, в том числе между рядами освещения. Если машина останется на одном месте, укажите ноль. Продолжительность работ оценивает ваша бригада.</p>
<div id="dp-plan" class="price-terms ym-hide-content" hidden>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:12px">
<div class="field"><label for="dp-start">Въезд</label><input id="dp-start" type="time" class="input ym-disable-keys" required></div>
<div class="field"><label for="dp-end">Освободить проезд до</label><input id="dp-end" type="time" class="input ym-disable-keys" required></div>
{field('setup','Въезд и подготовка, мин',1439)}
{field('exit','Сборы и выезд, мин',1439)}
{field('moves','Все перестановки, мин',1439)}
{field('unit','На один светильник, мин',1439,1)}
{field('count','Сколько светильников нужно заменить',999,1)}
</div>
<p><button class="btn btn--ghost" type="button" id="dp-example" style="white-space:normal;max-width:100%;height:auto;padding:12px">Подставить пример на 6 светильников</button></p>
<p role="status" id="dp-result"></p>
<button class="btn btn--primary" type="button" id="dp-apply" style="white-space:normal;height:auto;max-width:100%;padding:12px" disabled>Перенести график в заявку</button>
</div>
<h2 id="podacha">Сколько нужно заплатить за короткий выезд</h2>
<p>Для <a href="/avtovyshki/na-chas/">аренды на несколько часов</a> запросите минимальный оплачиваемый срок и итог за выезд. Делить {rub(RATE)} на восемь и умножать на два нельзя. Если подача и остальные расходы одинаковы, сравнивайте стоимость короткой работы с ценой полной смены той же машины. При разных условиях сравните обе суммы с дорогой и ожиданием.</p>
<p>Если нужно вернуться на объект, уточните цену второго выезда. Например, ради двух оставшихся светильников иногда можно продлить допуск на полчаса. Согласуйте это с площадкой и узнайте у диспетчера доплату до заказа.</p>
<h2 id="novoe-shosse">Как указать точку подачи на Новом шоссе</h2>
<p>В Долгопрудном по адресу Новое шоссе, 34А находится <a href="https://3plmo.ru/">склад 3PLmo</a>. Для работ у ворот уточните у ответственного за объект, можно ли освободить нужную рампу и когда её нужно вернуть под разгрузку. Часы связи со складом и допуск спецтехники согласуются отдельно.</p>
<p>Для <a href="/uslugi/avtovyshka-dlya-zameny-svetilnikov/">замены освещения</a> приложите фото ряда целиком, отметьте крайние светильники и расстояние между ними. Если оборудование сначала доставят фурой, <a href="/geo/dolgoprudny/#kran">рассчитайте отдельно автокран 25 т для разгрузки</a>.</p>
"""


def enhance(doc):
    doc = lift_terms.controls(doc, False)
    marker = '<div class="platform-plan">'
    place = 'id="f-platform-place"'
    assert doc.count(marker) == doc.count(place) == 1
    doc = doc.replace(place, place + ' value="Долгопрудный"')
    doc = doc.replace(marker, '''<div id="dp-request" class="ym-hide-content" hidden>
<p id="dp-summary"></p>
<input type="hidden" id="dp-detail" data-lift-detail="Замена светильников">
<button class="btn btn--ghost" type="button" id="dp-clear">Убрать график</button>
</div>''' + marker)
    doc = re.sub(r'/assets/platform-quote\.js\?v=\d+', '/assets/platform-quote.js?v=22', doc)
    return doc.replace('</body>', '<script src="/assets/dolgoprudny-lifts.js?v=1"></script>\n</body>')
