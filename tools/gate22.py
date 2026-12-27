"""Сравнение параметров въезда с транспортными габаритами одной вышки 22 м."""


def section():
    return """
<h2 id="proezd-22">Пройдёт ли автовышка 22 м через ворота?</h2>
<p>Если от земли до перекладины ворот <strong>3,4 м</strong>, для ПСС-131.22Э не хватает 10 см по высоте. Другая вышка с той же рабочей высотой 22 м может иметь иные габариты.</p>
<p>У <a href="https://www.nzsa.ru/catalog/avtovyshki/avtogidropodemnik_pss_131_22e_na_baze_gaz_s41r33/" style="color:#913707">ПСС-131.22Э на ГАЗ C41R33 в каталоге НЗСА</a> длина, ширина и высота в транспортном положении составляют 7,70 × 2,50 × 3,50 м. Опорный контур 5000 × 3700/3900 мм относится к месту установки за воротами.</p>
<p>В описании завод указывает полную массу 8400 кг, в таблице той же модели — 8700 кг. Сравнение учитывает обе цифры. Точную массу можно сверить по документам конкретной машины.</p>
<div id="g22-panel" class="ym-hide-content" hidden>
  <p id="g22-help">Укажите ширину в самом узком месте и высоту до нижнего края перекладины или арки. Для массы нужен лимит на весь автомобиль. Если известна только нагрузка на ось, оставьте поле пустым.</p>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,185px),1fr));gap:12px;align-items:end">
    <div class="field">
      <label for="g22-width">Ширина проезда, м</label>
      <input class="input ym-disable-keys" id="g22-width" inputmode="decimal" autocomplete="off" placeholder="Например, 3" aria-describedby="g22-help">
    </div>
    <div class="field">
      <label for="g22-height">Высота проезда, м</label>
      <input class="input ym-disable-keys" id="g22-height" inputmode="decimal" autocomplete="off" placeholder="Например, 3,4" aria-describedby="g22-help">
    </div>
    <div class="field">
      <label for="g22-mass">Допустимая полная масса, т</label>
      <input class="input ym-disable-keys" id="g22-mass" inputmode="decimal" autocomplete="off" placeholder="Например, 8" aria-describedby="g22-help">
    </div>
  </div>
  <p id="g22-result" role="status" aria-atomic="true" class="ym-hide-content" style="padding:12px 16px;background:#f1f5f9;border-radius:12px">Для сравнения достаточно одного значения.</p>
  <div style="display:flex;gap:10px;flex-wrap:wrap">
    <button id="g22-apply" type="button" class="btn btn--primary" style="background:#983d00;white-space:normal" disabled>Добавить условия в заявку</button>
    <button id="g22-clear" type="button" class="btn btn--ghost" style="white-space:normal">Убрать и очистить</button>
  </div>
  <p id="g22-next" hidden><a href="#order">Перейти к заявке с условиями въезда</a></p>
</div>
<p>Сравнение не учитывает поворот перед воротами, уклон и выступы. Возможность въезда зависит от маршрута и габаритов выбранной машины.</p>
"""
