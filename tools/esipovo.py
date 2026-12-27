"""Две независимые точки подачи в индустриальном парке Есипово."""


def _entry(key, label, point, slot):
    return f"""<fieldset id="es-{key}">
<legend>{label}</legend>
<label>Очередь парка
<select class="input" id="es-{key}-park">
<option value="">Выберите очередь</option>
<option value="1">Есипово 1</option><option value="4">Есипово 4</option>
<option value="other">Другая или уточнить</option>
</select></label>
<label>КПП или въезд
<input id="es-{key}-gate" class="input ym-disable-keys" maxlength="70" autocomplete="off" placeholder="По схеме получателя"></label>
<label>{point}
<input id="es-{key}-point" class="input ym-disable-keys" maxlength="140" autocomplete="off" placeholder="Корпус, блок, ориентиры"></label>
<label>Дата и время доступа
<input id="es-{key}-time" class="input ym-disable-keys" maxlength="90" autocomplete="off" placeholder="{slot}"></label>
</fieldset>"""


def section(cranes, lifts):
    return f"""
<h2 id="esipovo">К какому КПП подать автокран и автовышку в Есипово</h2>
<p>В Солнечногорском округе у разных очередей парка INDUSTRIAL CITY своя схема въезда.
В <a href="https://icpark.ru/parks/esipovo-1">«Есипово 1»</a> застройщик указывает один пропускной пункт,
10 доковых ворот на отметке +1,2 м и 12 ворот на уровне земли.
В <a href="https://icpark.ru/parks/esipovo-4">«Есипово 4»</a> два пропускных пункта.
Доковых ворот там 32, на уровне земли — 13.</p>
<p>Если кран разгружает оборудование у дока, а вышка нужна у вывески над входом,
отметьте на схеме обе точки. Уточните у получателя, через какой КПП заезжает каждая машина
и когда свободен проезд. Укажите номер ворот и уровень приёмки груза.
Для вышки нужны высота вывески и расстояние до фасада.</p>
<div id="es-entry" class="ym-hide-content" hidden>
<div class="es-columns">
{_entry("crane", "Автокран", "Ворота и уровень разгрузки", "Например, 12 мая с 8 до 10")}
{_entry("lift", "Автовышка", "Сторона фасада и точка работ", "Например, 13 мая с 11 до 15")}
</div>
<p id="es-hint" role="status">Выберите очередь для каждой машины. Если номер неизвестен, выберите «Другая или уточнить».</p>
<button type="button" id="es-apply" class="btn btn--primary" disabled>Добавить оба въезда в заявку</button>
<small>В заявке укажите фактический адрес объекта в Солнечногорском округе. Часы доступа и число оплачиваемых смен согласуем отдельно.</small>
</div>"""
