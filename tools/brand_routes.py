"""Переходы из расчёта по адресу к заявке на конкретную марку."""
from html import escape
import mo_locations
import moscow_districts

# Параметры привязаны к отмеченным на странице работам. Выбор в примере — запрос, не подтверждение.
PROJECTS = {
    'odincovo': (
        'Как запросить конкретный кран для погрузки в Одинцово',
        'Для двух смет оставьте одинаковыми место стоянки и положение полуприцепа. Отметьте, '
        'с какой стороны будет находиться более тяжёлый торец груза. Приложите схему въезда через ворота.',
        [('liebherr', 'Liebherr LTM 1050-3.1', 'Liebherr 50 т'), ('liebherr', 'Liebherr LTM 1060-3.1', 'Liebherr 60 т')]),
    'himki': (
        'Что нужно для разгрузки станка у цеха в Химках',
        'Укажите, где заканчивается работа крана. Если станок передают на катки перед воротами, '
        'покажите место передачи и расстояние от него до оси крана. Для подбора укажите массу с упаковкой и оснасткой. '
        'Для 25 т с приводом 6×6 ставку запрашиваем отдельно.',
        [('galichanin', 'КС-55713-1В-4 «Графит»', 'Галичанин 25 т, 6×4'), ('galichanin', 'КС-55713-5В-4 «Графит»', 'Галичанин 25 т, 6×6')]),
    'lyubercy': (
        'Что проверить перед заказом крана для рампы в Люберцах',
        'Отдельно покажите место разгрузки на земле и место установки на рампе. '
        'Укажите высоту рампы и отступ груза от её края. При нескольких фурах приложите схему первой и последней стоянки.',
        [('galichanin', 'КС-55713-1В (Евро-5)', 'Галичанин 25 т'), ('galichanin', 'КС-55729-5В', 'Галичанин 32 т')]),
    'reutov': (
        'Как указать модель для подъёма чиллера в Реутове',
        'Если в проекте уже есть марка, укажите полный индекс и передайте план кровли. '
        'Для сопоставимых смет отметьте на плане парапет и центр основания чиллера, а на схеме двора — место разгрузки.',
        [('galichanin', 'КС-55729-5В', 'Галичанин 32 т'), ('liebherr', 'Liebherr LTM 1050-3.1', 'Liebherr 50 т')]),
    'krasnogorsk': (
        'Как описать стоянку во дворе в Красногорске',
        'На схеме двора отметьте бордюр, подземную часть здания и полосу для проезда жителей. '
        'Укажите доступную ширину площадки для опор. Если работы идут у двух подъездов, '
        'покажите оба положения груза и место возможной перестановки крана.',
        [('galichanin', 'КС-55729-5В', 'Галичанин 32 т'), ('galichanin', 'КС-55721-1В «Пионер»', 'Галичанин 35 т по запросу')]),
    'ramenskoe': (
        'Как передать проект монтажа ангара в Раменском',
        'Для фермы укажите длину, массу с траверсой и отметку опирания. На плане отметьте крайние оси '
        'каркаса и положение машины с фермами. По этой схеме можно запросить проверку двух исполнений 35 т с разными стрелами.',
        [('galichanin', 'КС-55721-1В «Пионер»', 'Пионер, стрела 33,2 м'), ('galichanin', 'КС-55721-1В-1 «Комсомолец»', 'Комсомолец, стрела 41 м')]),
}


def link(slug, model, text):
    return (f'<a href="/avtokrany/marki/{slug}/#order" data-brand-route="{escape(model)}">'
            f'{escape(text)}</a>')


def menu():
    return ('<p>Уже знаете марку? Запросите '
            + link('liebherr', '', 'автокран Liebherr (Либхер)') + ' или '
            + link('galichanin', '', 'автокран Галичанин')
            + '. Выбранное место из справочника сохранится. Улицу и точку въезда укажите в заявке на марку.</p>')


def project(slug):
    if slug not in PROJECTS:
        return ''
    title, lead, models = PROJECTS[slug]
    links = ' · '.join(link(*entry) for entry in models)
    return (f'<h3 id="model-po-proektu">{title}</h3><p>{lead}</p>'
            f'<p>Запросить проверку по проекту — {links}.</p>'
            '<p class="small muted">В заявку перейдут индекс и место из справочника. '
            'Класс и комплектацию проверим по схеме подъёма.</p>')


def enhance(doc, path):
    if path.startswith('avtokrany/marki/') and 'id="f-crane-model"' in doc:
        places = {v for group in mo_locations.AREAS.values() for _, _, town, _, rest in group for v in [town, *rest]}
        places.update(moscow_districts.location(name, group['district'])
                      for group in moscow_districts.DISTRICTS for _, name in group['areas'])
        places.add('Москва')
        options = ''.join(f'<option value="{escape(v)}"></option>' for v in sorted(places))
        marker = '<label for="f-order-address">'
        pos = doc.rindex('<div class="field"', 0, doc.index(marker))
        field = ('<div class="field" style="margin-top:12px"><label for="f-order-area">Район Москвы или город области</label>'
                 '<input type="text" id="f-order-area" class="input" maxlength="100" list="mo-route-towns" '
                 'data-lift-detail="Место подачи" placeholder="Начните вводить название">'
                 f'<datalist id="mo-route-towns">{options}</datalist></div>')
        doc = doc[:pos] + field + doc[pos:]
        doc = doc.replace('Город, улица, дом, КПП', 'Улица, дом, корпус, КПП')
    elif 'data-brand-route=' not in doc:
        return doc
    version = 3 if path == 'avtokrany/marki/sany/index.html' else 2
    return doc.replace('</body>', f'<script src="/assets/brand-route.js?v={version}"></script>\n</body>')
