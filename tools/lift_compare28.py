"""Сопоставление смет за одинаковое время работы вышки 28 м."""
from local_dispatch import insert

URL = '/avtovyshki/28-metrov/#smena-28'


def calculator(rate):
    return f"""
<div hidden id="compare28" data-rate="{rate}">
<h3>Сколько стоят восемь часов на объекте с подачей</h3>
<p>Укажите общую сумму за дорогу и доплаты за весь заказ. Если машина приезжает каждый день, учтите каждый выезд. Введите 0 только там, где доплаты нет. Пустое поле означает, что цену ещё нужно уточнить.</p>
<div class="field"><label for="c28-days">Смен по 8 часов</label>
<input class="input ym-disable-keys" inputmode="numeric" maxlength="4" id="c28-days" value="1"></div>
<div class="field"><label for="c28-trip">КРАН365 · подача и доплаты за весь срок, ₽</label>
<input class="input ym-disable-keys" inputmode="decimal" id="c28-trip" maxlength="14" placeholder="По адресу"></div>
<p id="c28-base" aria-live="polite"></p>
<details id="c28-other"><summary>Сравнить с другой сметой на 7+1</summary>
<p>Расчёт для тарифа, где семь часов отведено на работу и один на дорогу. Проверьте, что в обоих предложениях одинаково учтены оператор, топливо и НДС. Цены другой компании в заявку не переносятся.</p>
<div class="field"><label for="c28-price">Цена одной смены 7+1, ₽</label>
<input class="input ym-disable-keys" inputmode="decimal" id="c28-price" maxlength="14"></div>
<div class="field"><label for="c28-hour">Доплата за восьмой час работы в каждую смену, ₽</label>
<input class="input ym-disable-keys" inputmode="decimal" id="c28-hour" maxlength="14"></div>
<div class="field"><label for="c28-extra">Дорога сверх тарифа и прочие доплаты за весь срок, ₽</label>
<input class="input ym-disable-keys" inputmode="decimal" id="c28-extra" maxlength="14"></div>
<p aria-live="polite" id="c28-diff"></p>
</details>
<p><button type="button" class="btn btn--primary btn--block" id="c28-apply">Перенести расчёт КРАН365 в заявку</button></p>
<p id="c28-note" role="status"></p>
</div>"""


def enhance(path, doc):
    if path == 'avtovyshki/28-metrov/index.html':
        doc = insert(doc, '<input class="ym-disable-keys" type="hidden" id="f-platform-estimate"',
                     '<input type="hidden" id="c28-request" data-lift-detail="Проверить смету">')
        return insert(doc, '</body>', '<script defer src="/assets/lift-compare28.js?v=1"></script>')
    if path == 'geo/shchelkovo/index.html':
        return doc.replace('>сменой 7+1</a>', '>сменой 7+1 в калькуляторе для вышки 28 м</a>')
    related = {
        'geo/korolev/index.html': ('<h3 id="ves-v-lyulke"', 'Для двух выездов в Королёв сложите обе подачи. Если вышка остаётся на объекте, укажите одну подачу и согласованную плату за стоянку.'),
        'avtovyshki/index.html': ('<h2 id="srochno"', 'В смете за смену один из восьми часов отведён на дорогу?'),
        'avtovyshki/moskovskaya-oblast/index.html': ('<h2 id="ceny"', 'Если дорогу за МКАД уже посчитали, прибавьте её к ставке за смену только один раз.'),
    }
    if path in related:
        anchor, intro = related[path]
        return insert(doc, anchor, f'<p>{intro} <a href="{URL}">Сравните стоимость восьми часов работы вышки 28 м и тарифа 7+1 с подачей</a>.</p>')
    return doc
