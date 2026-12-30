"""Сравнение двух смет на одну смену вышки с подачей."""

FILE = "avtovyshki/vezdehod/index.html"


def _offer(key, title):
    def field(name, label, hours=False):
        uid = f"oq-{name}-{key}"
        mode = "numeric" if hours else "decimal"
        return f"""<div class="field" style="margin:8px 0 0">
<label for="{uid}">{label}</label>
<input id="{uid}" class="input ym-disable-keys" type="text" inputmode="{mode}"
 autocomplete="off" aria-describedby="oq-help" style="min-width:0"></div>"""

    return f"""<fieldset style="margin:0;padding:10px;min-width:0;border:1px solid var(--line);border-radius:12px">
<legend><strong>{title}</strong></legend>
{field("rate", "Цена смены по смете, ₽")}
{field("included", "Рабочих часов в цене смены", True)}
{field("hours", "Нужно часов на объекте с перестановками", True)}
{field("extra", "Цена дополнительного часа, ₽")}
{field("delivery", "Подача за весь выезд, ₽")}
</fieldset>"""


def apply(rel_path, doc):
    if rel_path != FILE or 'id="smeta-vezdehod"' in doc:
        return doc
    marker = '<h2 id="shassi">'
    if doc.count(marker) != 1 or doc.count("</body>") != 1:
        raise ValueError("Не найдено место для сравнения смет на автовышку-вездеход")
    toc = '<li><a href="#shassi">'
    if doc.count(toc) != 1:
        raise ValueError("Проверьте оглавление страницы вездехода")
    doc = doc.replace(toc, '<li><a href="#smeta-vezdehod">Сравнить две сметы с подачей</a></li>' + toc)
    section = f"""<section id="smeta-vezdehod" style="scroll-margin-top:96px">
<h2>Что дешевле для одной смены — работа с дороги или заезд на участок</h2>
<p>Сравните две сметы на одни и те же работы. Например, для замены шести светильников с дороги может понадобиться больше перестановок. Время на них включите в часы на объекте для каждого варианта. Уточните, что обе машины подходят для работы, а условия по НДС, оператору и топливу совпадают.</p>
<p>Если в смете «7+1» один час отведён на подачу, для работы остаётся семь часов. На восемь часов на объекте понадобится один дополнительный час. Если в другой смете оплачены восемь часов работы, доплаты за время нет. Когда подача полностью входит в ставку, укажите за неё 0.</p>
<p>К полной цене смены прибавляем подачу один раз и стоимость часов сверх включённых. Сравнение подходит для одного выезда с согласованным продлением по единой ставке. Если нужна вторая смена, повторная подача или есть другие доплаты, запросите отдельный расчёт.</p>
<div class="price-terms ym-hide-content" id="oq-form" hidden>
<p id="oq-help">Укажите целые часы от 1 до 24 и суммы до 9 999 999,99 ₽. Цена дополнительного часа нужна только при продлении. Суммы остаются на устройстве и в заявку не попадают.</p>
<div class="price-terms__cols" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:12px">
{_offer("a", "С дороги")}
{_offer("b", "С заездом на участок")}
</div>
<p><output id="oq-result" aria-live="polite" aria-atomic="true"></output></p>
<button id="oq-reset" class="btn btn--ghost" type="button">Сбросить расчёт</button>
</div>
<p><a href="#order" data-lift-need="access">Запросить оба варианта у КРАН365</a>. Пришлите фото проезда и места под опоры, укажите адрес и время доступа.</p>
</section>
"""
    script = '<script src="/assets/offroad-quotes.js?v=1"></script>'
    return doc.replace(marker, section + marker).replace("</body>", script + "\n</body>")
