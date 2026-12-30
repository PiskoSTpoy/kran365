"""График выездов для запроса договора аренды техники."""
from confirmed_shifts import PRICES, CRANE, LIFT
from local_dispatch import insert

URL = '/dlya-organizaciy/zayavka-k-dogovoru/'
FILE = URL[1:] + 'index.html'
TITLE = 'Договор аренды автовышки и автокрана в Москве — заявка и график'
H1 = 'Заявка к договору аренды автовышки или автокрана'
DESC = ('Скачайте бланк Word или составьте график выездов по Москве и области. Рассчитайте смены и запросите проект договора, смету с подачей и условия оплаты.')
LEAD = ('Чтобы запросить проект договора у КРАН365, укажите технику, адрес въезда, даты и время работы. '
        'Для нескольких объектов составьте один график. Автовышка 28 м стоит 21 300 ₽ за 8 часов, дорожный автокран 25 т — 23 880 ₽. '
        'Работа оператора или машиниста и топливо включены. Подачу согласуем отдельно по каждому адресу.')
FAQ = [
    ('Можно ли получить проект договора на автовышку с оператором до оплаты?',
     'Укажите в заявке, что сначала нужно согласовать проект с отделом закупок. Попросите прислать проект, смету с подачей и порядок оплаты. Срок подготовки и условия диспетчер уточнит в ответе.'),
    ('Как согласовать простой на проходной?',
     'Разделите время въезда, время допуска и начало работы. Попросите указать, с какого момента считают смену, сколько стоит ожидание сверх неё и кто на объекте фиксирует время.'),
    ('Что делать, если вторую машину заказывают на другой день?',
     'Добавьте отдельную строку с её датой, адресом и временем. Согласуйте подачу каждой машины, даже если обе приезжают к одним воротам.'),
    ('Можно ли отправить заявку без реквизитов?',
     'Для предварительного расчёта достаточно описать работы и график. Реквизиты для оформления передайте после согласования условий по выбранному с диспетчером каналу.'),
]


def rub(value):
    return f'{value:,} ₽'.replace(',', ' ')


def editor():
    return f"""
<div id="hire-plan" class="ym-hide-content" hidden data-lift="{PRICES[LIFT]}" data-crane="{PRICES[CRANE]}">
<p>Одна строка — одна машина на одном объекте. Если одна смена проходит по двум адресам, внесите маршрут в одну строку. Не считайте смену дважды. Если нужна повторная подача, включите её в расходы этой строки.</p>
<template id="hp-row">
<fieldset style="min-width:0;margin:16px 0;padding:16px;border:1px solid #9eacba;border-radius:12px">
<legend></legend>
<div class="field"><label>Техника<select class="input" data-key="kind">
<option value="lift">Автовышка 28 м</option>
<option value="crane">Дорожный автокран 25 т</option>
<option value="50">Автокран 50 т</option>
<option value="60">Автокран 60 т</option>
<option value="other">Другая техника по заданию</option>
</select></label></div>
<div class="field"><label>Адрес въезда или маршрут<input class="input ym-disable-keys" maxlength="160" data-key="place" placeholder="Город, улица, ворота или КПП"></label></div>
<div class="field"><label>Даты и часы работы<input class="input ym-disable-keys" maxlength="115" data-key="dates" placeholder="Даты, время въезда и начала работ"></label></div>
<div class="field"><label>Задача и параметры техники<textarea class="input ym-disable-keys" rows="3" maxlength="240" data-key="task"></textarea></label></div>
<div class="field"><label>Смен по 8 часов<input class="input ym-disable-keys" inputmode="numeric" data-key="days" maxlength="3" value="1"></label></div>
<div class="field"><label>Подача и доплаты за все смены этой строки, ₽<input class="input ym-disable-keys" inputmode="numeric" maxlength="9" data-key="trip" placeholder="Уточнить по адресу"></label></div>
<p data-result></p>
<button type="button" class="btn btn--ghost" data-remove>Убрать строку</button>
</fieldset>
</template>
<div id="hp-rows"></div>
<button type="button" id="hp-add" class="btn btn--ghost">Добавить машину или адрес</button>
<p>Если стоимость подачи неизвестна, оставьте поле пустым. Впишите ноль, только если отсутствие доплаты согласовано. При изменении техники, адреса или графика расходы на подачу нужно уточнить заново.</p>
<div class="field"><label for="hp-terms">Вопросы для согласования</label>
<textarea id="hp-terms" class="input ym-disable-keys" rows="3" maxlength="450" placeholder="Срок ответа, условия переноса, пропуск, документы для бухгалтерии"></textarea></div>
<p aria-live="polite" id="hp-total"></p>
<button type="button" id="hp-download" class="btn btn--primary">Скачать заявку в TXT</button>
<button type="button" id="hp-print" class="btn btn--ghost">Распечатать</button>
<p><a href="#order">Проверить и скопировать заявку для диспетчера</a></p>
<p>График уже включён в текст заявки на этой странице. Скачивание и печать не отправляют данные в КРАН365. Не указывайте в графике персональные и банковские реквизиты.</p>
</div>"""


