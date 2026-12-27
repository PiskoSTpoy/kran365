"""Стоимость смен для длинных стрел. Класс берём из того же ряда, что и в таблице цен."""
from html import escape


def extend_order(doc, models, classes, rates):
    for model, tonnes in zip(models, classes, strict=True):
        label = escape(model)
        before = f'<option>{label}</option>'
        if doc.count(before) != 1:
            raise ValueError(f'Проверьте модель в списке вариантов: {model}')
        after = f'<option data-tonnes="{tonnes}" data-shift="{rates.get(tonnes) or ""}">{label}</option>'
        doc = doc.replace(before, after)
    selected = ''.join(f'<option>{n}</option>' for n in range(1, 11))
    block = f"""
    <div class="field" style="margin-top:12px">
      <label for="f-boom-days">Число смен для расчёта</label>
      <select class="input" id="f-boom-days" data-lift-detail="Число смен">
        <option value="">Уточнить по графику</option>{selected}
        <option value="Больше 10, уточнить по графику">Более 10</option>
      </select>
      <output id="boom-shift-price" for="f-crane-model f-boom-days f-boom-dimension" aria-live="polite"></output>
      <input type="hidden" id="f-boom-price" data-lift-detail="Ориентир по классу">
    </div>"""
    end = doc.index('</div>', doc.index('id="f-crane-model"')) + len('</div>')
    doc = doc[:end] + block + doc[end:]
    return doc.replace('Часы на объекте, число смен', 'Часы работы, перерывы, выезды').replace(
        '</body>', '<script src="/assets/boom-shift.js?v=1"></script>\n</body>')
