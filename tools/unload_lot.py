"""Ведомость для разгрузки, отдельно от расчёта массы с оснасткой."""
from html import escape

PAG, CURB, RING = ["skolko-vesit-plita-pag-14-kakoy-kran-nuzhen","skolko-vesit-bortovoy-kamen-kakoy-kran-nuzhen","skolko-vesit-kolco-kolodca-ks-kakoy-kran-nuzhen"]
DATA = {
    PAG: (
        "Сколько весят четыре плиты ПАГ-14 при разгрузке с фуры",
        "Четыре ПАГ-14 по 4 200 кг весят 16 800 кг. При разгрузке в штабель по одной плите это четыре подъёма по 4,2 т без оснастки. Если три плиты ПАГ-14 и одна ПАГ-18, партия весит 18 т, а самая тяжёлая плита весит 5,4 т.",
        [('ПАГ-14', 4200), ('ПАГ-18', 5400)],
        ['С машины в штабель', 'С машины на место укладки', 'Из штабеля на место укладки'],
        '<a href="https://lenbet.ru/plity-aerodromnye-pag-14-pag-18/">Ленинградский бетонный завод</a> приводит массу обеих марок. Для нескольких фур укажите число плит на каждой и интервалы прибытия. Если нужна укладка, <a href="/uslugi/ukladka-dorozhnyh-plit-avtokranom/">сравните работу с машины и через склад</a>.',
        'График машин', 'Например, по 4 плиты в 9 и 12 часов'),
    CURB: (
        "Сколько весит поддон из 18 дорожных бордюров БР100.30.15",
        "Для 18 камней БР100.30.15 МЖБИ-17 указывает 1 800 кг, а SteinRus для бордюра 100.30.15 указывает 1 790 кг. Десять поддонов по этим данным весят соответственно 18 т и 17,9 т. Уточните у поставщика массу брутто, чтобы не прибавить вес тары дважды.",
        [('БР100.30.15, поддон МЖБИ-17', 1800), ('Бордюр 100.30.15, поддон SteinRus', 1790)],
        ['Разгрузка поддонов с машины', 'Перестановка поддонов на участке'],
        'Сверьте упаковку с карточкой <a href="https://mgbi-17.ru/product/bortovoj-kamen-br-100-30-15/">МЖБИ-17</a> или <a href="https://steinrus.ru/catalog/bordyurniy-kamen/bordur-doroznui/bordyur-dorozhnyy-100.30.15-seryy_00-00001102">SteinRus</a>. Введите число поддонов каждого вида. Если масса отличается, замените значение в строке нужного поставщика.',
        'Где поставить поддоны', 'Например, у ворот или вдоль проезда'),
    RING: (
        "Сколько весит комплект из пяти колец КС 15-9, днища и крышки",
        "Пять колец КС 15-9 по 1 000 кг, днище ПН-15 массой 950 кг и плита перекрытия 1 ПП 15-1 массой 680 кг весят 6 630 кг. Для перевозки за один рейс грузоподъёмности кузова 5 т не хватит. При поштучной подаче самый тяжёлый элемент весит 1 т без оснастки.",
        [('КС 10-9', 600), ('КС 15-9', 1000), ('КС 20-9', 1470), ('ПН-15', 950), ('1 ПП 15-1', 680)],
        ['Только выгрузка на участке', 'Подача в котлован с машины', 'Подача в котлован с участка'],
        'Массы взяты из <a href="https://zavodksm.ru/upload/medialibrary/351/n6ilqkc4yujd2zrt8kgjykr93r3z90m3.pdf#page=4">прайса завода КСМ, стр. 4</a>. У разных заводов масса одной марки может отличаться. Днище и перекрытие в примере относятся к серии 15. Для другого комплекта сверьте марки по проекту.',
        'Глубина котлована и условия подъезда', 'Например, глубина 3 м, въезд через ворота'),
}
FILES = {f'blog/{slug}/index.html' for slug in DATA}


def panel(slug, price):
    title, summary, rows, modes, source, label, hint = DATA[slug]
    opts = ''.join(f'<option>{escape(mode)}</option>' for mode in modes)
    unit = 'Поддонов' if slug == CURB else 'Штук'
    fields = ''.join(f"""
      <div data-lot-row="{name}" style="min-width:0">
        <strong>{name}</strong>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
          <label class="field" style="min-width:0">{unit}<input class="input ym-disable-keys" inputmode="numeric" maxlength="5" placeholder="0" aria-label="{name} — количество"></label>
          <label class="field" style="min-width:0">Кг за единицу<input class="input ym-disable-keys" inputmode="decimal" maxlength="9" placeholder="{kg}" aria-label="{name} — масса в кг"></label>
        </div>
      </div>""" for name, kg in rows)
    return f"""
    <h2 id="raschet-partii" style="scroll-margin-top:105px">{title}</h2>
    <p>{summary}</p><p>{source}</p>
    <section aria-label="Расчёт партии" id="lot-panel" hidden><div class="price-terms">
      <h3>Расчёт партии для заказа крана</h3>
      <p>Заполните количество только для нужных строк. Без массы из накладной расчёт использует значение из подсказки в поле веса.</p>
      <div class="ym-hide-content">{fields}
        <label class="field">Задача<select id="lot-mode" class="input">{opts}</select></label>
        <label class="field">{label}<input class="input ym-disable-keys" id="lot-note" placeholder="{hint}" maxlength="140"></label>
        <p id="lot-result" aria-live="polite"></p>
        <button type="button" class="btn btn--primary" id="lot-transfer" disabled>Добавить в заявку</button>
      </div>
    </div></section>
    <p>Для расчёта аренды в Москве и области укажите адрес, время, вылет от оси поворота крана до груза и до места подачи. Массу оснастки указывают вместе с грузом за один подъём. Диспетчер проверит модель по грузовой характеристике.</p>
    <p>Если подходит <a href="/avtokrany/25-tonn/">дорожный автокран 25 т</a>, ставка за 8 часов с машинистом и топливом составляет {price}. Подача крана, перевозка груза и услуги монтажников в ставку не входят. <a href="#order">Уточнить стоимость с подачей</a>.</p>
    """


DETAIL = """<div id="lot-preview" hidden><div class="field">
        <label for="lot-brief">Партия и задача</label>
        <textarea class="input ym-disable-keys" data-lift-detail="Партия и задача" id="lot-brief" rows="5" readonly></textarea>
        <a href="#raschet-partii">Изменить расчёт</a>
        <button type="button" id="lot-remove">Убрать расчёт из заявки</button>
      </div></div>"""
