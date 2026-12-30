"""Сравнение классов 90 и 100 т для заявки на основную стрелу 56 м."""
import re

import boom_shift
import moscow_quote

PAGE = "avtokrany/strela-56-metrov/index.html"


def _rate(doc, tonnes):
    # Таблицу строит boom_class_prices(56) из действующего прайса класса.
    row = rf'<a href="/avtokrany/{tonnes}-tonn/">Автокран {tonnes} т</a></td><td>от ([\d\s]+) ₽</td>'
    values = re.findall(row, doc)
    if len(values) != 1:
        raise ValueError(f"Проверьте ставку класса {tonnes} т для стрелы 56 м")
    return int("".join(values[0].split()))


def enhance(doc, rel_path):
    if rel_path != PAGE or 'id="f-boom-days"' in doc:
        return doc

    doc = moscow_quote.add_location_fields(doc, area=False)
    rates = {t: _rate(doc, t) for t in (90, 100)}
    for name, tonnes in (("Liebherr LTM 1090-4.2", 90), ("SANY STC1000S", 100)):
        option = f"<option>{name}</option>"
        if doc.count(option) != 1:
            raise ValueError(f"Проверьте вариант {name} для стрелы 56 м")
        doc = doc.replace(option, f'<option data-tonnes="{tonnes}" data-shift="{rates[tonnes]}">{name}</option>')

    pos = doc.index('</select>', doc.index('id="f-crane-model"'))
    doc = doc[:pos].rstrip() + f"""
        <option data-classes="90,100" data-compare="{rates[90]},{rates[100]}"
          value="Сравнить подходящие варианты 90 и 100 т по одной схеме подъёма. Для каждого варианта отдельно указать подачу, возврат, массу противовеса и стоимость его перевозки, если она нужна.">
          Сравнить 90 и 100 т с подачей</option>
      """ + doc[pos:]
    days = ''.join(f'<option>{n}</option>' for n in range(1, 11))
    pos = doc.index('</div>', pos) + len('</div>')
    doc = doc[:pos] + f"""
    <div class="field" style="margin-top:12px">
      <label for="f-boom-days">Число смен для расчёта</label>
      <select class="input" id="f-boom-days" data-lift-detail="Число смен">
        <option value="">Уточнить по графику</option>{days}
        <option value="Больше 10, уточнить по графику">Более 10</option>
      </select>
      <small>Сравнение ставок доступно для основной стрелы 56 м. Если 56 м — высота или вылет, цену уточним по схеме подъёма.</small>
      <output id="boom-shift-price" for="f-crane-model f-boom-days f-boom-dimension f-lift-mass" aria-live="polite"></output>
      <input type="hidden" id="f-boom-price" data-lift-detail="Ориентир по классу">
      <input type="hidden" id="f-boom-mass-warning" data-lift-detail="Проверка массы">
    </div>""" + doc[pos:]

    dimension = 'id="f-boom-dimension"'
    doc = doc.replace(dimension, dimension + ' data-metres="56"', 1)
    pos = doc.index('</select>', doc.index(dimension)) + len('</select>')
    doc = doc[:pos] + """
      <p id="boom-warning" role="status" hidden></p>
      <input type="hidden" id="f-boom-warning" data-lift-detail="Уточнение по схеме">""" + doc[pos:]
    doc = boom_shift.assembly_terms(doc)
    doc = doc.replace("Часы на объекте, число смен", "Часы работы, перерывы, выезды")
    marker = '<p><a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">'
    if doc.count(marker) != 1:
        raise ValueError("Проверьте раздел стоимости стрелы 56 м")
    three90, three100, gap = (f"{3 * amount:,}".replace(",", " ") for amount in
                            (rates[90], rates[100], abs(rates[100] - rates[90])))
    doc = doc.replace(marker, (
        '<h3 id="smena-56">Сколько стоят три смены автокрана со стрелой 56 м?</h3>'
        f'<p>По ориентирам КРАН365 три смены крана 90 т стоят от {three90} ₽, а 100 т — от {three100} ₽. '
        f'Разница между базовыми суммами составляет {gap} ₽. Это сравнение классов, '
        'ставку на конкретную модель уточняем по адресу и дате.</p>'
        '<p>По обоим вариантам уточните, будет ли кран оставаться на объекте на ночь. '
        'Сравните доставку противовеса и возврат, оплату времени сборки, разборки и повторную подачу. '
        'В суммы за три смены эти расходы не включены.</p>'
        '<p>Если в проекте указана основная стрела 56 м, '
        '<a href="#order" data-boom-need="Длина основной стрелы" data-boom-compare>'
        'сравните 90 и 100 т на свой срок</a>. Для каждой машины запросите массу противовеса '
        'и стоимость его завоза и вывоза. Если КПП закрывается до конца смены, укажите часы доступа.</p>'
    ) + marker, 1)
    return doc.replace('</body>', '<script src="/assets/boom-shift.js?v=3"></script>\n</body>', 1)
