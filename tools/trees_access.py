"""Заявка на вышку для бригады заказчика на одной или двух стоянках."""
from tree_platform import SLUG


FILE = f"blog/{SLUG}/index.html"
GRID = "display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,155px),1fr));gap:12px"
BUTTON = "white-space:normal;max-width:100%;height:auto"


def _field(key, title, attrs):
    return (f'<div class="field" style="min-width:0"><label for="tree-{key}">{title}</label>'
            f'<input class="input ym-disable-keys" id="tree-{key}" {attrs}></div>')


def _stop(i):
    return (
        f'<p><b>Стоянка {i}</b></p><div style="{GRID}">'
        + _field(f"height-{i}", "Высота ветвей, м", 'type="text" inputmode="decimal" maxlength="8"')
        + _field(f"reach-{i}", "Боковой вылет, м", 'type="text" inputmode="decimal" maxlength="8"')
        + _field(f"min-{i}", "Время на месте, мин", 'type="number" inputmode="numeric" min="1" max="1440" step="1"')
        + '</div>'
    )


def _planner():
    return f"""
<h2 id="stoyanki-derevya" style="scroll-margin-top:96px">Сколько времени займёт работа с одной или двух стоянок</h2>
<p>Например, на деревья вдоль дороги бригаде нужны 4 часа, у второго въезда ещё 3 часа. С перестановкой вышки за 30 минут получится 7 часов 30 минут. Если второй въезд откроют на час позже, на площадке пройдёт уже 8 часов 30 минут.</p>
<div id="tree-calc" class="ym-hide-content" hidden>
<p>Укажите время в целых минутах для одного выезда. Включите установку и сворачивание опор на каждой стоянке, а в переезд добавьте ожидание доступа. Вылет измеряют по горизонтали от оси поворота до ветвей. Неизвестные размеры и вес можно пропустить.</p>
<div style="{GRID}">
<div class="field" style="min-width:0"><label for="tree-count">Сколько стоянок</label>
<select class="input" id="tree-count"><option value="1">Одна</option><option value="2">Две</option></select></div>
{_field('load', 'Люди и инструмент, кг', 'type="text" inputmode="decimal" maxlength="8"')}
</div>
{_stop(1)}
<div id="tree-second" hidden>
{_stop(2)}
<div style="margin-top:12px">{_field('move', 'Переезд и ожидание, мин', 'type="number" inputmode="numeric" min="0" max="1440" step="1"')}</div>
</div>
<p><output id="tree-result" for="tree-count tree-min-1 tree-min-2 tree-move" aria-live="polite"></output></p>
{_field('address', 'Адрес и въезд на участок', 'type="text" autocomplete="off" maxlength="220"')}
{_field('when', 'Дата и время доступа', 'type="text" autocomplete="off" maxlength="100"')}
<p><button class="btn btn--primary" type="button" id="tree-apply" style="{BUTTON}" disabled>Сформировать текст для диспетчера</button></p>
<p id="tree-status" role="status"></p>
<p>Проверьте текст в форме, укажите телефон и нажмите «Скопировать заявку». Вставьте её в чат и добавьте фотографии участка. Отправляете сообщение вы сами.</p>
</div>
<p>Сравниваем только время на участке. Минимальную оплату, подачу и доплаты уточните в смете. Возможность работы проверяют по диаграмме конкретной вышки с учётом нагрузки в люльке. Для грунтового подъезда <a href="/avtovyshki/vezdehod/#smeta-vezdehod">сравните сметы на автовышку-вездеход</a>.</p>
"""


def apply(rel_path, doc):
    if rel_path != FILE or 'id="stoyanki-derevya"' in doc:
        return doc
    example = '<h2 id="kak-zakazat-avtovyshku-pod-svoyo-derevo">'
    item = '<li><a href="#kak-zakazat-avtovyshku-pod-svoyo-derevo">'
    price = '<p>Если бригаде нужна вышка на несколько часов, '
    comment = '<div class="field" style="margin-top:12px"><label for="f-comment">'
    saved = f"""<div id="tree-applied" class="ym-hide-content" hidden>
<label for="f-tree-plan">Текст для диспетчера</label>
<textarea id="f-tree-plan" class="input ym-disable-keys" data-lift-detail="Автовышка для деревьев" readonly rows="7" style="height:auto"></textarea>
<a href="#stoyanki-derevya">Изменить расчёт</a>
<button class="btn btn--ghost" type="button" id="tree-remove" style="{BUTTON}">Убрать расчёт</button>
</div>"""
    for marker, prefix in (
        (example, _planner()),
        (item, '<li><a href="#stoyanki-derevya">Расчёт времени по стоянкам</a></li>'),
        (price, '<p><a href="#stoyanki-derevya">Посчитать время работы и переезда между деревьями</a></p>'),
        (comment, saved),
        ('</body>', '<script src="/assets/trees-access.js?v=1"></script>\n'),
    ):
        if doc.count(marker) != 1:
            raise ValueError(f"Проверьте место расчёта для деревьев в {rel_path}: {marker}")
        doc = doc.replace(marker, prefix + marker, 1)
    return doc
