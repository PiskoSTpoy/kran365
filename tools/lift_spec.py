"""Условия аренды автовышки, для которых нет ставки в прайсе."""


QUESTION = (
    "Сколько стоит аренда автовышки 22 метра в Москве?",
    "У КРАН365 нет отдельной ставки на 22 м. Для сметы укажите, нужны ли именно 22 м по техзаданию "
    "или на этой высоте находится место работы. Добавьте адрес, срок, расстояние от машины до точки "
    "и общий вес людей с инструментом. Цену и наличие уточним на дату работ.",
)


def catalog():
    return '''<section class="lift-spec" id="avtovyshka-22-m">
<h2>Аренда автовышки 22 м в Москве и области</h2>
<p>Цена и подача по запросу. Если в задании указан класс 22 м, отметьте это в форме.
Если на высоте 22 м находится водосток, укажите расстояние до фасада и насколько выступает карниз.
Для подъёма пола люльки на эту отметку есть отдельное поле.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact">Нужна вышка 22 м</a>
<a href="#order" data-lift-need="point">Точка работы на 22 м</a></p>
<h3 id="teleskopicheskaya">Нужна телескопическая автовышка?</h3>
<p>Если тип стрелы обязателен, отметьте его в заявке. Для примера, у телескопической
<a href="https://www.nzsa.ru/catalog/avtovyshki/avtogidropodemnik_pss_131_22e_na_baze_gaz_s41r33/" target="_blank" rel="noopener">ПСС-131.22Э на ГАЗ-С41R33 по данным НЗСА</a>
рабочая высота 22 м. Завод указывает вылет 9 м при 250 кг и 13 м при 120 кг.
Эти значения не подтверждают вылет на высоте 22 м. Для конкретной задачи нужна рабочая диаграмма машины.</p>
<p>Это пример из каталога завода. Модель и стоимость согласуем отдельно.
Если нужно мыть два фасада одновременно, отметьте две вышки и укажите смены для каждой.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="scope">Указать телескопическую стрелу</a>
<a href="#order" data-lift-need="two">Запросить две вышки</a></p></section>'''


def nearby(h):
    if h not in (21, 28):
        return ''
    reason = ('Для работы на отметке 22 м укажите фактическую высоту. Тариф 21 м в эту заявку не войдёт.'
              if h == 21 else 'Если по техзаданию нужна вышка 22 м, запросите отдельный расчёт без ставки 28 м.')
    action, label = (('point', 'Указать точку на 22 м') if h == 21 else ('exact', 'Запросить класс 22 м'))
    return (f'<p class="lift-spec">{reason} <a href="#order" data-lift-need="{action}">{label}</a> '
            'или <a href="/avtovyshki/#teleskopicheskaya">уточнить требования к телескопической стреле</a>.</p>')


def fields(doc):
    marker = '<option value="Подобрать по задаче">Нужен подбор</option>'
    start = '<label for="f-platform-shifts">'
    assert doc.count(marker) == 1 and doc.count(start) == 1
    doc = doc.replace(marker, marker + '''
          <option data-spec="exact" value="Именно 22 м по ТЗ, ставка по запросу">22 м по ТЗ</option>
          <option data-spec="min" value="От 22 м по ТЗ, ставка по запросу">От 22 м по ТЗ</option>''')
    doc = doc.replace(start, '''<label for="f-platform-boom">Тип стрелы по заданию</label>
        <select class="input" id="f-platform-boom" data-lift-detail="Обязательный тип стрелы">
          <option value="">Без ограничений</option>
          <option>Телескопическая</option>
          <option>Коленчатая</option>
          <option>Комбинированная</option>
        </select>
      </div>
      <label class="platform-short"><input type="checkbox" id="f-platform-two"
        value="Две вышки одновременно. Срок указан на каждую">Две вышки одновременно</label>
      <div class="field">
        ''' + start)
    doc = doc.replace('<output id="platform-total"', '<output id="platform-total" aria-live="polite"')
    doc = doc.replace('id="f-platform-floor"', 'id="f-platform-floor" aria-describedby="platform-check"')
    doc = doc.replace('id="f-platform-height"', 'id="f-platform-height" aria-describedby="platform-check"')
    doc = doc.replace('<label for="f-platform-offset">', '<p id="platform-check" role="status" hidden></p><label for="f-platform-offset">')
    return doc.replace('platform-quote.css?v=1', 'platform-quote.css?v=2')
