"""Подбор крана при ограничении проезда по высоте и ширине."""

FILE = "korotkobaznye-gorodskie-krany/index.html"
LINK = "/korotkobaznye-gorodskie-krany/#sravnit-16-25"
ROUTES = {
    "avtokrany/16-tonn/index.html": (
        'Если за воротами сразу поворот, сообщите расстояние до противоположной стены. '
        f'<a href="{LINK}">Сравните габариты короткобазных автокранов 16 и 25 т</a> '
        'и запросите расчёт для двора или цеха.'
    ),
    "avtokrany/25-tonn/index.html": (
        'Если дорожному крану мешает низкая арка, '
        f'<a href="{LINK}">проверьте габариты короткобазных моделей 16 и 25 т</a>. '
        'Стоимость смены и доставки компактного крана рассчитываем отдельно.'
    ),
}

COMPARISON = """<h2 id="sravnit-16-25">Какой короткобазный кран пройдёт под аркой высотой 3,30 м?</h2>
<p>У Tadano GR-160N на 16 т транспортная высота 3,15 м. Разница с проёмом составляет 15 см. У KATO CR-250RV на 25 т высота 3,495 м. Он выше арки на 19,5 см, поэтому этот въезд для него не подходит.</p>
<p>Даже у первой машины остаётся вопрос с заездом. Например, на подъёме перед аркой меняется положение стрелы относительно свода. Покажите на фото перепад высоты, створки ворот и поворот за ними. Для проверки нужны фактические размеры машины в транспортном положении.</p>
<h3>Сколько стоит подача во двор</h3>
<p>Цену короткобазного крана считаем по заявке. Для каждого подходящего варианта попросите указать длительность и цену смены, доставку туда и обратно, ожидание у ворот. Если нужен трал, отметьте место, где с него можно съехать. Тариф обычного дорожного автокрана 25 т на компактную машину не распространяется.</p>
<p><a href="#f-city-class">Запросить расчёт на 16 и 25 т с доставкой</a> или <a href="/blog/paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora/#dve-stoyanki">сравнить подъём от ворот с работой мини-крана во дворе</a>.</p>
"""

FIELDS = """<div class="field" style="margin-top:12px">
<label for="f-city-class">Какой короткобазный кран рассчитать?</label>
<select id="f-city-class" class="input" style="scroll-margin-top:110px" data-lift-detail="Короткобазный кран">
<option value="">Подберите по задаче</option>
<option value="Сравнить 16 и 25 т, если подходят. Указать смену, подачу и возврат отдельно">Сравнить 16 и 25 т</option>
<option>16 т</option><option>25 т</option></select></div>
<div class="field" style="margin-top:8px"><label for="f-city-address">Адрес или точка въезда</label>
<input class="input" id="f-city-address" data-lift-detail="Въезд" maxlength="160" placeholder="Город, улица, номер ворот"></div>
<div class="field" style="margin-top:8px"><label for="f-city-time">Дата и время доступа</label>
<input class="input" id="f-city-time" data-lift-detail="Дата и время доступа" maxlength="90" placeholder="Дата и часы открытия ворот"></div>
"""


def enhance(doc, rel_path):
    if rel_path in ROUTES:
        marker = '<h2 id="chto-nuzhno-na-ploschadke">Что нужно на площадке</h2>'
        assert doc.count(marker) == 1
        return doc.replace(marker, marker + '<p>' + ROUTES[rel_path] + '</p>')
    if rel_path != FILE:
        return doc
    marker = '<div class="field" style="margin-top:12px"><label for="f-comment">'
    assert doc.count(marker) == 1
    return (doc.replace(marker, FIELDS + marker)
            .replace('Что нужно и на какой объект', 'Что и куда поднять')
            .replace('Техника или задача, адрес и дата', 'Например, поднять станок на антресоль'))
