"""Две рампы в Подольске. Расчёт времени и перенос графика в запрос автовышки."""
from html import escape

import confirmed_shifts as shifts
from mo_locations import AREAS, rub


TOWNS = next((town, *aliases) for rows in AREAS.values()
             for code, _, town, _, aliases in rows if code == "46760000")


def _field(key, title, clock=False):
    attrs = 'type="time"' if clock else 'type="text" inputmode="numeric"'
    return f"""<div class="field" style="min-width:0">
<label for="pg-{key}">{title}</label>
<input id="pg-{key}" {attrs} class="input ym-disable-keys" autocomplete="off"
 style="min-width:0;width:100%" aria-describedby="pg-help">
</div>"""


def section():
    towns = ''.join(f'<option>{escape(town)}</option>' for town in TOWNS)
    return f"""
<h2 id="okna-ramp">Две рампы за день — ждать вторую или заказать две подачи?</h2>
<p>Допустим, в Климовске первую рампу освободят в 08:00, вторую — в 14:00.
Если на обслуживание первых ворот уйдёт 120 минут, на перестановку вышки ещё 30,
вышка будет ждать с 10:30 до 14:00. При 90 минутах работы на второй рампе
бригада закончит в 15:30. Из 8 часов останется полчаса.</p>
<div id="pg-calc" class="price-terms ym-hide-content" hidden>
<div class="field">
<label for="pg-town">Где находится склад</label>
<select id="pg-town" class="input ym-disable-keys" autocomplete="off">{towns}<option value="">Другое место в заявке</option></select>
</div>
<p id="pg-help">Расчёт для одного дня. Укажите время начала работ на первой рампе и момент,
с которого доступна вторая. Включите в длительность работ установку и сворачивание вышки у каждой рампы.
Перестановку между ними посчитайте отдельно. Если переезд не нужен, введите 0.</p>
<div class="price-terms__cols" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:12px">
{_field('start-a', 'Начало на первой рампе', clock=True)}
{_field('work-a', 'Работы на первой рампе, мин')}
{_field('start-b', 'Вторая рампа доступна с', clock=True)}
{_field('work-b', 'Работы на второй рампе, мин')}
{_field('move', 'Переезд между рампами, мин')}
</div>
<p id="pg-result" role="status" aria-atomic="true"></p>
<div style="display:flex;flex-wrap:wrap;gap:8px">
<button type="button" class="btn btn--primary" id="pg-apply" style="white-space:normal" disabled>Перенести график в заявку</button>
<button type="button" class="btn btn--ghost" id="pg-clear">Очистить расчёт</button>
</div>
</div>
<p>Для автовышки 28 м смена 8 часов стоит {rub(shifts.PRICES[shifts.LIFT])} с оператором и топливом, без подачи.
Два коротких выезда не обязательно равны двум полным сменам. <a href="#order">Запросите две сметы</a>.
Для одного выезда уточните оплату ожидания и продления, для двух — минимальное время заказа
и стоимость каждой подачи. Укажите, до какого часа можно занимать каждую рампу.</p>"""


def enhance(doc):
    if 'id="f-podolsk-gates"' in doc:
        return doc
    marker = '<div class="platform-plan">'
    place = 'id="f-platform-place"'
    if doc.count(marker) != 1 or doc.count(place) != 1 or doc.count('</body>') != 1:
        raise ValueError("Проверьте форму заявки на автовышку в Подольске")
    position = doc.index(place)
    if ' value=' not in doc[doc.rindex('<', 0, position):doc.index('>', position)]:
        doc = doc.replace(place, place + ' value="Подольск"')
    doc = doc.replace('placeholder="Например, Одинцово"', 'placeholder="Например, Климовск"')
    doc = doc.replace(marker, """<div id="pg-in-order" class="ym-hide-content" hidden>
<div class="field">
<label for="f-podolsk-gates">График работы на двух рампах</label>
<textarea id="f-podolsk-gates" class="input ym-disable-keys" rows="7" readonly data-lift-detail="График на двух рампах"></textarea>
</div>
<p><a href="#okna-ramp">Изменить расчёт</a></p>
<button type="button" class="btn btn--ghost" id="pg-remove">Убрать график</button>
</div>""" + marker)
    return doc.replace('</body>', '<script src="/assets/podolsk-gates.js?v=1"></script>\n</body>')
