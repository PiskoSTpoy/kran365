"""Связи между городом, классом вышки и конкретной работой на фасаде."""
from urllib.parse import quote

from local_dispatch import insert

KOR, REU, SH, GATE, MINI, AC, SIGN = ["geo/korolev/index.html","geo/reutov/index.html","geo/shchelkovo/index.html","avtovyshki/22-metra/index.html","avtovyshki/16-metrov/index.html","uslugi/avtovyshka-dlya-montazha-kondicionerov/index.html","uslugi/avtovyshka-dlya-montazha-vyvesok/index.html"]


def entry(file, town, anchor='order'):
    return '/' + file.removesuffix('index.html') + '#' + anchor + '?place=' + quote(town)


def apply(path, doc, shift, two_shifts):
    if path == KOR:
        gate = entry(GATE, 'Королёв', 'proezd-22')
        row = f'''<tr><th scope="row"><a href="{gate}">22 м</a></th>
<td><a href="#order" data-local-mode="lift" data-class="22" data-term="1" aria-label="Запросить цену вышки 22 м на одну смену">по запросу</a></td>
<td><a href="#order" data-local-mode="lift" data-class="22" data-term="2" aria-label="Запросить цену вышки 22 м на две смены">по запросу</a></td></tr>'''
        doc = insert(doc, '<tr><th scope="row"><a href="/avtovyshki/28-metrov/#place=', row)
        city = f'''<h3 id="vyshka-22-u-ceha">Автовышка 22 м в Королёве для работы у цеха</h3>
<p>Для выезда в Юбилейный, например к корпусу <a href="https://mosregco.ru/project/korolev">технопарка «Королёв»</a>, укажите номер корпуса и въезд со стороны нужного фасада. Если во двор ведёт арка, измерьте проём в самом узком месте. Уточните у принимающей стороны ограничение по массе и время допуска машины.</p>
<p>В задании может стоять «вышка 22 м» или «работа на высоте 22 м». Во втором случае для подбора нужны ещё расстояние до стены, размеры пристройки и нагрузка в люльке. Цену смены с оператором и подачу считаем по адресу и дате.</p>
<p><a href="{gate}">Проверить проезд вышки 22 м через ворота</a> · <a href="#order" data-local-mode="lift" data-class="22">Узнать цену на одну смену</a></p>'''
    elif path == REU:
        city = f'''<h3 id="mini-dlya-kondicionera">Мини-автовышка 15 или 16 м для кондиционера в Реутове</h3>
<p>Для замены наружного блока укажите сторону дома. Например, у <a href="https://dogma.ru/projects/evo">ЖК «ЭВО»</a> паркинги отделены от дворов. Если окна выходят во двор, уточните у управляющей компании, через какой въезд можно подать технику и где разрешена стоянка на время работ.</p>
<p>Если в задании указан класс, выберите <a href="{entry(MINI,'Реутов')}&amp;spec=exact-15&amp;compact=1" data-lift-plan data-mini-size="15">мини-вышку 15 м</a> или <a href="{entry(MINI,'Реутов')}&amp;spec=exact-16&amp;compact=1" data-lift-plan data-mini-size="16">16 м</a>. Обе ставки по запросу. Для подбора по месту пришлите высоту креплений, отступ от стены, размеры проезда и фото фасада.</p>
<p><a href="{entry(AC,'Реутов')}">Рассчитать выезд для кондиционеров по числу наружных блоков</a>. Если блок поднимают отдельно от бригады, укажите его массу и запросите отдельный расчёт автокрана.</p>'''
    elif path == SH:
        city = f'''<h3 id="vyveska-v-shchelkovo">Аренда автовышки для монтажа вывески в Щёлкове</h3>
<p>Для вывески над магазином укажите высоту креплений, глубину козырька и расстояние от стоянки до фасада. Приложите к сообщению фото со стороны подъезда. Для двух входов отметьте время доступа у каждого и возможность переставить машину.</p>
<p>Если подходит вышка 28 м, одна смена на оба входа стоит {shift} за 8 часов с оператором и топливом. При работе в два дня по полной смене стоимость составит {two_shifts}. Подачу, переезды и работу монтажников согласуют отдельно. До заказа проверьте <a href="https://www.shhyolkovo.ru/news/kak-poluchit-soglasovanie/">порядок согласования вывески в Щёлкове</a>.</p>
<p><a href="{entry(SIGN,'Щёлково')}">Запросить вышку для вывески и добавить второй адрес</a></p>'''
    elif path == GATE:
        return insert(doc, '<h2 id="kakie-22-metra-ukazany-v-zadanii">',
                      '<p>Для объекта в Юбилейном можно <a href="/geo/korolev/#vyshka-22-u-ceha">запросить вышку 22 м в Королёве на одну или две смены</a> с учётом въезда к цеху.</p>')
    elif path == MINI:
        return insert(doc, '<h2 id="sravnenie-16">',
                      '<p>Если машину вызывают к жилому дому, посмотрите, <a href="/geo/reutov/#mini-dlya-kondicionera">как описать въезд во двор в Реутове для замены кондиционера</a>.</p>')
    elif path == AC:
        doc = insert(doc, '<h2 id="dve-steny">',
                     '<p><a href="/geo/reutov/#mini-dlya-kondicionera">Вызов мини-вышки в Реутове</a>. Если бригада работает с двух сторон дома, укажите для каждой стороны свой въезд и расстояние до креплений.</p>')
        doc = insert(doc, '<label for="ac-address">',
                     '<label for="ac-mini">Класс автовышки, если указан в задании</label>'
                     '<select class="input" id="ac-mini" data-lift-detail="Автовышка по заданию">'
                     '<option value="">Не указан</option>' +
                     ''.join(f'<option value="{n} м по заданию">{n} м</option>'
                             for n in (15, 16, 18, 20, 21, 22, 24, 25, 28, 30, 32, 40, 45, 50)) +
                     '</select></div><div class="field" style="margin-top:10px">'
                     '<label for="ac-days">Число смен, если известно</label>'
                     '<input type="number" min="1" max="60" class="input" id="ac-days" data-lift-detail="Число смен">'
                     '</div><div class="field" style="margin-top:10px">')
        return doc.replace('/assets/ac-points.js?v=1', '/assets/ac-points.js?v=2')
    elif path == SIGN:
        return insert(doc, '<h2 id="kak-opisat-fasad-dlya-podbora-vyshki">',
                      '<p><a href="/geo/shchelkovo/#vyveska-v-shchelkovo">Пример для двух входов в Щёлкове</a>. Сравните цену одной и двух смен, уточните согласование и время доступа к каждому фасаду.</p>')
    else:
        return doc
    start = doc.index('<h2 id="avtovyshka">')
    pos = doc.index('</h2>', start) + len('</h2>')
    return doc[:pos] + city + doc[pos:]
