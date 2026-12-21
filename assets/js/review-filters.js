// Only hide/show existing static cards. Article content never depends on JavaScript.
const filterForm = document.querySelector('.review-filters');
const searchInput = document.querySelector('#review-search');
const yearInput = document.querySelector('#review-year');
const resultStatus = document.querySelector('#review-results');
const reviewCards = [...document.querySelectorAll('[data-review]')];
const yearGroups = [...document.querySelectorAll('[data-year-group]')];

if (filterForm && searchInput && yearInput && resultStatus) {
  function applyFilters() {
    const query = searchInput.value.trim().toLocaleLowerCase();
    const year = yearInput.value;
    let count = 0;
    reviewCards.forEach(card => {
      const matches = card.dataset.title.includes(query) &&
        (year === 'all' || (year === 'unverified'
          ? card.dataset.dateStatus === 'unverified'
          : card.dataset.year === year));
      card.hidden = !matches;
      if (matches) count += 1;
    });
    yearGroups.forEach(group => {
      group.hidden = ![...group.querySelectorAll('[data-review]')].some(card => !card.hidden);
    });
    resultStatus.textContent = count === 0
      ? 'No reviews match your search.'
      : `${count} ${count === 1 ? 'review' : 'reviews'} shown.`;
  }
  filterForm.hidden = false;
  resultStatus.hidden = false;
  filterForm.addEventListener('submit', event => event.preventDefault());
  searchInput.addEventListener('input', applyFilters);
  yearInput.addEventListener('change', applyFilters);
  filterForm.addEventListener('reset', () => {
    searchInput.value = '';
    yearInput.value = 'all';
    applyFilters();
  });
  applyFilters();
}
