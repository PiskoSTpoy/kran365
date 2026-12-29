"""Стоимость смен для длинных стрел. Класс берём из того же ряда, что и в таблице цен."""
from html import escape


def extend_order(doc, models, classes, rates, metres):
    for model, tonnes in zip(models, classes, strict=True):
        label = escape(model)
        before = f'<option>{label}</option>'
        if doc.count(before) != 1:
            raise ValueError(f'Проверьте модель в списке вариантов: {model}')
        after = f'<option data-tonnes="{tonnes}" data-shift="{rates.get(tonnes) or ""}">{label}</option>'
        doc = doc.replace(before, after)
    dimension = 'id="f-boom-dimension"'
    doc = doc.replace(dimension, f'{dimension} data-metres="{metres}"')
    link = f'<h2 id="{"vylet-strely-60-m" if metres == 60 else "vysota-kryuka-70-m"}">'
    paragraph = doc.index('</p>', doc.index(link)) + len('</p>')
    quick = (
        f'<p>Что указать в заявке на {metres} м? '
        f'<a href="#order" data-boom-need="Длина основной стрелы">Длину стрелы</a>, '
        '<a href="#order" data-boom-need="Высота крюка">высоту крюка</a> или '
        '<a href="#order" data-boom-need="Горизонтальный рабочий вылет">рабочий вылет</a>. '
        'Если это расстояние до здания, отметьте на плане стоянку крана и обе точки перемещения груза.</p>')
    choice = '<option value="Сравнить подходящие варианты '
    if doc.count(choice) != 1:
        raise ValueError(choice)
    compare_classes = (90, 100) if metres == 60 else sorted(set(classes))
    attributes = 'data-classes="' + ','.join(map(str, compare_classes)) + '"'
    if metres == 60:
        lower, upper = rates[90], rates[100]
        attributes += f' data-compare="{lower},{upper}"'
        delta = f"{abs(upper-lower)*2:,} ₽".replace(',', ' ')
        quick += (
            f'<p>Если нужны именно 60 м основной стрелы и оба класса подходят, за две смены разница '
            f'между ставками кранов 90 и 100 т составит {delta} без подачи и доплат. '
            '<a href="#order" data-boom-need="Длина основной стрелы" data-boom-compare>'
            'Сравнить 90 и 100 т на свой срок</a>.</p>')
    doc = doc[:paragraph] + quick + doc[paragraph:]
    doc = doc.replace(choice, f'<option {attributes} value="Сравнить подходящие варианты ')
    start = doc.index('</select>', doc.index(dimension)) + len('</select>')
    doc = doc[:start] + """
      <p id="boom-warning" role="status" hidden></p>
      <input type="hidden" id="f-boom-warning" data-lift-detail="Уточнение по схеме">""" + doc[start:]
    selected = ''.join(f'<option>{n}</option>' for n in range(1, 11))
    block = f"""
    <div class="field" style="margin-top:12px">
      <label for="f-boom-days">Число смен для расчёта</label>
      <select class="input" id="f-boom-days" data-lift-detail="Число смен">
        <option value="">Уточнить по графику</option>{selected}
        <option value="Больше 10, уточнить по графику">Более 10</option>
      </select>
      <output id="boom-shift-price" for="f-crane-model f-boom-days f-boom-dimension f-lift-mass" aria-live="polite"></output>
      <input type="hidden" id="f-boom-price" data-lift-detail="Ориентир по классу">
      <input type="hidden" id="f-boom-mass-warning" data-lift-detail="Проверка массы">
    </div>"""
    end = doc.index('</div>', doc.index('id="f-crane-model"')) + len('</div>')
    doc = doc[:end] + block + doc[end:]
    return doc.replace('Часы на объекте, число смен', 'Часы работы, перерывы, выезды').replace(
        '</body>', '<script src="/assets/boom-shift.js?v=3"></script>\n</body>')


def assembly_terms(doc):
    """Окно для монтажа и выдачи пропусков может отличаться от рабочих часов."""
    field = doc.index('id="f-lift-window"')
    pos = doc.index('</div>', field) + len('</div>')
    return doc[:pos] + """
    <div class="field" style="margin-top:12px">
      <label for="f-assembly-plan">Как учесть сборку и перевозку противовеса?</label>
      <select class="input" id="f-assembly-plan" data-lift-detail="Условия сметы">
        <option value="">Уточнить при подборе</option>
        <option value="Выделить доставку и возврат противовеса, сборку и разборку. Указать часы работы и стоимость вспомогательной машины, если нужна.">Разбить смету по этапам</option>
        <option value="Сравнить завоз противовеса накануне и в день работ. Указать общую цену и часы на подъём.">Сравнить даты завоза</option>
      </select>
      <small>Можно сравнить завоз накануне и в день работ.</small>
    </div>
    <div class="field" style="margin-top:8px">
      <label for="f-assembly-hours">Когда можно завезти и вывезти оборудование?</label>
      <input class="input ym-disable-keys" id="f-assembly-hours" maxlength="140" data-lift-detail="Доступ для сборки и вывоза"
        placeholder="КПП с 08:00 до 18:00">
    </div>""" + doc[pos:]
