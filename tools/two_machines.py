"""Две машины на одном объекте с независимыми сроками и подачей."""
import confirmed_shifts as shifts
from local_dispatch import insert

URL = "/uslugi/avtokran-i-avtovyshka/"
FILE = URL[1:] + 'index.html'
CRANE = shifts.PRICES[shifts.CRANE]
LIFT = shifts.PRICES[shifts.LIFT]


def rub(n):
    return f'{n:,} ₽'.replace(',', ' ')


BOTH = rub(CRANE + LIFT)
TITLE = f'Аренда автокрана 25 т и автовышки 28 м в Москве — {BOTH}'
H1 = 'Автокран и автовышка на один объект в Москве и области'
LEAD = (f'Дорожный автокран 25 т стоит {rub(CRANE)}, автовышка 28 м — {rub(LIFT)}. '
        f'За одну смену каждой машины получится {BOTH}. В цену входят 8 часов работы каждой машины, машинист крана, оператор вышки и топливо. Подача каждой машины оплачивается отдельно.')
DESC = f'Кран 25 т и вышка 28 м за {BOTH} без подачи. Рассчитайте смены по отдельности и запросите обе машины с операторами в Москве и Подмосковье.'
FAQ = [
    ('Обязательно ли подавать обе машины в одно время?',
     'Нет. В заявке укажите дату и время для каждой машины. Например, кран понадобится для разгрузки каркаса в понедельник, а вышка для доступа к креплениям во вторник. Возможность выезда проверим по каждому сроку.'),
    ('Как сравнить эту цену с двумя предложениями по схеме 7+1?',
     'Если один час из восьми в другой смете отведён на дорогу, на объекте остаётся семь часов. Для сравнения восьми рабочих часов запросите доплату за восьмой час по каждой машине и проверьте, где подача уже включена.'),
    ('Что будет, если вместо дорожного крана нужен вездеход?',
     'Ставка за дорожный кран не переносится на шасси 6×6. Укажите состояние проезда и требование к шасси. Стоимость другой техники диспетчер уточнит отдельно.'),
]


def prose():
    return f"""
<h2 id="smeny">Сколько стоят две машины при разном числе смен</h2>
<p>Допустим, на замену рекламного щита кран нужен только на день демонтажа и установки рамы. На следующий день бригада продолжит работу с подсветкой из люльки. Тогда к одной смене крана прибавятся две смены вышки.</p>
<table><thead><tr><th scope="col">Смены крана</th><th scope="col">Смены вышки</th><th scope="col">Без подачи</th></tr></thead><tbody>
<tr><td>1</td><td>1</td><td>{BOTH}</td></tr>
<tr><td>1</td><td>2</td><td>{rub(CRANE + 2 * LIFT)}</td></tr>
<tr><td>2</td><td>1</td><td>{rub(2 * CRANE + LIFT)}</td></tr>
<tr><td>2</td><td>2</td><td>{rub(2 * CRANE + 2 * LIFT)}</td></tr>
</tbody></table>
<p>Если после первого дня нужен только один вид техники, второй день работы обеих машин в смету не включайте. <a href="#pair-budget">Рассчитать свой график и подачу</a>.</p>
<h2 id="dve-podachi">Что прибавить к стоимости смен</h2>
<p>В расчёте укажите общую сумму за все выезды крана и отдельно за все выезды вышки. Если машина останется на объекте на ночь, уточните стоимость стоянки. Если уедет, узнайте цену повторной подачи. Пока суммы неизвестны, оставьте поля пустыми.</p>
<p>Перевозка конструкций, монтажная бригада, оснастка, платное ожидание и переработка в расчёт не входят. Запросите отдельные строки по своей задаче. {shifts.sheet_link()}.</p>
<h2 id="kak-podobrat">Что прислать для подбора техники</h2>
<ul><li>Для <a href="{shifts.CRANE}">автокрана 25 т</a> укажите вес самой тяжёлой детали с оснасткой, высоту и два вылета от оси поворота до точек захвата и установки.</li>
<li>Для <a href="{shifts.LIFT}">автовышки 28 м</a> укажите высоту креплений, расстояние от стоянки до фасада, число людей и суммарную массу людей и инструмента в люльке.</li>
<li>Для обеих машин пришлите после заявки схему въезда и фото площадки. Если место для стоянки одно, сообщите порядок работ и время освобождения проезда.</li></ul>
<p>Обозначения 25 т и 28 м сами по себе не подтверждают пригодность техники. Диспетчер проверит параметры конкретных машин, наличие и стоимость по адресу.</p>
<p><a href="/blog/kran-dlya-ustanovki-bilborda/">Замена рекламного щита</a> · <a href="/uslugi/montazh-metallokonstrukciy/">Монтаж металлоконструкций</a> · <a href="/blog/kran-dlya-montazha-opor-osveshheniya/">Установка опор освещения</a></p>"""


def fields():
    html = f'''<div id="pair-budget" data-crane="{CRANE}" data-lift="{LIFT}" style="scroll-margin-top:100px">
      <h3>Расчёт двух машин</h3>
      <div class="field"><label for="pair-place">Город, адрес и въезд</label>
      <input class="input ym-disable-keys" id="pair-place" maxlength="180" data-lift-detail="Место работ"></div>'''
    for key, name, rate in [('crane', 'Автокран 25 т', CRANE), ('lift', 'Автовышка 28 м', LIFT)]:
        html += f'''
      <h4>{name} · {rub(rate)} за 8 ч</h4>
      <div class="field"><label for="{key}-days">Число смен</label>
      <input class="input" id="{key}-days" type="number" min="1" max="60" value="1" required data-lift-detail="{name}, смен"></div>
      <div class="field"><label for="{key}-time">Дата и время выезда</label>
      <input class="input ym-disable-keys" id="{key}-time" maxlength="130" data-lift-detail="{name}, график"></div>
      <div class="field"><label for="{key}-trip">Подача за все выезды, ₽</label>
      <input class="input ym-disable-keys" id="{key}-trip" type="text" maxlength="9" inputmode="numeric" pattern="[0-9]+" placeholder="Уточнить" data-lift-detail="{name}, вся подача (₽)"></div>'''
    return html + '''
      <p id="pair-total" aria-live="polite"></p>
      <input id="pair-result" type="hidden" data-lift-detail="Предварительный расчёт">
      <small>Суммы за подачу берутся из ваших данных. Наличие и итоговую цену подтвердит диспетчер.</small></div>'''


def enhance(path, doc):
    if path == FILE:
        doc = insert(doc, '<div class="field" style="margin-top:12px"><label for="f-comment">', fields())
        return insert(doc, '</body>', '<script src="/assets/two-machines.js?v=1"></script>')
    related = {
        'avtokrany/25-tonn/index.html': ('chto-soobschit-dlya-raschyota', 'Если бригада работает на высоте,'),
        'avtovyshki/28-metrov/index.html': ('dlya-kakih-rabot-podhodit', 'Если для подъёма конструкции нужен ещё и кран,'),
        'uslugi/montazh-metallokonstrukciy/index.html': ('kak-oformit-vedomost-podyomov', 'Если для каркаса подходят дорожный кран 25 т и вышка 28 м,'),
    }
    if path in related:
        anchor, intro = related[path]
        doc = insert(doc, f'<h2 id="{anchor}"',
                     f'<p>{intro} <a href="{URL}">рассчитайте аренду автокрана и автовышки на одном объекте</a>. '
                     f'За одну смену каждой машины по 8 часов получится {BOTH} без подачи. Можно указать разные даты и число смен.</p>')
    return doc
