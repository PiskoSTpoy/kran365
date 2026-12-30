"""Отдельная разгрузка или отдельный монтаж ранее доставленных блоков."""

STAGE = """<div class="field" style="margin-top:16px">
              <label for="mass-stage">На какие работы нужен автокран?</label>
              <select id="mass-stage" class="input ym-disable-keys" style="scroll-margin-top:120px" aria-describedby="mass-stage-help">
                <option value="both">Разгрузка и монтаж</option>
                <option value="unload">Только разгрузка с машины</option>
                <option value="install">Только монтаж с площадки</option>
              </select>
              <small id="mass-stage-help">Для 20 блоков при поштучной работе нужно 20 подъёмов с машины на площадку и ещё 20 с площадки на фундамент. Выберите один этап, если заказываете кран только на него. При монтаже прямо с машины хватит одного подъёма на блок.</small>
              <small id="mass-unload-hint" hidden>Для разгрузки без монтажа укажите в заявке вылет от стоянки крана к машине и к месту складирования. Сообщите время прибытия и попросите рассчитать минимальную оплату с подачей.</small>
              <small id="mass-install-hint" hidden>Для монтажа уже доставленных блоков укажите вылет к месту складирования и к точкам укладки на фундаменте. Срок аренды выберите только для монтажа.</small>
            </div>
            """

OPTIONS = """
        <option data-stage="unload">Только разгрузка с машины на площадку без монтажа</option>
        <option data-stage="install">Только монтаж с площадки на фундамент, блоки уже выгружены</option>"""


def apply(doc):
    anchor = '<div class="field" style="margin-top:16px">\n              <label for="mass-staged">'
    last = '<option>Часть с машины на фундамент, остальные через площадку</option>'
    if doc.count(anchor) != 1 or doc.count(last) != 1:
        raise ValueError("Проверьте поля расчёта и заявки ФБС")
    return (doc.replace(anchor, STAGE + anchor)
            .replace(last, last + OPTIONS)
            .replace('Как планируете разгружать ФБС?', 'Какие работы с ФБС нужны на объекте?')
            .replace('data-lift-detail="Способ разгрузки ФБС"', 'data-lift-detail="Работы с ФБС"'))
