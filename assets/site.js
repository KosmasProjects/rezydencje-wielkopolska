function normalize(value) {
  return value.toLocaleLowerCase('pl').normalize('NFD')
    .replace(/\p{Diacritic}/gu, '').replaceAll('ł', 'l')
    .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
}


const search = document.querySelector('#query');

if (search) {
  const cards = [...document.querySelectorAll('.estate-card')];
  const searchField = document.querySelector('#search-field');
  const filterButtons = [...document.querySelectorAll('[data-filter]')];
  const initialButtons = [...document.querySelectorAll('[data-initial]')];
  const count = document.querySelector('#result-count');
  const empty = document.querySelector('#no-results');
  let kind = 'all';
  let initial = 'all';
  const searchFields = ['search', 'place', 'municipality', 'district'];
  const prefixes = {
    gmina: 'municipality', gm: 'municipality',
    powiat: 'district', pow: 'district',
    miejscowosc: 'place',
  };

  const indexedCards = cards.map(card => ({
    card,
    fields: Object.fromEntries(searchFields.map(field => [field, normalize(card.dataset[field])])),
  }));

  function resultLabel(value) {
    if (value === 1) return '1 rezydencja';
    if (value % 10 >= 2 && value % 10 <= 4 && (value % 100 < 12 || value % 100 > 14)) return `${value} rezydencje`;
    return `${value} rezydencji`;
  }

  function filterCards() {
    const terms = normalize(search.value).split(/\s+/).filter(Boolean);
    const prefix = terms.length > 1 && Object.hasOwn(prefixes, terms[0]) ? prefixes[terms[0]] : null;
    const selectedField = searchField.value;
    const field = selectedField === 'search' && prefix ? prefix : selectedField;
    if (prefix === field) terms.shift();
    let visible = 0;
    for (const {card, fields} of indexedCards) {
      const match = (kind === 'all' || card.dataset.type === kind)
        && (initial === 'all' || card.dataset.letter === initial)
        && terms.every(term => fields[field].includes(term));
      card.hidden = !match;
      if (match) visible++;
    }
    count.textContent = resultLabel(visible);
    empty.hidden = visible !== 0;
  }

  search.form.addEventListener('submit', event => event.preventDefault());
  search.addEventListener('input', filterCards);
  searchField.addEventListener('change', filterCards);
  function bindButtons(buttons, select) {
    for (const button of buttons) {
      button.addEventListener('click', () => {
        select(button);
        for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
        filterCards();
      });
    }
  }

  bindButtons(filterButtons, button => { kind = button.dataset.filter; });
  bindButtons(initialButtons, button => { initial = button.dataset.initial; });
}

for (const gallery of document.querySelectorAll('[data-gallery]')) {
  const views = [...gallery.querySelectorAll('[data-show]')];
  for (const view of views) {
    view.addEventListener('click', () => {
      for (const button of views) {
        const selected = view === button;
        button.setAttribute('aria-pressed', String(selected));
        gallery.querySelector(`#${button.dataset.show}`).hidden = !selected;
      }
    });
  }
}


const regionalSearch = document.querySelector('#regional-search');

if (regionalSearch) {
  const query = document.querySelector('#regional-query');
  const filter = document.querySelector('#regional-filter');
  const count = document.querySelector('#regional-count');
  const rows = [...document.querySelectorAll('.inventory-table tbody tr')].map(row => ({
    row,
    terms: normalize(row.textContent + ' ' + row.closest('section').querySelector('h2').textContent),
  }));

  function filterRows() {
    const terms = normalize(query.value).split(/\s+/).filter(Boolean);
    let visible = 0;
    for (const {row, terms: indexed} of rows) {
      const match = (filter.value === 'all' || filter.value === row.dataset.card)
        && terms.every(term => indexed.includes(term));
      row.hidden = !match;
      if (match) visible++;
    }
    count.textContent = visible === 0 ? 'Brak wyników' : `${visible} w zestawieniu`;
  }

  regionalSearch.addEventListener('submit', event => event.preventDefault());
  query.addEventListener('input', filterRows);
  filter.addEventListener('change', filterRows);
  filterRows();
}
