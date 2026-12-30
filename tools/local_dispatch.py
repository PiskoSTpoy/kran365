"""Local order forms, warehouse access and loading equipment in the Moscow region."""

CALL = '''<a href="tel:+79055535869" style="white-space:nowrap"><strong>+7 (905) 553-58-69</strong></a>'''

CRANE = '''<h3 id="razgruzka-vashutinskoe">Когда подавать автокран на Вашутинское шоссе</h3>
<p>У «Севертранса» на Вашутинском шоссе два разных графика. <a href="https://www.severtrans.ru/contacts/svh-himki-vashutinskoe-shosse/">Склад временного хранения в доме 20, корпус 1</a> работает ежедневно с 08:00 до 20:00. Если разгрузку начнут в 15:00, до закрытия останется пять часов. Чтобы использовать все восемь часов смены в пределах этого графика, начать нужно не позднее полудня.</p>
<p><a href="https://www.severtrans.ru/contacts/skladskoy-kompleks-klassa-a-novaya-ploshchadka/">Склад во владении 35, строение 1</a> работает круглосуточно. У ворот есть площадки с регулируемой высотой. Спросите у получателя, можно ли выгрузить товар через ворота силами склада. Если груз нужно снять сверху, согласуйте открытую площадку и время допуска крана.</p>
<p><a href="#order" data-local-mode="crane" data-class="25">Запросить расчёт для автокрана 25 т на смену</a></p>'''

LIFT = '''<h3 id="svetilniki-zavodskaya">Как заказать автовышку для замены светильников на Заводской улице</h3>
<p>У <a href="https://asgard-himki.ru/">индустриального парка «АСГАРД»</a> в Химках три выезда. Уточните у принимающей стороны, через какой КПП впустят вышку. Отметьте на схеме корпус, места установки светильников и расстояние от стоянки до фасада.</p>
<p><a href="https://asgard-himki.ru/uslugi/">Служба эксплуатации парка</a> исключает высотные электромонтажные работы из услуги подключения к сети. КРАН365 предоставляет вышку с оператором. Электриков и допуск на объект согласуйте отдельно.</p>
<p><a href="#order" data-local-mode="lift">Запросить автовышку в Химках</a> · <a href="/uslugi/avtovyshka-dlya-zameny-svetilnikov/">Как выбрать вышку для замены светильников</a></p>'''

FORM = '''<p class="order-fallback"><a href="https://yandex.ru/business/widget/request/company/70687106645" target="_blank" rel="noopener noreferrer">Оставить заявку через Яндекс</a> без мессенджера. В комментарии укажите технику, адрес и дату. Если выбираете этот способ, форму ниже заполнять не нужно.</p>'''

CSS = '''<style>
#brick-rows {scroll-margin-top:90px}
.brick-grid,.brick-actions {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,235px),1fr));gap:12px}
.brick-grid fieldset {min-width:0;border:1px solid var(--line);border-radius:16px;padding:14px;display:grid;gap:10px}
.brick-grid legend {font-weight:700;padding:0 6px}
.brick-grid .field {min-width:0}
.brick-grid .field label {color:var(--ink-2)}
#brick-result,#brick-preview {white-space:pre-line;overflow-wrap:anywhere;margin:12px 0}
.brick-actions button,#brick-summary button {white-space:normal;justify-content:center;padding:13px 16px}
#brick-summary {min-width:0;padding:12px;border:1px solid var(--line);border-radius:12px}
#brick-summary a {text-decoration:underline}
</style>'''

SUMMARY = '''    <div id="brick-summary" tabindex="-1" hidden>
      <strong>Разгрузка кирпича в заявке</strong>
      <div id="brick-preview"></div>
      <input type="hidden" class="ym-disable-keys" id="brick-data" autocomplete="off">
      <div class="brick-actions"><a href="#brick-rows">Изменить ряды</a>
      <button type="button" class="btn btn--ghost" id="brick-remove">Убрать из заявки</button></div>
    </div>'''

TRUCK_LINK = '''<li>Для выгрузки через верх в Химках <a href="/geo/himki/#razgruzka-vashutinskoe">проверьте время работы склада на Вашутинском шоссе</a> и согласуйте место установки крана.</li>'''

def insert(doc, anchor, html):
    if doc.count(anchor) != 1:
        raise ValueError(f"Expected a unique location for {anchor}")
    return doc.replace(anchor, html + anchor)


def apply(path, doc):
    if path == "uslugi/razgruzka-fur/index.html":
        return insert(doc, "<li>Если склад берёт на себя часть работ", TRUCK_LINK)
    if path not in ("geo/balashiha/index.html", "geo/himki/index.html"):
        return doc
    if path == "geo/balashiha/index.html":
        doc = insert(doc, "</head>", CSS + "\n")
        doc = insert(doc, '    <output id="local-total"', SUMMARY + "\n")
        doc = insert(doc, "</body>", '<script src="/assets/brick-rows.js?v=1"></script>\n')
    else:
        doc = doc.replace("<p>Укажите технику, адрес и дату работ.</p>", "")
        for anchor, section, title in (
            ("podacha-tehniki-v-himkah", "svetilniki-zavodskaya", "Замена светильников на Заводской улице"),
            ("tehnika-dlya-etih-zadach", "razgruzka-vashutinskoe", "Разгрузка на Вашутинском шоссе"),
        ):
            doc = insert(doc, f'<li><a href="#{anchor}">', f'<li><a href="#{section}">{title}</a></li>')
        doc = insert(doc, '<h3 id="storona-fasada">', "\n" + LIFT + "\n")
        doc = insert(doc, '<h2 id="tehnika-dlya-etih-zadach">', "\n" + CRANE + "\n")
        doc = doc.replace('<p class="lead">Позвоните в КРАН365 по номеру +7 (905) 553-58-69.', '<p class="lead">Позвоните в КРАН365 по номеру ' + CALL + '.')
        doc = doc.replace('<div>Телефон КРАН365 — +7 (905) 553-58-69.', '<div>Телефон КРАН365 — ' + CALL + '.')
    return insert(doc, '  <form class="form" id="orderForm"', '  ' + FORM + "\n")
