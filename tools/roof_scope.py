"""Уточнение состава сметы на подъём оборудования на кровлю."""

FILE = "uslugi/podem-na-kryshu/index.html"
ARTICLE = "blog/ppr-na-kran-kto-sostavlyaet/index.html"

SCENARIO = """<p id="smeta-na-dokumenty"><strong>Как сравнить сметы, если часть документов уже готова?</strong> Например, для подъёма чиллера у вас есть схема строповки, а проект производства работ (ППР) ещё предстоит подготовить. Попросите каждого подрядчика указать отдельно стоимость работы крана и стоимость подготовки только недостающего документа. Сравните и сроки. Если управляющая компания ждёт документы к 12 мая, а подъём назначен на 16 мая, в <a href="#f-roof-docs">заявке на расчёт</a> укажите обе даты в разных полях.</p>"""

REFERENCE = """<p id="ppr-na-krovle">Если планируете поднять чиллер на крышу, в <a href="/uslugi/podem-na-kryshu/#smeta-na-dokumenty">заявке на подъём оборудования на кровлю</a> отметьте, что уже готово. Для недостающих документов можно запросить стоимость и срок подготовки отдельно от работы крана.</p>"""

FIELDS = """<fieldset class="ym-hide-content" style="margin-top:12px">
      <legend>ППР и схема строповки (необязательно)</legend>
      <div class="field">
        <label for="f-roof-docs">Что уже готово?</label>
        <select id="f-roof-docs" class="input" style="scroll-margin-top:120px" data-lift-detail="Документы к подъёму">
          <option value="">Не указывать</option>
          <option>Готов только ППР</option>
          <option>Готова только схема строповки</option>
          <option>Оба документа готовы</option>
          <option>Оба документа готовятся</option>
          <option>Пока ничего не готово</option>
        </select>
      </div>
      <div class="field" style="margin-top:10px">
        <label for="f-roof-docs-quote">По каким документам запросить стоимость и срок подготовки?</label>
        <select id="f-roof-docs-quote" class="input" data-lift-detail="Прошу уточнить стоимость и срок подготовки">
          <option value="">Без запроса</option>
          <option value="ППР">Только ППР</option>
          <option value="схемы строповки">Только схема строповки</option>
          <option value="ППР и схемы строповки по отдельности">ППР и схема строповки</option>
        </select>
      </div>
      <div class="field" style="margin-top:10px">
        <label for="f-roof-docs-by">К какой дате нужны документы?</label>
        <input id="f-roof-docs-by" class="input" type="text" maxlength="100" placeholder="Например, к 12 мая" autocomplete="off" data-lift-detail="Срок передачи документов">
      </div>
    </fieldset>"""


def _before(doc, marker, snippet):
    if doc.count(marker) != 1:
        raise ValueError(f"Не найден единственный маркер для блока о ППР: {marker}")
    return doc.replace(marker, snippet + marker)


def enhance(doc, rel_path):
    if rel_path == ARTICLE and 'id="ppr-na-krovle"' not in doc:
        return _before(doc, '<h2 id="chastye-voprosy">', REFERENCE)
    if rel_path == FILE:
        if 'id="smeta-na-dokumenty"' not in doc:
            doc = _before(doc, '<h3 id="raschet-smen-na-obekte">', SCENARIO)
        if 'id="f-roof-docs"' not in doc:
            marker = '<details class="ym-hide-content" style="margin-top:12px">\n      <summary>Доставка, доступ на кровлю и вывоз</summary>'
            doc = _before(doc, marker, FIELDS)
    return doc
