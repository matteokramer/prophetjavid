// Prophet Javid, site v1.
// The preview is one page with several views: the address hash picks the view.
// On the real site every view is its own page, so there is nothing to switch.
(function () {
  var root = document.documentElement;
  var views = Array.prototype.slice.call(document.querySelectorAll('.view'));

  if (views.length > 1) {
    root.classList.add('js');
    var names = views.map(function (v) { return v.id.replace(/^v-/, ''); });
    var first = true;
    var show = function () {
      var want = (location.hash || '').replace(/^#/, '');
      if (names.indexOf(want) === -1) want = 'home';
      views.forEach(function (v) { v.classList.toggle('on', v.id === 'v-' + want); });
      document.querySelectorAll('.bar nav a').forEach(function (a) {
        var target = (a.getAttribute('href') || '').replace(/^#/, '');
        var teaPage = document.getElementById('v-' + want);
        var inTeas = target === 'teas' && teaPage && teaPage.hasAttribute('data-tea');
        if (target === want || inTeas) a.setAttribute('aria-current', 'page');
        else a.removeAttribute('aria-current');
      });
      if (!first) window.scrollTo(0, 0);
      first = false;
    };
    window.addEventListener('hashchange', show);
    show();
  }

  // catalogue filter
  var buttons = document.querySelectorAll('.filters button');
  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.getAttribute('data-f');
      buttons.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      document.querySelectorAll('.cat li').forEach(function (li) {
        var fam = li.getAttribute('data-family');
        var pic = li.getAttribute('data-pic');
        li.hidden = !(f === 'all' || f === fam || (f === 'pic' && pic === 'yes'));
      });
    });
  });
})();
