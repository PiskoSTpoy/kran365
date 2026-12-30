"""Сопоставление двух смет на автовышки в Реутове без переноса цен в заявку."""

FILE = "geo/reutov/index.html"


def _column(height):
    def money(key, label):
        return f"""<div class="field">
<label for="rt-{key}-{height}">{label}, ₽</label>
<input id="rt-{key}-{height}" class="input ym-disable-keys" type="text" inputmode="decimal"
 autocomplete="off" aria-describedby="rt-total-help" style="min-width:0"></div>"""

    return f"""<fieldset style="margin:0;padding:10px;min-width:0;border:1px solid var(--line);border-radius:12px">
<legend><b>Автовышка {height} м</b></legend>
{money("rate", "Ставка за 8 часов")}
<div class="field" style="margin:8px 0">
<label for="rt-count-{height}">Смен по смете</label>
<select id="rt-count-{height}" class="input ym-disable-keys" autocomplete="off"><option>1</option><option>2</option></select>
</div>
{money("extra", "Подача и доплаты за весь заказ")}
</fieldset>"""


def apply(path, doc):
    if path != FILE or 'id="rt-totals"' in doc:
        return doc
    marker = '<div id="rt-choice" hidden>'
    if doc.count(marker) != 1 or doc.count('</body>') != 1:
        raise ValueError("Не удалось найти блок сравнения вышек в Реутове")
    panel = f"""<details id="rt-totals" class="price-terms ym-hide-content" hidden>
<summary style="cursor:pointer"><strong>Сравнить полную стоимость вышек 21 и 28 м с подачей за одну или две смены</strong></summary>
<p>Например, на два входа в одной смете заложили две смены вышки 21 м, в другой — одну смену вышки 28 м.
Для одинакового объёма работ укажите подтверждённые ставки за 8 часов на равных условиях по НДС.
Для каждой вышки сложите подачу за все выезды и остальные доплаты. Эту сумму прибавим один раз.</p>
<div class="price-terms__cols" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:12px">
{_column(21)}
{_column(28)}
</div>
<p id="rt-total-help" class="price-terms__note">До 9 999 999,99 ₽ в каждом поле. Расчёт остаётся на устройстве. В заявку суммы не попадут.</p>
<p id="rt-total-result" role="status" aria-atomic="true"></p>
<button type="button" class="btn btn--ghost" id="rt-total-reset">Сбросить расчёт</button>
</details>"""
    script = '<script src="/assets/reutov-totals.js?v=1"></script>'
    return doc.replace(marker, panel + marker).replace('</body>', script + '\n</body>')
