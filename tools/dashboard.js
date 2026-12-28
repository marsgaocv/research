/* Small conveniences. The pages read the same without this file. */
(function () {
  'use strict';
  var all = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };

  // Formulas. KaTeX is only on pages that have some.
  if (window.katex) all('.tex').forEach(function (el) {
    window.katex.render(el.textContent, el, { displayMode: el.hasAttribute('data-display'), throwOnError: false });
  });

  // Mark the part being read in the contents.
  var links = all('.toc a'), nav = document.querySelector('.toc'), bar = nav.querySelector('ol'), current;
  var parts = links.map(function (a) { return document.getElementById(decodeURIComponent(a.hash.slice(1))); });
  function mark() {
    var at = -1, atEnd = window.innerHeight + window.pageYOffset >= document.documentElement.scrollHeight - 2;
    var narrow = window.innerWidth < 1320;
    parts.forEach(function (el, i) {
      if (narrow && !links[i].offsetParent) return;          // the bar lists sections only
      if (el && (atEnd || el.getBoundingClientRect().top < window.innerHeight * 0.3)) at = i;
    });
    if (links[at] === current) return;
    if (current) { current.classList.remove('here'); current.removeAttribute('aria-current'); }
    current = links[at];
    if (!current) return;
    current.classList.add('here');
    current.setAttribute('aria-current', 'true');
    // Keep the marked entry visible without moving the page.
    var a = current.getBoundingClientRect(), b = nav.getBoundingClientRect();
    if (narrow) bar.scrollLeft += a.left - b.left - 40;
    else if (a.top < b.top || a.bottom > b.bottom) nav.scrollTop += a.top - b.top - b.height / 3;
  }
  var waiting = false;
  function soon() { if (!waiting) { waiting = true; requestAnimationFrame(function () { waiting = false; mark(); }); } }
  window.addEventListener('scroll', soon, { passive: true });
  window.addEventListener('resize', soon);
  mark();

  // Open a fold when a link leads to it or into it.
  function reveal() {
    var el = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1))), start = el;
    if (!el) return;
    for (; el; el = el.parentElement) if (el.tagName === 'DETAILS') el.open = true;
    start.scrollIntoView();
  }
  window.addEventListener('hashchange', reveal);
  reveal();

  // Show the runs of one figure.
  all('.filter').forEach(function (box) {
    box.hidden = false;
    box.addEventListener('click', function (e) {
      var pick = e.target.getAttribute('data-figure'), group = null;
      if (pick === null) return;
      all('button', box).forEach(function (b) { b.setAttribute('aria-pressed', b === e.target); });
      all('tbody tr', box.parentElement).forEach(function (row) {
        if (row.classList.contains('group')) { group = row; group.hidden = true; return; }
        row.hidden = pick !== '' && row.getAttribute('data-figures').split(' ').indexOf(pick) < 0;
        if (row.querySelector('.run > span > b')) group = null;      // a run on its own ends the group
        if (!row.hidden && group) group.hidden = false;
      });
    });
  });
})();
