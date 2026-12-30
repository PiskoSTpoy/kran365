"""Optional facade work points for the equipment request form."""


def fields():
    return """
    <div id="ac-points" class="field ym-disable-keys">
      <div id="ac-list" class="field">
        <fieldset data-ac-point style="min-width:0;border:0;padding:0;margin:0">
          <legend style="font-weight:700;margin-bottom:8px">Точка 1</legend>
          <div class="form__row">
            <div class="field">
              <label for="ac-1-level">Этаж или высота точки</label>
              <input class="input ym-disable-keys" id="ac-1-level" data-lift-detail="Точка 1, этаж или высота" maxlength="60" placeholder="5-й этаж или 16 м">
            </div>
            <div class="field">
              <label for="ac-1-operation">Что делает бригада</label>
              <select class="input ym-disable-keys" id="ac-1-operation" data-lift-detail="Точка 1, работа">
                <option value="">Выберите</option>
                <option>Снятие</option>
                <option>Установка</option>
                <option>Обслуживание</option>
              </select>
            </div>
            <div class="field">
              <label for="ac-1-count">Количество блоков</label>
              <input class="input ym-disable-keys" id="ac-1-count" data-lift-detail="Точка 1, количество блоков" inputmode="numeric" maxlength="5">
            </div>
            <div class="field">
              <label for="ac-1-mass">Масса одного блока, кг</label>
              <input class="input ym-disable-keys" id="ac-1-mass" data-lift-detail="Точка 1, масса одного блока (кг)" inputmode="decimal" maxlength="15">
            </div>
            <div class="field">
              <label for="ac-1-offset">От стоянки вышки до точки по горизонтали, м</label>
              <input class="input ym-disable-keys" id="ac-1-offset" data-lift-detail="Точка 1, от стоянки вышки по горизонтали (м)" inputmode="decimal" maxlength="15">
            </div>
            <div class="field">
              <label for="ac-1-duration">Работа бригады на этой точке, мин</label>
              <input class="input ym-disable-keys" id="ac-1-duration" data-lift-detail="Точка 1, работа бригады (мин)" inputmode="numeric" maxlength="5" placeholder="На все блоки, например 90">
            </div>
            <div hidden><button class="btn btn--ghost" type="button" id="ac-1-remove" aria-label="Удалить точку 1">Удалить точку</button></div>
          </div>
        </fieldset>
      </div>
      <div hidden><button class="btn btn--ghost" type="button" id="ac-add" aria-controls="ac-list">Добавить точку</button></div>
      <div class="field">
        <label for="ac-extra">Въезд, установка и перестановки техники, ожидание и выезд на всём объекте, мин</label>
        <input class="input ym-disable-keys" id="ac-extra" data-lift-detail="Въезд, установка и перестановки техники, ожидание и выезд (мин)" inputmode="numeric" maxlength="5" placeholder="Суммарно за весь выезд">
      </div>
      <output id="ac-time" aria-live="polite" aria-atomic="true"></output>
      <small>План по вашим данным. Подбор техники и расчёт цены выполняются отдельно.</small>
    </div>"""
