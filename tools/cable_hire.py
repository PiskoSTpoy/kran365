"""Аренда крана для кабельных барабанов. Общий текст сайта и RSS."""
from html import escape

SLUG = "razgruzka-kabelnogo-barabana-avtokranom"
PRICE_ID = "vedomost-barabanov"


def prices(rates, day, *, article_url=None):
    root = "https://kran365.ru" if article_url else ""
    rub = f"{rates[25]:,}".replace(",", " ")
    text = (
        f'<h2 id="{PRICE_ID}">Сколько стоит разгрузить кабельные барабаны с фуры</h2>'
        f'<p>Если для разгрузки подходит <a href="{root}/avtokrany/25-tonn/">дорожный автокран 25 т</a>, '
        f'его аренда в Москве и Московской области стоит <strong>{rub} ₽ за 8 часов</strong> '
        f'с машинистом и топливом. Подачу считаем отдельно до въезда на объект. '
        f'<a href="{root}/kran365-avtokrany.csv">Прайс КРАН365 от {day}</a>.</p>'
        '<p>Для расчёта заказа укажите время прибытия каждой фуры, место выгрузки и кто предоставит оснастку. '
        'Если барабан нужно установить на стойку для размотки, сообщите об этом при заказе. '
        'Стоимость оснастки, работы стропальщиков и условия ожидания согласуем отдельно.</p>'
        '<h3>Как посчитать массу партии по ведомости</h3>'
        '<p>Например, в кузове два барабана по 1 800 кг и один на 3 200 кг. Общая масса партии — 6 800 кг. '
        'При поштучной разгрузке самый тяжёлый барабан весит 3 200 кг. '
        'Для выбора машины ещё нужны масса оснастки и вылеты при снятии с кузова и установке. '
        'Возможность работы проверяют по грузовой характеристике конкретного крана.</p>'
    )
    if article_url:
        return text + f'<p><a href="{escape(article_url)}#{PRICE_ID}">Посчитать массу партии и запросить стоимость разгрузки</a></p>'
    return text + """
    <div id="cable-sheet" hidden style="max-width:36rem">
      <p>Для каждой группы укажите массу одного барабана с кабелем и упаковкой по документам. Для другой массы добавьте строку.</p>
      <div id="cable-rows"></div>
      <button type="button" id="cable-add" class="btn btn--ghost">Добавить строку</button>
      <p id="cable-result" role="status"></p>
      <a href="#order" id="cable-attach" hidden>Перенести ведомость в заявку</a>
    </div>
    <p><a href="#order" id="cable-skip">Запросить расчёт без ведомости</a></p>"""


def enhance(doc):
    marker = '<div class="field" style="margin-top:12px"><label for="f-comment">'
    if doc.count(marker) != 1 or doc.count("</body>") != 1:
        raise ValueError("Проверьте форму заказа разгрузки барабанов")
    fields = """
    <fieldset style="border:none;padding:0;margin:12px 0;min-width:0">
      <legend>Разгрузка кабельных барабанов</legend>
      <input type="hidden" data-lift-detail="Задача на объекте" value="Разгрузка кабельных барабанов">
      <input type="hidden" id="f-cable-sheet" autocomplete="off" data-lift-detail="Ведомость барабанов">
      <div id="cable-attached" hidden>
        <p id="cable-summary"></p>
        <button type="button" class="btn btn--ghost" id="cable-remove">Убрать ведомость</button>
      </div>
      <a href="#vedomost-barabanov">К расчёту массы партии</a>
    """
    for key, label, hint in (
        ("size", "Диаметр и ширина барабанов", "По номерам из ведомости, мм"),
        ("reach", "Вылет при снятии и установке", "С кузова 6 м, на склад 9 м"),
        ("target", "Куда поставить барабаны", "На склад или на стойку"),
        ("gear", "Кто предоставит оснастку", "Нужна от исполнителя"),
    ):
        fields += (
            f'<div class="field" style="margin-top:10px"><label for="f-cable-{key}">{label}</label>'
            f'<input class="input ym-disable-keys" id="f-cable-{key}" maxlength="200" '
            f'data-lift-detail="{label}" placeholder="{hint}"></div>'
        )
    return (doc.replace(marker, fields.lstrip() + "</fieldset>\n    " + marker)
            .replace("Например, разгрузить фуру", "График фур, условия въезда")
            .replace("</body>", '<script defer src="/assets/cable-hire.js?v=1"></script></body>'))
