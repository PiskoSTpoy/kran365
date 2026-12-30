"""Расчёт смен для запроса КП. Подача и доплаты остаются у заказчика."""

import confirmed_shifts as shifts


def _machine(key, title, path):
    rate = shifts.PRICES[path]
    price = f"{rate:,}".replace(",", " ")
    hidden = " hidden" if key == "crane" else ""
    return f"""<fieldset id="company-{key}" data-rate="{rate}" data-title="{title}"{hidden}
 style="min-width:0;margin:0;padding:12px;border:1px solid var(--line);border-radius:12px">
<legend><strong>{title}</strong></legend>
<div>{price} ₽ за 8 часов</div>
<div class="field" style="margin:10px 0">
<label for="company-{key}-shifts">Число смен, от 1 до 31</label>
<input type="text" inputmode="numeric" class="input ym-disable-keys" autocomplete="off"
 id="company-{key}-shifts" value="1" style="min-width:0">
</div>
<div class="field">
<label for="company-{key}-extra">Подача и доплаты за весь заказ, ₽</label>
<input type="text" inputmode="numeric" class="input ym-disable-keys" autocomplete="off"
 id="company-{key}-extra" aria-describedby="company-extra-help" placeholder="Пока неизвестно" style="min-width:0">
</div>
</fieldset>"""


def html():
    return f"""<div id="company-calc" class="price-terms ym-hide-content" hidden>
<div class="field">
<label for="company-mode">Какая техника нужна для КП?</label>
<select class="input ym-disable-keys" id="company-mode" autocomplete="off">
<option value="lift">Автовышка 28 м</option>
<option value="crane">Автокран 25 т</option>
<option value="both">Обе машины</option>
</select>
</div>
<p id="company-extra-help">В смену входят работа оператора и топливо. Для каждой машины укажите
подтверждённую сумму подачи за все выезды и доплат в целых рублях. Если расходов нет,
введите 0. Если сумма неизвестна, оставьте поле пустым.</p>
<div class="price-terms__cols" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:12px">
{_machine("lift", "Автовышка 28 м", shifts.LIFT)}
{_machine("crane", "Автокран 25 т", shifts.CRANE)}
</div>
<p id="company-result" role="status" aria-atomic="true"></p>
<p class="price-terms__note">Условия по НДС уточните в КП. В заявку перейдут только техника и число смен.
Введённые суммы останутся в браузере.</p>
<div style="display:flex;flex-wrap:wrap;gap:8px">
<button type="button" class="btn btn--primary" id="company-apply" style="white-space:normal">Перенести смены в запрос КП</button>
<button type="button" class="btn btn--ghost" id="company-reset">Сбросить расчёт</button>
</div>
</div>"""
