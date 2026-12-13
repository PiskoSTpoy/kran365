<form hidden id="wheel-quotes" class="price-terms" aria-label="Сравнение двух смет аренды" novalidate>
  <label>Число смен для сравнения<input id="wheel-shifts" class="input" type="number" min="1" max="365" value="1" required inputmode="numeric"></label>
  <div class="wheel-pair">
    <fieldset>
      <legend>Смета А</legend>
      <label>Смена, ₽<input class="input" type="number" min="1" max="99999999" required inputmode="numeric"></label>
      <label>Разовые расходы, ₽<input class="input" type="number" min="0" max="99999999" required inputmode="numeric"></label>
    </fieldset>
    <fieldset>
      <legend>Смета Б (по желанию)</legend>
      <label>Смена, ₽<input class="input" type="number" min="1" max="99999999" inputmode="numeric"></label>
      <label>Разовые расходы, ₽<input class="input" type="number" min="0" max="99999999" inputmode="numeric"></label>
    </fieldset>
  </div>
  <output aria-live="polite" aria-atomic="true"></output>
  <button class="btn btn--ghost" type="reset">Очистить</button>
  <p>Суммы остаются в калькуляторе. <a href="#order">Запросить расчёт по адресу</a></p>
</form>
