"""Стоимости классов и запросы точных индексов на страницах марок."""
from html import escape

import crane_brands
import crane_comparisons

COMPARE = (
    (crane_comparisons.LTM_REQUEST, "Сравнить три LTM 1100", 100),
    ("Сравнить Liebherr LTM 1150-5.3 и LTM 1150-6.1 по одному заданию",
     "Сравнить две LTM 1150", 150),
)


def classes(slug, name, data, models):
    result = {model: crane_brands.catalog_class(slug, model, i, data)
              for i, model in enumerate(crane_brands.model_names(slug, name, data))}
    for model, tonnes, _ in crane_brands.secondary_models(slug, name, data, models):
        result[model] = tonnes
    if slug == "liebherr":
        result.update({key: tonnes for key, _, tonnes in COMPARE})
    return result


def row(model, tonnes, rate, money):
    if not rate:
        return (f'<small class="model-rate">Ставка по запросу</small>'
                f'<span hidden><a class="model-ask" href="#order" data-request-model="{model}" '
                f'aria-label="Уточнить цену {model}">Запросить цену</a></span>')
    links = []
    for n, duration in [(1, "1 смена"), (2, "2 смены")]:
        price = money(n * rate)
        links.append(f'<a href="#order" data-request-model="{model}" data-model-shifts="{n}" '
                     f'aria-label="{model}, ориентир класса {tonnes} т, {duration} {price}">'
                     f'<span>{duration}</span> <b>{price}</b></a>')
    # Цены доступны без JS. Без сценариев ссылку можно использовать как переход к форме.
    return (f'<small class="model-rate">Ориентир класса {tonnes} т</small>'
            f'<span class="model-cost">{"".join(links)}</span>')


FIELDS = """
    <div id="model-plan" hidden>
      <div class="field">
        <label for="model-shifts">Число смен</label>
        <input class="input" id="model-shifts" inputmode="numeric" autocomplete="off"
          maxlength="4" placeholder="Если известно" data-lift-detail="Число смен">
        <small id="model-error" role="alert" hidden>Укажите от 1 до 9999 целых смен или оставьте поле пустым.</small>
      </div>
      <div class="model-summary">
        <output id="model-total" for="f-crane-model model-shifts" aria-live="polite"></output>
        <small>Оператор и топливо включены. Подача и доплаты отдельно. Ставку модели уточним на дату работ.</small>
        <input type="hidden" id="model-result" data-lift-detail="Ориентир без подачи и доплат">
      </div>
      <div class="field" id="model-limit" hidden>
        <label for="model-replace">Возможность замены</label>
        <select class="input" id="model-replace" data-lift-detail="Условия подбора">
          <option value="">Уточнить при расчёте</option>
          <option>Только указанная модель</option>
          <option>Рассмотреть аналог по согласованию</option>
        </select>
      </div>
      <div class="field" id="model-return" hidden>
        <label for="model-repeat">Между сменами</label>
        <select class="input" id="model-repeat" data-lift-detail="Между сменами">
          <option value="">Уточнить по графику</option>
          <option>Возможна стоянка на объекте</option>
          <option>Нужна повторная подача</option>
          <option>Сравнить стоянку и повторную подачу</option>
        </select>
      </div>
      <label class="model-lines"><input type="checkbox" id="model-itemize">
        <span>Попросить разбивку сметы по статьям</span></label>
      <input type="hidden" id="model-lines-result" data-lift-detail="Отдельно в смете">
    </div>"""


def enhance(doc, model_classes, rates):
    start = doc.index('id="f-crane-model"')
    stop = doc.index('</select>', start)
    options = doc[start:stop]
    for name, tonnes in model_classes.items():
        label = escape(name)
        compare = any(name == key for key, _, _ in COMPARE)
        marker = f'<option value="{label}">' if compare else f'<option>{label}</option>'
        if options.count(marker) != 1:
            raise ValueError(name)
        extra = ' data-multi' if compare else ''
        attrs = f' data-tonnes="{tonnes}" data-rate="{rates.get(tonnes) or 0}"{extra}'
        options = options.replace(marker, marker.replace('<option', '<option' + attrs))
    end = doc.index('</div>', stop) + len('</div>')
    doc = doc[:start] + options + doc[stop:end] + FIELDS + doc[end:]
    doc = doc.replace('Две смены, нужна повторная подача', 'Работа с 9 до 17, въезд с 8')
    doc = doc.replace('Часы на объекте, число смен', 'Часы на объекте и время въезда')
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/model-plan.css?v=1">\n</head>')
    return doc.replace('</body>', '<script src="/assets/model-plan.js?v=1"></script>\n</body>')


def liebherr(rates, money):
    return (
        '<h2 id="ltm-1060-3-1">Сколько стоит аренда Liebherr LTM 1060-3.1 на две смены</h2>'
        f'<p>Для класса 60 т ориентир КРАН365 за смену с оператором и топливом — {money(rates[60])}. '
        f'При одинаковой ставке за два дня по одной смене получается <strong>{money(rates[60] * 2)}</strong>. '
        'Стоимость именно LTM 1060-3.1 зависит от комплектации и даты. Если площадку нужно освобождать вечером, '
        'попросите указать стоимость повторной подачи к утру второго дня.</p>'
        '<p>В заявке укажите, нужен ли гусёк. В карточке 60 т есть '
        '<a href="/avtokrany/60-tonn/#liebherr-1060-3-1-vysota-kryuka-60-m">пример с двумя вариантами '
        'гуська для LTM 1060-3.1</a>. Для сравнения смет передайте одинаковые вылеты, высоту и массу с оснасткой.</p>'
        '<span hidden><a href="#order" data-request-model="Liebherr LTM 1060-3.1" data-model-shifts="2">'
        'Запросить LTM 1060-3.1 на две смены</a></span>'
    )


def pair(rates, money):
    return (
        '<h2 id="liebherr-150-tonn">Какой Liebherr 150 т со стрелой 66 м указан в проекте</h2>'
        '<p>У пятиосного <a href="https://www.liebherr.com/en-int/mobile-and-crawler-cranes/mobile-cranes/'
        'ltm-mobile-cranes/ltm-1150-5-3-5387264">LTM 1150-5.3</a> диапазон длины телескопической стрелы '
        '12,3–66 м. У шестиосного <a href="https://www.liebherr.com/CMS/downloads/Gesamtprogramm_DEFISR04.2010.pdf#page=2">'
        'LTM 1150-6.1 из каталога 2010 года</a> он составляет 13,7–66 м. По максимальной длине определить версию нельзя.</p>'
        f'<p>Ориентир класса 150 т за одну смену — {money(rates[150])}. Для сравнения двух машин укажите размеры въезда '
        'и даты. Попросите две сметы с отдельными суммами за аренду, подачу и перевозку противовеса. '
        'Если проект допускает только одно исполнение, выберите точный индекс в форме и отметьте «Только указанная модель».</p>'
        + crane_comparisons.request(COMPARE[1][0], "Сравнить две версии LTM 1150 в одной заявке")
    )
