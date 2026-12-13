<div id="cargo-list" class="price-terms" hidden>
<p>Объедините одинаковые места в группы, до 20 групп. Укажите массу одного места с упаковкой в кг. Оснастку для подъёма здесь не учитывайте.</p>
<div data-rows></div>
<template><fieldset><legend>Группа</legend><div class="cargo-grid">
<label>Наименование<input class="input" maxlength="65" placeholder="Например, поддон"></label>
<label>Количество, шт.<input class="input" inputmode="numeric" maxlength="8" placeholder="4"></label>
<label>Масса одного места, кг<input class="input" inputmode="decimal" maxlength="16" placeholder="850"></label>
<label>Длина × ширина × высота, м<input class="input" maxlength="65" placeholder="1,2 × 0,8 × 1"></label>
</div><button type="button">Убрать группу</button></fieldset></template>
<div class="cargo-tools"><button type="button" data-add>Добавить группу</button><button type="button" data-undo hidden>Вернуть группу</button><button type="button" data-example>Показать пример</button><button type="button" data-reset>Очистить</button></div>
<p role="status" aria-atomic="true"></p>
<p data-sample-info hidden>Это пример. Нажмите «Очистить», чтобы ввести свои грузы.</p>
<a href="#order" data-transfer hidden>Перенести список в заявку</a>
<small>После правки списка перенесите его заново. Расчёт не определяет допустимую нагрузку, размеры борта и число рейсов.</small>
</div>