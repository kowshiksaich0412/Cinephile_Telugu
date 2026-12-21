document.documentElement.classList.add('js');
const toggle = document.querySelector('.menu-toggle');
const links = document.querySelector('#nav-links');
if (toggle && links) {
  toggle.hidden = false;
  toggle.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', String(open));
    links.classList.toggle('is-open', open);
  });
}
const more = document.querySelector('.more');
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    if (more && more.open) { more.open = false; more.querySelector('summary').focus(); }
    else if (toggle && toggle.getAttribute('aria-expanded') === 'true') {
      toggle.setAttribute('aria-expanded', 'false'); links.classList.remove('is-open'); toggle.focus();
    }
  }
});
document.addEventListener('click', event => {
  if (more && !more.contains(event.target)) more.open = false;
});
