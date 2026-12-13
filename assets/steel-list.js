// Локальная ведомость для сметы. Сеть и постоянное хранилище не используются.
(function () {
  'use strict';
  const list = document.getElementById('steel-list');
  const form = document.getElementById('orderForm');
  if (!list || !form) return;

  const template = list.querySelector('template');
  const labels = Array.from(template.content.querySelectorAll('label span'), el => el.textContent);
  const rows = list.querySelector('[data-rows]');
  const summary = list.querySelector('[data-summary]');
  const undo = list.querySelector('[data-undo]');
  const add = list.querySelector('[data-add]');
  let removed;

  const preview = document.createElement('details');
  const title = document.createElement('summary');
  const detail = document.createElement('textarea');
  detail.readOnly = true;
  detail.rows = 6;
  detail.className = 'input';
  detail.setAttribute('aria-label', 'Перечень позиций для расчёта');
  detail.setAttribute('data-lift-detail', 'Ведомость подъёмов');
  const edit = document.createElement('a');
  edit.href = '#vedomost';
  edit.textContent = 'Изменить ведомость';
  preview.append(title, detail, edit);
  form.querySelector('#f-comment').closest('.field').after(preview);

  function values() {
    return Array.from(rows.children, row =>
      Array.from(row.querySelectorAll('input'), el => el.value.trim())
    ).filter(row => row.some(Boolean));
  }

  function sync() {
    const filled = values();
    const text = filled.map((row, i) => {
      const fields = row.map((v, j) => v ? labels[j] + ' — ' + v : '').filter(Boolean);
      return (i + 1) + ') ' + fields.join(' · ');
    }).join('\n');
    if (text !== detail.value) {
      detail.value = text;
      detail.dispatchEvent(new Event('input', { bubbles: true }));
    }
    preview.hidden = !text;
    title.textContent = 'Ведомость в заявке (' + filled.length + ')';
    const status = text ? 'Позиций в заявке — ' + filled.length : 'Можно скачать пустой шаблон.';
    if (summary.textContent !== status) summary.textContent = status;
  }

  function refresh() {
    Array.from(rows.children).forEach((row, i) => {
      row.querySelector('legend').textContent = 'Позиция ' + (i + 1);
      row.querySelector('button').setAttribute('aria-label', 'Убрать строку ' + (i + 1));
    });
    undo.style.display = removed ? '' : 'none';
    undo.hidden = !removed;
    sync();
  }

  function appendRow() {
    const row = template.content.querySelector('fieldset').cloneNode(true);
    row.querySelector('button').addEventListener('click', () => {
      removed = { row, next: row.nextElementSibling };
      row.remove();
      refresh();
      undo.focus();
    });
    rows.append(row);
    refresh();
    return row;
  }

  rows.addEventListener('input', sync);
  add.addEventListener('click', () => appendRow().querySelector('input').focus());
  undo.addEventListener('click', () => {
    const { row, next } = removed;
    rows.insertBefore(row, next);
    removed = null;
    refresh();
    row.querySelector('input').focus();
  });

  function csvCell(value) {
    // Значения из полей открываются в таблицах как текст, а не формулы.
    const safe = /^[=+@\-\t\r\n]/.test(value) ? "'" + value : value;
    return '"' + safe.replace(/"/g, '""') + '"';
  }

  list.querySelector('[data-save]').addEventListener('click', () => {
    const data = values();
    if (!data.length) data.push(labels.map(() => ''));
    const csv = [labels, ...data].map(row => row.map(csvCell).join(';')).join('\r\n');
    const url = URL.createObjectURL(new Blob(['\uFEFF', csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'kran365-vedomost.csv';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  });

  appendRow();
  list.hidden = false;
})();
