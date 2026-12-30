"""Заказ вышки в Щёлково для нескольких групп опор освещения."""
import local_dispatch
import local_rental


FILE = "geo/shchelkovo/index.html"

LIGHTS = """<h3 id="fonari-22">Как заказать автовышку на несколько часов для замены светильников в Щёлково</h3>
<p>Допустим, к четырём ближним опорам есть доступ с 09:00 до 12:00, а к двум дальним — с 14:00 до 16:00.
На работы отведено пять часов, но от первого заезда до окончания работ пройдёт семь.
Попросите включить в смету переезд и два часа между участками. Если вышка уедет с объекта, уточните цену повторной подачи.</p>
<p>Если в задании указана <a href="/avtovyshki/22-metra/">автовышка 22 м</a>, укажите расстояние до каждой группы опор.
Диспетчер проверит по диаграмме конкретной машины, хватит ли вылета на нужной высоте с учётом нагрузки в люльке.</p>
<p><a href="#order" data-local-mode="lift" data-class="22" data-term="short">Запросить автовышку 22 м на несколько часов</a>.
Внесите оба интервала в поле «Доступ к опорам». Чтобы получить и цену полной смены, отметьте сравнение в заявке.
Стоимость и наличие уточним на выбранную дату.</p>"""

ACCESS = """<div class="field">
  <label for="sh-access">Доступ к опорам</label>
  <textarea class="input ym-disable-keys" id="sh-access" rows="3" maxlength="320"
    data-local-detail="Доступ к опорам"
    placeholder="Например, 4 опоры у въезда с 09:00 до 12:00, 2 за газоном с 14:00 до 16:00"></textarea>
  <small>Для каждой группы укажите высоту светильников и расстояние от места стоянки. Сообщите, может ли машина остаться между работами.</small>
</div>"""


def apply(rel_path, doc):
    if rel_path != FILE:
        return doc
    insert = local_dispatch.insert
    doc = insert(doc, '<h3 id="fonari-na-allee">', local_rental.extra_lift_choices("shchelkovo"))
    doc = insert(doc, '<h3>Светильники над зоной разгрузки</h3>', LIGHTS)
    doc = insert(doc, '<label class="local-time-compare" hidden>', ACCESS)
    return insert(doc, '  <form class="form" id="orderForm"', '  ' + local_dispatch.FORM + "\n")
