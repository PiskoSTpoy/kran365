<section hidden id="short-order" class="price-terms" aria-labelledby="short-title">
  <h4 id="short-title">Сравнить почасовую оплату и смену с подачей</h4>
  <p>Сравните два предложения за один день на одинаковых условиях по НДС. Для почасовой оплаты укажите единую цену часа. Если час подачи входит в минимум, учтите его в часах только один раз. В рублях добавьте только подачу сверх тарифа.</p>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,225px),1fr));align-items:end;gap:12px">
    <label>Работа на объекте, ч<input class="input" style="scroll-margin-block:100px 160px" type="number" inputmode="numeric" id="short-hours" min="1" max="24" value="2"></label>
    <label>Минимум, ч (4 для примера)<input class="input" style="scroll-margin-block:100px 160px" type="number" inputmode="numeric" id="short-min" min="1" max="24" value="4"></label>
    <label>Из минимума на подачу, ч<input class="input" style="scroll-margin-block:100px 160px" type="number" inputmode="numeric" id="short-road" min="0" max="24" value="0"></label>
    <label>Цена часа, ₽<input class="input" style="scroll-margin-block:100px 160px" type="number" inputmode="numeric" id="short-rate" min="1" max="1000000"></label>
    <label>Подача сверх часового тарифа, ₽<input class="input" style="scroll-margin-block:100px 160px" type="number" inputmode="numeric" id="short-delivery" min="0" max="10000000" placeholder="0, если включена"></label>
    <label>Смена с подачей и переработкой, ₽<input class="input" style="scroll-margin-block:100px 160px" type="number" inputmode="numeric" id="short-shift" min="1" max="10000000"></label>
  </div>
  <p>Для сменного тарифа введите полную сумму за тот же объём работы. Если цена переработки неизвестна, уточните её до сравнения. Для разных ставок и нескольких дней <a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">сравните сметы по графику</a>.</p>
  <p id="short-result" role="status" aria-atomic="true" style="font-weight:700;margin-top:14px"></p>
</section>
<script defer src="/assets/short-order.js?v=3"></script>
<p>Чтобы <a href="#f-lift-window">уточнить минимальный заказ</a>, укажите график работы, например «разгрузка с 10 до 12». В полях подачи укажите адрес въезда, дату и время прибытия машины. Цены из сравнения в заявку не переносятся.</p>
