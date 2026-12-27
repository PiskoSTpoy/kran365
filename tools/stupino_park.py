"""Уточнение площадки при совпадающих адресах в Ступине и Шматове."""


def section(cranes, lifts):
    return """
<section id="industrialnaya">
<h2>Куда подать технику на Индустриальную, владение 4</h2>
<p>В Ступинском округе одного названия улицы и номера владения мало.
В <a href="https://stupinoadm.ru/export/sites/stupinoadm/ekonomika/.galleries/files/investitsionnyj-profil-gorodskogo-okruga-stupino.pdf#page=27">инвестиционном профиле округа</a>
для парка «Ступино-1» указан город Ступино. В <a href="https://gdpquadrat.com/contacts/">контактах «Ступино Квадрат»</a>
тот же адрес со строением 1 относится к деревне Шматово. Рабочий въезд уточните у получателя груза.</p>
<p>У одного из зданий <a href="https://indparks.ru/catalog/industrialnyy-park-stupino-11645792174/?sphrase_id=6593">парка «Ступино-1»</a>
пять доков под общим навесом и семь промышленных ворот. Для разгрузки автокраном отметьте на схеме док и место фуры.
Для автовышки укажите, с какой стороны навеса находится точка работ и на сколько метров он выступает.</p>
<div id="st-choice" hidden>
<label for="st-park">На какую площадку нужна техника?</label>
<select class="input" id="st-park" autocomplete="off">
<option value="">Выберите площадку</option>
<option value="city">Ступино · «Ступино-1»</option>
<option value="village">Шматово · «Ступино Квадрат»</option>
<option value="other">Другой объект</option>
</select>
<p id="st-help" role="status">Выберите место, затем технику. Уже выбранные классы и сроки сохранятся.</p>
<div class="st-actions" role="group" aria-label="Выбрать технику и перейти к заявке">
<button type="button" data-st-machine="crane" disabled>Автокран</button>
<button type="button" data-st-machine="lift" disabled>Автовышка</button>
<button type="button" data-st-machine="both" disabled>Обе машины</button>
</div>
</div>
<p>В <a href="#order">заявке</a> укажите корпус или участок предприятия, КПП и время въезда.
Если машины едут к разным воротам, добавьте номер для каждой в комментарии.</p>
</section>"""