def prose():
    return f"""
<h2 id="blanki">Бланки заявки на технику в Word</h2>
<p>Для согласования одной машины скачайте бланк и передайте его прорабу. Если нужны выезды на разные даты, <a href="#grafik">соберите график ниже</a>. Заявка помогает запросить условия. Обязательства сторон и окончательную стоимость согласовывают отдельно.</p>
<ul><li><a href="/blanki-zayavok/zayavka-na-avtovyshku.docx">Скачать заявку на автовышку с оператором в Word</a> · <a href="/blanki-zayavok/zayavka-na-avtovyshku.pdf">PDF для печати</a></li>
<li><a href="/blanki-zayavok/zayavka-na-avtokran.docx">Скачать заявку на автокран с машинистом в Word</a> · <a href="/blanki-zayavok/zayavka-na-avtokran.pdf">PDF для печати</a></li></ul>
<span id="grafik-25"></span><span id="grafik-50"></span><span id="grafik-60"></span><span id="grafik-28"></span><h2 id="grafik">График выездов и расчёт смен по объектам</h2>
<p>Например, в понедельник кран разгружает оборудование у склада. Во вторник и среду бригада работает с вышки у цеха. У каждой машины свой въезд. До согласования подачи смета выглядит так.</p>
<table><thead><tr><th scope="col">Машина</th><th scope="col">Смены</th><th scope="col">Без подачи</th></tr></thead><tbody>
<tr><td><a href="{CRANE}">Кран 25 т</a></td><td>1 × 8 ч</td><td>{rub(PRICES[CRANE])}</td></tr>
<tr><td><a href="{LIFT}">Вышка 28 м</a></td><td>2 × 8 ч</td><td>{rub(2*PRICES[LIFT])}</td></tr>
<tr><th scope="row">Всего</th><td>3</td><td>{rub(PRICES[CRANE]+2*PRICES[LIFT])}</td></tr>
</tbody></table>
{editor()}
<h2 id="podemnik">Что указать в заявке к договору аренды автовышки</h2>
<p>Укажите высоту рабочей точки, расстояние от места стоянки до фасада, препятствия и общий вес людей с инструментом. Если важна высота пола люльки, укажите её отдельно. Приложите к сообщению фото места установки сбоку.</p>
<p>Для работ с 09:00 до 17:00 попросите указать восемь часов именно на объекте. Если часть смены занята дорогой, <a href="{LIFT}#smena-28">сравните предложение 7+1 с полной сменой</a>.</p>
<h2 id="kran">Что согласовать для аренды автокрана с машинистом</h2>
<p>Укажите массу груза вместе с оснасткой, высоту и вылет при заборе и установке. Если в задании предусмотрен <a href="/avtokrany/50-tonn/">кран 50 т</a> или <a href="/avtokrany/60-tonn/">60 т</a>, попросите отдельно подтвердить комплектацию и стоимость доставки противовеса. Ставка за дорожный кран 25 т к этим машинам не относится.</p>
<h2 id="usloviya">Пример запроса для отдела снабжения</h2>
<blockquote>Просим подготовить проект договора и смету по приложенному графику. Покажите отдельно стоимость смен, подачу по каждому адресу, ожидание на КПП и переработку. Уточните, как учтён НДС, кто подтверждает отработанное время, как перенести выезд и какие документы получим после работ.</blockquote>
<p>Если у заказчика есть своя форма договора, сообщите об этом диспетчеру. Для проверки сумм используйте <a href="/dlya-organizaciy/#nds">перечень вопросов по счёту</a>. Для одновременной работы техники <a href="/uslugi/avtokran-i-avtovyshka/">сравните графики двух машин</a>.</p>"""


def enhance(path, doc):
    if path == FILE:
        doc = insert(doc, '<div class="field" style="margin-top:12px"><label for="f-comment">',
                     '<input type="hidden" id="hp-request" class="ym-disable-keys" data-lift-detail="Заявка к договору">')
        doc = insert(doc, '</head>', '<link rel="stylesheet" href="/assets/hire-print.css?v=1" media="print">')
        return insert(doc, '</body>', '<script src="/assets/hire-request.js?v=1"></script>')
    anchors = {
        'blanki-zayavok/index.html': ('otpravit', 'Если технику нужно подать в разные дни или на разные площадки,'),
        'dlya-organizaciy/index.html': ('proverka', 'Если условия сначала проверяет отдел закупок,'),
        'avtovyshki/28-metrov/index.html': ('chastye-voprosy', 'Если одна бригада работает на нескольких фасадах,'),
        'uslugi/avtokran-i-avtovyshka/index.html': ('kak-podobrat', 'Чтобы передать график обеих машин в отдел снабжения,'),
        'blog/dogovor-arendy-spectehniki-s-ekipazhem/index.html': ('predmet-i-harakteristiki-tehniki', 'Чтобы получить смету на конкретную технику,'),
    }
    for tonnes in (25, 50, 60):
        anchors[f'avtokrany/{tonnes}-tonn/index.html'] = ('chto-soobschit-dlya-raschyota', f'Для согласования аренды автокрана {tonnes} т по датам и объектам')
    if path in anchors:
        anchor, intro = anchors[path]
        suffix = next((f'#grafik-{t}' for t in (25, 50, 60) if path == f'avtokrany/{t}-tonn/index.html'), '')
        if path == 'avtovyshki/28-metrov/index.html':
            suffix = '#grafik-28'
        text = f'<p>{intro} <a href="{URL}{suffix}">составьте заявку к договору аренды</a>. Скачайте график выездов или запросите проект договора со сметой.</p>'
        return insert(doc, f'<h2 id="{anchor}"', text)
    return doc
