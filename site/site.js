// ES5 on purpose: the phones the apps are for can run it too.
(function () {
  function each(list, f) { for (var i = 0; i < list.length; i++) f(list[i], i); }
  function all(q, r) { return (r || document).querySelectorAll(q); }
  function toggle(el, name, on) { if (on) el.classList.add(name); else el.classList.remove(name); }

  // Pivots: the buttons show the element their data-show names, and hide the others.
  each(all('.pivot'), function (p) {
    var buttons = all('button', p);
    each(buttons, function (b) {
      b.onclick = function () {
        each(buttons, function (o) {
          var on = o === b;
          toggle(o, 'on', on);
          o.setAttribute('aria-pressed', on ? 'true' : 'false');
          toggle(document.getElementById(o.getAttribute('data-show')), 'hide', !on);
        });
        p.scrollLeft = b.offsetLeft - buttons[0].offsetLeft;   // a tab cut off by the edge slides into view
        var shot = p.getAttribute('data-phone');
        if (shot) { var i = document.getElementById(shot); i.src = 'img/' + b.getAttribute('data-img') + '.png'; i.alt = 'Mockup of the ' + b.innerHTML + ' screen'; }
      };
    });
  });

  // The tabs in the bar light up for the section on screen, and move into view on a narrow one.
  var bar = document.querySelector('.tabs'), tabs = all('a', bar), now = 0;
  function mark() {
    var n = 0, end = window.pageYOffset + window.innerHeight >= document.documentElement.scrollHeight - 2;
    each(tabs, function (t, i) {
      if (i && (end || document.getElementById(t.getAttribute('href').slice(1)).getBoundingClientRect().top <= 140)) n = i;
    });
    if (n === now) return;
    toggle(tabs[now], 'on', false);
    toggle(tabs[n], 'on', true);
    now = n;
    bar.scrollLeft = n ? tabs[n].offsetLeft - tabs[0].offsetLeft : 0;
  }
  window.addEventListener('scroll', mark);
  window.addEventListener('load', mark);
  // The bar is always on screen, so its own anchor would not move the page.
  tabs[0].onclick = function () { window.scrollTo(0, 0); return false; };

  // The play time in the bar and on the big tile counts, as in the app.
  var at = 101, clocks = all('.time');
  setInterval(function () {
    at = at >= 238 ? 0 : at + 1;
    var s = at % 60, text = Math.floor(at / 60) + ':' + (s < 10 ? '0' : '') + s;
    each(clocks, function (c) { c.innerHTML = text; });
  }, 1000);

  // Live tiles turn over one at a time.
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, flips = all('.flip'), turn = 0;
  if (!still && flips.length) setInterval(function () { var f = flips[turn++ % flips.length]; toggle(f, 'on', !f.classList.contains('on')); }, 2600);
})();
