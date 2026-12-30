"""Две смены в Мытищах. Стоянка на объекте или повторная подача."""
import confirmed_shifts as shifts
from mo_locations import rub

FILE = "geo/mytishchi/index.html"


def _amount(key, label):
    return f"""<div class="field" style="margin-top:8px">
<label for="my-{key}">{label}, ₽</label>
<input id="my-{key}" class="input ym-disable-keys" type="text" inputmode="numeric"
 autocomplete="off" aria-describedby="my-help" style="min-width:0"></div>"""


def _panel():
    crane, lift = (shifts.PRICES[path] * 2 for path in (shifts.CRANE, shifts.LIFT))
    return f"""<h2 id="podacha-mytishchi">Две смены в Мытищах — оставить машину на ночь или заказать повторную подачу</h2>
<p>За два дня по 8 часов дорожный автокран 25 т стоит <strong>{rub(crane)}</strong>, автовышка 28 м — <strong>{rub(lift)}</strong>. Оператор и топливо входят в ставку. Разницу между вариантами определяют подача, возврат, ночная стоянка и платные участки маршрута.</p>
<p>Попросите две сметы до одних и тех же ворот. Если машина остаётся, сложите дорогу на объект в первый день и возврат после второй смены. Если она уезжает каждый вечер, возьмите общую стоимость двух выездов туда и обратно. Для маршрута по Мытищинской хорде уточните у исполнителя сумму за все проезды в каждом варианте.</p>
<div class="price-terms ym-hide-content" id="my-calc" hidden>
<div class="field"><label for="my-kind">Техника на две смены</label>
<select id="my-kind" class="input">
<option value="crane" data-class="25" data-base="{crane}">Дорожный автокран 25 т</option>
<option value="lift" data-class="28" data-base="{lift}">Автовышка 28 м</option>
</select></div>
<p id="my-help">Введите все пять сумм в целых рублях от 0 до 9 999 999. Если расход уже включён в другую строку или его нет, укажите 0. Например, если подача включает проезд по хорде, в поле хорды поставьте 0. Если сумма неизвестна, уточните её перед сравнением. При смене техники расходы очищаются.</p>
<div class="price-terms__cols" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,225px),1fr));gap:12px">
<fieldset style="margin:0;padding:10px;min-width:0;border:1px solid var(--line);border-radius:12px">
<legend><strong>Со стоянкой</strong></legend>
{_amount("single", "Одна подача и возврат")}
{_amount("parking", "Стоянка за ночь")}
{_amount("toll-one", "Хорда сверх подачи и возврата")}
</fieldset>
<fieldset style="margin:0;padding:10px;min-width:0;border:1px solid var(--line);border-radius:12px">
<legend><strong>С повторным выездом</strong></legend>
{_amount("double", "Подача и возврат за оба дня")}
{_amount("toll-two", "Хорда сверх подачи и возврата за оба дня")}
</fieldset>
</div>
<p><output id="my-result" for="my-kind my-single my-parking my-toll-one my-double my-toll-two" aria-live="polite" style="white-space:pre-line"></output></p>
<p>В заявку перейдут техника, две смены и выбранный вариант. Введённые расходы останутся на устройстве.</p>
<div style="display:flex;flex-wrap:wrap;gap:8px">
<button type="button" class="btn btn--primary" id="my-stay" style="white-space:normal;max-width:100%" disabled>Выбрать стоянку</button>
<button type="button" class="btn btn--primary" id="my-return" style="white-space:normal;max-width:100%" disabled>Выбрать два выезда</button>
<button type="button" class="btn btn--ghost" id="my-reset" style="white-space:normal;max-width:100%">Очистить суммы</button>
</div>
<p id="my-status" role="status"></p>
</div>
<p>Уточните, разрешена ли стоянка на ночь. Для второго выезда укажите время повторного въезда. В расчёте нет ожидания и переработки. Наличие, возможность работы и окончательную стоимость согласуем по адресу. <a href="#order">Запросить обе сметы</a>.</p>
"""


def enhance(doc):
    if 'id="podacha-mytishchi"' in doc:
        return doc
    heading = '<h2 id="tehnika-i-tseny">'
    toc = '<li><a href="#tehnika-i-tseny">'
    form = '<p id="local-note">'
    if any(doc.count(marker) != 1 for marker in (heading, toc, form, "</body>")):
        raise ValueError("Проверьте оглавление, цены и форму заказа в Мытищах")
    entry = '<li><a href="#podacha-mytishchi">Сравнить стоянку и повторный выезд за две смены</a></li>'
    plan = """<div id="my-applied" hidden>
<label for="f-my-plan">Подача на два дня</label>
<textarea readonly rows="4" id="f-my-plan" class="input ym-disable-keys" data-lift-detail="Подача на два дня"></textarea>
<button type="button" id="my-remove" class="btn btn--ghost" style="white-space:normal;max-width:100%">Убрать вариант подачи</button>
</div>"""
    return (doc.replace(toc, entry + toc).replace(heading, _panel() + heading)
            .replace(form, plan + form)
            .replace("</body>", '<script src="/assets/mytishchi-drive.js?v=1"></script>\n</body>'))
