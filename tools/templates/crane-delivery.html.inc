<div class="delivery" hidden id="kk-delivery">
  <div class="field">
    <label for="kk-mode">Как учесть подачу и возврат</label>
    <select class="input" id="kk-mode">
      <option value="">Уточнить подачу</option>
      <option value="flat">За весь заказ</option>
      <option value="km">Оплата за километр</option>
    </select>
  </div>
  <div class="field" id="kk-flat-panel" hidden>
    <label for="kk-flat">Сумма всех выездов и возвратов, ₽</label>
    <input class="input" id="kk-flat" inputmode="decimal">
  </div>
  <div id="kk-km-panel" hidden>
    <p>Укажите оплачиваемые километры за один выезд по вашей смете. Если обратный путь не оплачивается, введите 0. Для разных маршрутов используйте общую сумму за заказ.</p>
    <div class="price-terms__cols">
      <div class="field"><label for="kk-out">К объекту, км</label><input class="input" id="kk-out" inputmode="decimal"></div>
      <div class="field"><label for="kk-back">Обратно, км</label><input class="input" id="kk-back" inputmode="decimal"></div>
      <div class="field"><label for="kk-rate">Ваша ставка, ₽/км</label><input class="input" id="kk-rate" inputmode="decimal"></div>
      <div class="field"><label for="kk-trips">Выездов за весь заказ</label><input class="input" id="kk-trips" inputmode="numeric"></div>
    </div>
    <small>Число выездов укажите отдельно, даже если кран остаётся на объекте.</small>
  </div>
  <div role="status" aria-atomic="true">
    <p id="kk-travel"></p>
    <strong id="kk-total"></strong>
  </div>
</div>
<p><a href="#order" id="kk-request">Перенести в заявку</a></p>
<div><button type="button" id="kk-print" class="btn btn--ghost" hidden>Распечатать расчёт или сохранить в PDF</button></div>
<small>Ориентир по ставке класса. Условия подачи, ожидание и дополнительные работы согласуем отдельно.</small>
