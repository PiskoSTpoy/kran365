"""Требование к ширине люльки на странице автовышки 40 м."""

FILE = "avtovyshki/40-metrov/index.html"
TITLE = "Как заказать автовышку 40 м с люлькой шириной от 3 м"

def side_selector(single=False, *, pss22=False):
    examples = [
        (1880, "Horyong SKY400VK, обычная"),
        (3200, "Horyong SKY400VK, расширенная"),
    ]
    if pss22:
        examples = [(1400, "ПСС-131.22Э")]
    elif not single:
        examples.insert(0, (1400, "PALFINGER P 280 CK"))
        examples.insert(2, (2500, "Multitel MJ 320, вариант 2,50 м"))
        examples.extend([(3800, "Multitel MJ 320, вариант 3,80 м"),
                         (3820, "RUTHMANN T 510 HF, раздвинутая")])
    rows = ''.join(f'<li data-side-mm="{mm}">{label}<span></span></li>' for mm, label in examples)
    return f"""<div id="basket-width" hidden>
<label for="basket-side"><strong>Какая сторона люльки нужна вдоль фасада, м?</strong></label>
<input id="basket-side" class="input" inputmode="decimal" maxlength="6" value="{2 if pss22 else 3}" autocomplete="off"
       aria-describedby="basket-catalogue" style="max-width:8rem;display:block;margin:.6rem 0">
<p id="basket-catalogue">Сравниваем размер по каталогу. Свободное место внутри ограждения может быть меньше.</p>
<div aria-live="polite"><ul>{rows}</ul><output for="basket-side"></output></div>
<button type="button" class="btn btn--primary" style="white-space:normal;max-width:100%;height:auto;margin-top:1rem">Указать размер в заявке</button>
</div>"""


def enable_selector(path, doc):
    if path not in (FILE, "avtovyshki/s-lyulkoy/index.html", "avtovyshki/22-metra/index.html"):
        return doc
    import re
    assert doc.count('id="basket-side"') == 1
    doc, count = re.subn(r'/assets/platform-quote\.js\?v=\d+', '/assets/platform-quote.js?v=22', doc)
    assert count == 1
    pos = doc.index('>', doc.index('id="f-basket-size"')) + 1
    return doc[:pos] + '<small role="status" id="basket-requirement"></small>' + doc[pos:]


SECTION = f"""<h2 id="lyulka-40" style="scroll-margin-top:100px">{TITLE}</h2>
<p>Для Horyong SKY400VK-A40V0 в <a href="https://horyong.co.kr/eng/access/sky-400vk/">спецификации завода</a> указаны два размера люльки
(длина × ширина × высота). В обычном положении это 775 × 1 880 × 1 100 мм,
в расширенном — 980 × 3 200 × 1 100 мм.</p>
<p>Если для монтажа вывески нужна ширина от 3 м, обычной люльке не хватает 1,12 м.
В расширенном положении ширина составляет 3,20 м. Это сравнение только по размеру.
Наличие такого исполнения и допустимую нагрузку при нужной высоте и вылете
уточните для конкретной машины.</p>
<p>Пример запроса для фасада в Москве. «Нужна люлька шириной от 3 м.
Верх вывески на высоте 26 м, от стоянки до стены 8 м.
Два монтажника с инструментом весят вместе 180 кг. Прошу проверить доступ к точке
и указать стоимость выезда с подачей».</p>
<p>Для широкой люльки ставку и подачу согласуем отдельно. Если нужна сторона длиннее 3,20 м, <a href="/avtovyshki/s-lyulkoy/#razmery-lyulki">сравните платформы длиной 3,80 и 3,82 м</a>.</p>
{side_selector(single=True)}
<p><a href="#f-basket-size">Указать размеры люльки в заявке</a></p>
"""

FIELD = """<div class="field">
        <label for="f-basket-size">Требования к размерам люльки</label>
        <input type="text" class="input ym-disable-keys" id="f-basket-size" maxlength="120"
               data-lift-detail="Размеры люльки" placeholder="Например, ширина от 3 м"
               style="scroll-margin-top:110px" autocomplete="off">
      </div>
      """


def apply(rel_path, doc):
    if rel_path != FILE:
        return doc
    additions = (
        ('<li><a href="#lyulka-40"', '<li><a href="#zavodskie-istochniki">',
         f'<li><a href="#lyulka-40">{TITLE}</a></li>'),
        ('id="lyulka-40"', '<h2 id="zavodskie-istochniki">', SECTION),
        ('id="f-basket-size"', '<label class="platform-short"><input type="checkbox" id="f-platform-compact"', FIELD),
    )
    for key, marker, snippet in additions:
        if key in doc:
            continue
        if doc.count(marker) != 1:
            raise ValueError(f"Проверьте место вставки {key} в {rel_path}")
        doc = doc.replace(marker, snippet + marker, 1)
    return doc
