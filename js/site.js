// Prophet Javid, site v2.
// 1. The preview is one file with several views: the address hash picks the view.
//    On the real site every view is its own page, so there is nothing to switch.
// 2. The pre-order: plus and minus next to each tea fill in the slip. The slip writes an
//    email in the visitor's own mail app. Nothing is sent or stored by this page.
(function () {
  var root = document.documentElement;
  root.classList.add('js');
  var all = function (sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); };

  // ---- 1. views (preview only) ----
  var views = all('.view');
  if (views.length > 1) {
    var show = function (first) {
      var want = (location.hash || '').replace(/^#/, '');
      var view = want ? document.getElementById('v-' + want) : null;
      var target = null;
      if (!view && want) {
        target = document.getElementById(want);
        view = target ? target.closest('.view') : null;
        if (target && !view) return;          // a place outside the views (the skip link): leave the view as it is
      }
      if (!view) view = document.getElementById('v-home');
      views.forEach(function (v) { v.classList.toggle('on', v === view); });
      if (target) target.scrollIntoView();
      else if (!first) window.scrollTo(0, 0);
    };
    window.addEventListener('hashchange', function () { show(false); });
    show(true);
    // The preview is shown inside a frame, which cannot leave for another site or open the
    // mail app by itself, so there these links open in a new tab.
    all('a[href^="http"], a[href^="mailto:"]').forEach(function (a) { a.target = '_blank'; a.rel = 'noopener'; });
  }

  // ---- 2. the pre-order ----
  var slip = document.querySelector('.slip');
  if (!slip) return;

  var teas = [];
  var byId = {};
  all('[data-tea]').forEach(function (el) {
    var t = {
      id: el.getAttribute('data-tea'), no: el.getAttribute('data-no'), name: el.getAttribute('data-name'),
      size: el.getAttribute('data-size'), price: Number(el.getAttribute('data-price')),
      color: el.getAttribute('data-color'), qty: 0
    };
    teas.push(t);
    byId[t.id] = t;
  });

  var MAX = 12;
  var mailTo = slip.getAttribute('data-email') || '';
  var lines = slip.querySelector('.slip-lines');
  var empty = slip.querySelector('.slip-empty');
  var totalEl = slip.querySelector('[data-total]');
  var country = document.getElementById('slip-country');
  var msg = slip.querySelector('.slip-msg');
  var send = slip.querySelector('[data-send]');
  var bar = document.querySelector('.orderbar');

  var euro = function (n) { return '\u20AC' + (Math.round(n * 100) % 100 === 0 ? n.toFixed(0) : n.toFixed(2)); };
  var count = function () { return teas.reduce(function (s, t) { return s + t.qty; }, 0); };
  var total = function () { return teas.reduce(function (s, t) { return s + t.qty * t.price; }, 0); };
  var say = function (text) { if (msg) msg.textContent = text; };
  var esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };

  // The order as plain text: what the email says, and what "Copy" copies.
  var orderText = function () {
    var out = ['Hello Prophet Javid,', '', 'I would like to pre-order:', ''];
    teas.forEach(function (t) {
      if (t.qty) out.push(t.qty + ' x ' + t.no + ' ' + t.name + ', ' + t.size + ': ' + euro(t.qty * t.price));
    });
    out.push('', 'Total: ' + euro(total()) + ', including VAT, before postage.');
    if (country && country.value) out.push('Send to: ' + country.value);
    out.push('', 'My name:', 'My address:', '');
    return out.join('\r\n');
  };

  var stepper = function (t) {
    return '<span class="qty" data-for="' + esc(t.id) + '" role="group" aria-label="How many of ' + esc(t.name) + '">' +
      '<button type="button" class="q-minus" aria-label="One less">\u2212</button>' +
      '<output>' + t.qty + '</output>' +
      '<button type="button" class="q-plus" aria-label="One more">+</button></span>';
  };

  var render = function (focusBack) {
    var n = count();
    // the steppers next to the teas
    all('.qty[data-for]').forEach(function (q) {
      if (lines && lines.contains(q)) return;
      var t = byId[q.getAttribute('data-for')];
      if (!t) return;
      q.querySelector('output').textContent = t.qty;
      if (t.qty) q.setAttribute('data-on', ''); else q.removeAttribute('data-on');
    });
    // the slip
    if (lines) {
      lines.innerHTML = teas.filter(function (t) { return t.qty; }).map(function (t) {
        return '<li><span>' + esc(t.no) + '</span><span class="dot" style="--c:' + esc(t.color) + '"></span>' +
          '<span class="nm">' + esc(t.name) + '<small>' + esc(t.size) + ' \u00B7 ' + euro(t.price) + ' each</small></span>' +
          stepper(t).replace('class="qty"', 'class="qty" data-on') +
          '<span class="sub">' + euro(t.qty * t.price) + '</span></li>';
      }).join('');
      lines.hidden = !n;
    }
    if (empty) empty.hidden = !!n;
    if (totalEl) totalEl.textContent = euro(total());
    all('[data-count]').forEach(function (el) { el.textContent = '(' + n + ')'; });
    root.classList.toggle('has-order', n > 0);
    if (send) {
      send.setAttribute('href', 'mailto:' + mailTo + '?subject=' + encodeURIComponent('Pre-order') + '&body=' + encodeURIComponent(orderText()));
    }
    if (bar) {
      bar.querySelector('[data-bar]').textContent = n + (n === 1 ? ' tea' : ' teas') + ' on the slip \u00B7 ' + euro(total());
    }
    if (focusBack) {
      var again = lines && lines.querySelector('.qty[data-for="' + focusBack.id + '"] .' + focusBack.cls);
      if (again) again.focus();
    }
  };

  document.addEventListener('click', function (ev) {
    var b = ev.target.closest ? ev.target.closest('.q-minus, .q-plus') : null;
    if (!b) return;
    var q = b.closest('.qty');
    var t = q && byId[q.getAttribute('data-for')];
    if (!t) return;
    var plus = b.classList.contains('q-plus');
    t.qty = Math.max(0, Math.min(MAX, t.qty + (plus ? 1 : -1)));
    say('');
    // a click inside the slip redraws the slip, so put the cursor back on the same button
    render(lines && lines.contains(b) ? { id: t.id, cls: plus ? 'q-plus' : 'q-minus' } : null);
  });

  if (country) country.addEventListener('change', function () { render(); });

  if (send) send.addEventListener('click', function (ev) {
    if (!count()) { ev.preventDefault(); say('The slip is empty. Add a tea with the + next to it.'); }
    else say('Your mail app should open with the order written out. Nothing is ordered until you send it.');
  });

  var copy = function (text, done) {
    var fallback = function () {
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.left = '-9999px';
      document.body.appendChild(ta); ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta);
      done(ok);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
    } else fallback();
  };

  all('[data-copy]', slip).forEach(function (el) {
    el.addEventListener('click', function (ev) {
      if (!count()) { ev.preventDefault(); say('The slip is empty. Add a tea with the + next to it.'); return; }
      var toInstagram = el.hasAttribute('data-ig');
      copy(orderText(), function (ok) {
        if (toInstagram) say(ok ? 'Copied. Paste it into a message to @' + el.getAttribute('data-ig') + '.' : 'Could not copy it. Write us the numbers of the teas instead.');
        else say(ok ? 'Copied.' : 'Could not copy it here. Select the text in your email instead.');
      });
    });
  });

  // the strip on a phone goes away while the slip itself is on screen
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      root.classList.toggle('at-slip', entries[0].isIntersecting);
    }, { threshold: 0.15 }).observe(slip);

    // mark the tea on screen in the index
    var links = {};
    all('.index a[href^="#"]').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var a = links[en.target.id];
        if (!a) return;
        if (en.isIntersecting) {
          Object.keys(links).forEach(function (k) { links[k].removeAttribute('aria-current'); });
          a.setAttribute('aria-current', 'true');
        }
      });
    }, { rootMargin: '-35% 0px -55% 0px' });
    all('.tea, .more').forEach(function (el) { seen.observe(el); });
  }

  render();
})();
