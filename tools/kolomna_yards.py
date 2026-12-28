"""Маршрут автовышки по дворам Коломны."""


def _yard(number):
    def field(key, label, sample, length=90, numeric=False, required=False):
        attrs = ' inputmode="decimal"' if numeric else ''
        if required:
            attrs += ' required'
        return f"""<label>{label}
<input class="input ym-disable-keys" id="ky-{number}-{key}" autocomplete="off"
 maxlength="{length}" placeholder="{sample}"{attrs}></label>"""

    return f"""<fieldset id="ky-{number}">
<legend>Двор {number}</legend>
{field('address', 'Адрес или ориентир *', 'Улица, дом, сторона двора', 120, required=True)}
{field('job', 'Задача *', 'Например, осмотр балконов', 120, required=True)}
{field('height', 'Высота точки, м', 'Например, 18', 8, True)}
{field('distance', 'От стоянки до точки по горизонтали, м', 'Например, 6', 8, True)}
{field('access', 'Въезд и место стоянки', 'Арка, шлагбаум, машины у дома', 120)}
{field('time', 'Дата и часы доступа', 'Например, 15 мая с 9 до 12')}
{field('hours', 'Время на работу, ч', 'Например, 1,5', 8, True)}
</fieldset>"""


def section(cranes, lifts):
    options = ''.join(f'<option value="{height}">{height} м</option>' for height in lifts)
    return f"""
<h2 id="dvory">Как заказать автовышку на несколько дворов в Коломне</h2>
<p><a href="https://kolomnagrad.ru/presscentr/news/jkh_news/416-kommunalnye-sluzhby-vyrubayut-avariynye-derevya.html">Администрация Коломны</a>
сообщала, что при удалении аварийных деревьев автовышка за день побывала по трём адресам.
Ещё одна городская задача — <a href="https://kolomnagrad.ru/presscentr/news/jkh_news/20533-departament-gorodskogo-hozjajstva-vedet-planovyj-remont-balkonov.html">ремонт балконов</a>.</p>
<p id="dvory-18">Для каждого двора укажите, к какой точке нужен доступ и где может встать машина.
Если ворота открыты три часа, а на осмотр нужно полчаса, укажите оба интервала отдельно.
Возможность объехать все дворы за смену зависит от переездов и времени на установку вышки.</p>
<div id="ky-panel" class="ym-hide-content" hidden>
<div class="ky-options">
<label>Сколько дворов
<select id="ky-count" class="input"><option>1</option><option>2</option><option>3</option></select></label>
<label>Техника для заявки
<select id="ky-mode" class="input"><option value="lift">Автовышка</option>
<option value="both">Автовышка и автокран</option></select></label>
<label>Желаемый класс вышки
<select id="ky-preference" class="input"><option value="">Нужен подбор</option>{options}</select></label>
</div>
<p>Желаемый класс передадим диспетчеру для проверки. Высоту точки работы укажите отдельно для каждого двора.
Звёздочкой отмечены обязательные поля. Неизвестные параметры оставьте пустыми.
Если нужен и кран, уточните его адрес и задачу отдельно в общей заявке.</p>
<div class="ky-yards">{''.join(_yard(i) for i in range(1, 4))}</div>
<p id="ky-hint" role="status"></p>
<button id="ky-apply" type="button" class="btn btn--primary" disabled>Добавить дворы в заявку</button>
<small>Добавление дворов сбросит класс и число смен в общем расчёте вышки.
Для маршрута стоимость рассчитывается отдельно с учётом подачи и переездов.</small>
</div>"""
