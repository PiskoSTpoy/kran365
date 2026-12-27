// Подсказки для известных адресов со старым путём статьи перед ссылкой.
// Не перенаправляем посетителя и не подставляем в страницу текст из URL.
(() => {
  'use strict';
  const parts = location.pathname.match(/^\/blog\/([a-z0-9-]+)\/([a-z0-9-]+(?:\/[a-z0-9-]+)*)\/?$/);
  if (!parts) return;
  const paths = {
    "tablichka-na-krane-fnp-461-chto-proverit-pri-priemke": [
      "blog/pri-kakom-vetre-nelzya-rabotat-kranom",
      "blog/ppr-na-kran-kto-sostavlyaet",
      "blog/stropy-kak-chasto-osmatrivat-fnp-461-srok-10-dney",
      "blog/kto-otvechaet-za-bezopasnost-raboty-krana-na-obekte",
      "blog/dokumenty-na-avtokran-chto-proverit-pered-arendoy"
    ],
    "kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita": [
      "blog/pri-kakom-vetre-nelzya-rabotat-kranom",
      "blog/razreshenie-na-rabotu-krana-moskva"
    ],
    "order-oati-na-zemlyanye-raboty-moskva-ekskavator": [
      "blog/vyvoz-grunta-kak-schitat",
      "ekskavatory"
    ],
    "skolko-vesit-plita-perekrytiya-pk-kakoy-kran-nuzhen": [
      "blog/skolko-vesit-plita-pag-14-kakoy-kran-nuzhen",
      "avtokrany"
    ],
    "skolko-vesit-bortovoy-kamen-kakoy-kran-nuzhen": [
      "blog/skolko-vesit-plita-pag-14-kakoy-kran-nuzhen",
      "avtokrany"
    ],
    "skolko-vesit-dorozhnaya-plita-2p30-18-30-kakoy-kran-nuzhen": [
      "bortovye-dlinnomery",
      "avtokrany/25-tonn"
    ],
    "betononasos-ili-kran-s-badey": [
      "avtobetononasosy",
      "blog/kak-vybrat-avtobetononasos-dlina-strely",
      "avtokrany/25-tonn",
      "avtobetonosmesiteli",
      "bashennye-krany"
    ],
    "avtokran-25-ili-32-tonny": [
      "avtokrany/32-tonn",
      "avtokrany/25-tonn",
      "blog/arenda-avtokrana-50-tonn"
    ],
    "kran-u-teplotrassy-ohrannaya-zona": [
      "avtokrany/50-tonn",
      "blog/kran-u-lep-ohrannaya-zona",
      "blog/podgotovka-ploshchadki",
      "blog/kran-u-gazoprovoda-ohrannaya-zona",
      "blog/razreshenie-na-rabotu-krana-moskva"
    ],
    "skolko-vesit-zhelezobetonnaya-svaya-kakoy-kran-nuzhen": [
      "bortovye-dlinnomery",
      "avtokrany/32-tonn",
      "blog/kak-vybrat-strop-dlya-krana",
      "blog/gruzovaya-harakteristika-avtokrana"
    ],
    "skolko-vesit-plita-pag-14-kakoy-kran-nuzhen": [
      "avtokrany/25-tonn",
      "blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen",
      "bortovye-dlinnomery",
      "blog/gruzovaya-harakteristika-avtokrana"
    ],
    "mini-pogruzchik-ili-frontalnyy-pogruzchik": [
      "blog/vyvoz-grunta-kak-schitat",
      "blog/teleskopicheskiy-ili-vilochnyy-pogruzchik",
      "mini-pogruzchiki"
    ],
    "dokumenty-na-avtokran-chto-proverit-pered-arendoy": [
      "blog/stropalshik-i-takelazh",
      "blog/ppr-na-kran-kto-sostavlyaet",
      "blog/zayavki-na-tehniku-teryayutsya-v-chatah",
      "blog/propusk-avtokrana-v-moskvu-mkad-ttk",
      "blog/dogovor-arendy-spectehniki-s-ekipazhem"
    ],
    "pri-kakom-vetre-nelzya-rabotat-kranom": [
      "blog/arenda-krana-zimoy",
      "avtokrany",
      "blog/prostoy-tehniki-na-obekte-kto-platit",
      "blog/rabochiy-lyulki-avtovyshki-udostoverenie"
    ],
    "kran-na-gazone-moskva-shtraf": [
      "avtokrany",
      "blog/gruzovaya-harakteristika-avtokrana",
      "blog/podgotovka-ploshchadki"
    ],
    "teleskopicheskiy-ili-vilochnyy-pogruzchik": [
      "vilochnye-pogruzchiki",
      "teleskopicheskie-pogruzchiki",
      "blog/razgruzka-fury-manipulyatorom",
      "frontalnye-pogruzchiki"
    ]
  };
  const titles = {
    "/avtobetononasosy/": "Автобетононасос 24–52 м — аренда в Москве",
    "/avtobetonosmesiteli/": "Автобетоносмеситель 2–12 м³ — аренда в Москве",
    "/avtokrany/": "Аренда автокрана в Москве и области",
    "/avtokrany/25-tonn/": "Аренда автокрана 25 тонн в Москве",
    "/avtokrany/32-tonn/": "Аренда автокрана 32 тонны в Москве",
    "/avtokrany/50-tonn/": "Аренда автокрана 50 тонн в Москве",
    "/bashennye-krany/": "Аренда башенного крана в Москве и области",
    "/blog/arenda-avtokrana-50-tonn/": "Когда нужен автокран 50 тонн: модели и вылет",
    "/blog/arenda-krana-zimoy/": "Аренда автокрана зимой в Москве: подача, погода и смета",
    "/blog/dogovor-arendy-spectehniki-s-ekipazhem/": "Договор аренды спецтехники с экипажем: что проверить перед подписанием",
    "/blog/dokumenty-na-avtokran-chto-proverit-pered-arendoy/": "Какие документы на автокран проверить перед арендой?",
    "/blog/gruzovaya-harakteristika-avtokrana/": "Грузовая характеристика автокрана: как её читать и не ошибиться",
    "/blog/kak-vybrat-avtobetononasos-dlina-strely/": "Как выбрать автобетононасос: длина стрелы и подача",
    "/blog/kak-vybrat-strop-dlya-krana/": "Какой строп выбрать для подъёма груза краном?",
    "/blog/kran-u-gazoprovoda-ohrannaya-zona/": "Кран у газопровода: охранная зона и согласование работ",
    "/blog/kran-u-lep-ohrannaya-zona/": "Кран у ЛЭП: охранная зона и минимальные расстояния до проводов",
    "/blog/kto-otvechaet-za-bezopasnost-raboty-krana-na-obekte/": "Кто отвечает за безопасность при аренде крана: арендодатель или заказчик?",
    "/blog/podgotovka-ploshchadki/": "Как подготовить площадку к приезду крана",
    "/blog/ppr-na-kran-kto-sostavlyaet/": "Что такое ППР на кран и кто его составляет",
    "/blog/pri-kakom-vetre-nelzya-rabotat-kranom/": "При какой скорости ветра нельзя работать краном?",
    "/blog/propusk-avtokrana-v-moskvu-mkad-ttk/": "Нужен ли автокрану пропуск для въезда в Москву?",
    "/blog/prostoy-tehniki-na-obekte-kto-platit/": "Простой крана или манипулятора на объекте: кто платит и сколько это стоит",
    "/blog/rabochiy-lyulki-avtovyshki-udostoverenie/": "Рабочий люльки автовышки: удостоверение и допуск при аренде",
    "/blog/razgruzka-fury-manipulyatorom/": "Разгрузка фуры манипулятором: как заказать и из чего складывается цена",
    "/blog/razreshenie-na-rabotu-krana-moskva/": "Как получить разрешение на работу крана в Москве: ППР и наряд-допуск",
    "/blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/": "Сколько весит блок ФБС и какой кран нужен для монтажа фундамента?",
    "/blog/skolko-vesit-plita-pag-14-kakoy-kran-nuzhen/": "Сколько весит плита ПАГ-14 и какой кран нужен для укладки?",
    "/blog/stropalshik-i-takelazh/": "Стропальщик и такелаж: кто отвечает за строповку груза на объекте",
    "/blog/stropy-kak-chasto-osmatrivat-fnp-461-srok-10-dney/": "Как часто осматривать стропы на кране: сроки по ФНП № 461",
    "/blog/teleskopicheskiy-ili-vilochnyy-pogruzchik/": "Телескопический или вилочный погрузчик: что взять в аренду?",
    "/blog/vyvoz-grunta-kak-schitat/": "Вывоз грунта: как посчитать объём и не переплатить",
    "/blog/zayavki-na-tehniku-teryayutsya-v-chatah/": "Почему заявки на технику теряются в чатах — и как ускорить согласование",
    "/bortovye-dlinnomery/": "Бортовые длинномеры 8–13,6 м, до 20 тонн — аренда",
    "/ekskavatory/": "Аренда экскаватора с оператором в Москве и области",
    "/frontalnye-pogruzchiki/": "Аренда фронтального погрузчика",
    "/mini-pogruzchiki/": "Аренда мини-погрузчика",
    "/teleskopicheskie-pogruzchiki/": "Аренда телескопического погрузчика",
    "/vilochnye-pogruzchiki/": "Вилочные погрузчики 1,5–5 тонн — аренда"
  };
  const [, parent, suffix] = parts;
  if (!Object.prototype.hasOwnProperty.call(paths, parent) || !paths[parent].includes(suffix)) return;
  const target = '/' + suffix + '/';
  if (!titles[target]) return;
  const link = document.getElementById('suggestion');
  link.textContent = titles[target];
  link.href = target;
  link.hidden = false;
  document.getElementById('missing').textContent = 'В ссылке соединились два адреса. Возможно, вы искали эту страницу.';
  document.querySelector('.b404__links .primary').className = 'ghost';
})();
