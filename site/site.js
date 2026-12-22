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
        var shot = p.getAttribute('data-phone');
        if (shot) { var i = document.getElementById(shot); i.src = 'img/' + b.getAttribute('data-img') + '.png'; i.alt = 'Mockup of the ' + b.innerHTML + ' screen'; }
      };
    });
  });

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
