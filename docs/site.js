const menu = document.querySelector('#menu');
const navigation = document.querySelector('#navigation');
const more = navigation.querySelector('details');

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  navigation.classList.toggle('open', open);
  if (!open) more.open = false;
}

menu.addEventListener('click', () => setMenu(!navigation.classList.contains('open')));
document.addEventListener('click', event => {
  if (!more.contains(event.target)) more.open = false;
  if (!event.target.closest('header')) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  if (more.open) {
    more.open = false;
    more.querySelector('summary').focus();
  } else if (navigation.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});
document.querySelector('header').addEventListener('focusout', event => {
  if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) setMenu(false);
});

// Preserve bookmarks to the original single-page sections.
const oldSections = {
  '#research': 'research.html', '#skills': 'skills.html', '#publications': 'publications.html',
  '#background': 'about.html', '#meetings': 'conferences.html', '#contact': 'contact.html'
};
function followBookmark() {
  if (document.body.classList.contains('index') && Object.hasOwn(oldSections, location.hash)) {
    location.replace(oldSections[location.hash]);
  }
}
followBookmark();
window.addEventListener('hashchange', followBookmark);

// Use the existing counter once per page load on the public site only.
if (location.hostname === 'shi30.github.io') {
  const counter = document.querySelector('#counter') || new Image();
  const src = counter.dataset.src || 'https://s05.flagcounter.com/count2/XavC/bg_FFFFFF/txt_000000/border_CCCCCC/columns_2/maxflags_10/viewers_0/labels_1/pageviews_1/flags_0/percent_0/';
  counter.addEventListener('load', () => { counter.hidden = false; });
  counter.src = src;
}

const dialog = document.querySelector('dialog');
if (dialog && dialog.showModal) {
  document.querySelectorAll('figure > a').forEach(link => {
    link.addEventListener('click', event => {
      event.preventDefault();
      const image = dialog.querySelector('img');
      image.src = link.href;
      image.alt = link.querySelector('img').alt;
      dialog.querySelector('p').textContent = link.parentElement.querySelector('figcaption p')?.textContent || image.alt;
      dialog.showModal();
    });
  });
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
}
