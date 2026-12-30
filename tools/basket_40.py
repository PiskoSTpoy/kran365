"""Требование к ширине люльки на странице автовышки 40 м."""

FILE = "avtovyshki/40-metrov/index.html"
TITLE = "Как заказать автовышку 40 м с люлькой шириной от 3 м"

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
