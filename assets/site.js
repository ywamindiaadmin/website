/* ywamindia.org: menus, contact forms and motion (reveals, parallax, 3D tilt, sticky header). No libraries. */
(function () {
  'use strict';
  // ---- phone menu
  var btn = document.querySelector('.menu-btn'), menu = document.getElementById('mobile-menu');
  function setMenu(open) {
    if (!menu) return;
    menu.hidden = !open; btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    document.body.style.overflow = open ? 'hidden' : '';
    if (open) { var f = menu.querySelector('.menu-close'); if (f) f.focus(); } else if (btn) btn.focus();
  }
  if (btn) btn.addEventListener('click', function () { setMenu(true); });
  if (menu) {
    menu.querySelector('.menu-close').addEventListener('click', function () { setMenu(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) setMenu(false); });
  }
  // ---- mark the menu item of the page you're on
  Array.prototype.forEach.call(document.querySelectorAll('.nav a.nav-item, .mnav a.nav-item'), function (a) {
    var p = a.pathname.replace(/\/?$/, '/'), here = location.pathname.replace(/\/?$/, '/');
    if (!a.classList.contains('nav-cta') && (p === here || (p.length > 1 && here.indexOf(p) === 0) || (a.getAttribute('href').slice(-1) === '/' && p === here))) a.classList.add('on');
  });
  // ---- menu folders: open on click/tap too (hover already works with a mouse)
  Array.prototype.forEach.call(document.querySelectorAll('.nav-folder > .nav-item'), function (b) {
    b.addEventListener('click', function () {
      var f = b.parentNode, open = !f.classList.contains('open');
      Array.prototype.forEach.call(document.querySelectorAll('.nav-folder.open'), function (o) { if (o !== f) { o.classList.remove('open'); o.firstChild.setAttribute('aria-expanded', 'false'); } });
      f.classList.toggle('open', open); b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
  document.addEventListener('click', function (e) {
    if (!e.target.closest || e.target.closest('.nav-folder')) return;
    Array.prototype.forEach.call(document.querySelectorAll('.nav .nav-folder.open'), function (o) { o.classList.remove('open'); o.firstChild.setAttribute('aria-expanded', 'false'); });
  });
  // ---- contact forms: sent through the site's admin service, which emails the team
  var service = document.body.getAttribute('data-form-service') || '';
  Array.prototype.forEach.call(document.querySelectorAll('form[data-form]'), function (form) {
    var msg = form.querySelector('.form-msg'), sendBtn = form.querySelector('button[type=submit]');
    function say(t, bad) { msg.textContent = t; msg.className = 'form-msg' + (bad ? ' bad' : ''); }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var fields = {}, missing = null;
      Array.prototype.forEach.call(form.querySelectorAll('input, textarea'), function (el) {
        if (el.name === 'website') return;
        if (el.required && !el.value.trim() && !missing) missing = el;
        if (el.type === 'email' && el.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value) && !missing) missing = el;
        fields[el.name] = el.value.trim();
      });
      if (missing) { say('Please fill in “' + (missing.name || 'this field') + '”.', true); missing.focus(); return; }
      if (!service) { say('Sorry, this form isn’t connected yet. Please email us instead.', true); return; }
      sendBtn.disabled = true; say('Sending…');
      fetch(service.replace(/\/$/, '') + '/form', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, referrerPolicy: 'no-referrer',
        body: JSON.stringify({ form: form.getAttribute('data-form'), page: location.pathname, fields: fields, website: (form.querySelector('[name=website]') || {}).value || '' })
      }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        form.reset(); say(form.getAttribute('data-thanks') || 'Thank you!');
      }).catch(function () {
        say('Sorry, that didn’t send. Please try again in a minute, or email us.', true);
      }).then(function () { sendBtn.disabled = false; });
    });
  });

  // ---- motion: reveals, parallax, 3D tilt, sticky header, progress bar, back-to-top
  var root = document.documentElement, body = document.body;
  var editing = /[?&]edit=1/.test(location.search);
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches;
  var head = document.querySelector('.head'), bar = document.querySelector('.progress'), toTop = document.querySelector('.to-top');
  var hero = document.querySelector('.home main > .sec:first-child');
  var intros = document.querySelectorAll('main > .sec-intro');
  if (editing) root.classList.add('is-editing');
  if (toTop) toTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); });

  var anim = !editing && !reduce && 'IntersectionObserver' in window;
  if (anim) {
    root.classList.add('motion');
    // reveal blocks as they scroll into view; columns in a row follow one another
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -2% 0px', threshold: 0 });
    Array.prototype.forEach.call(document.querySelectorAll('main .b, main .card, .post-title, .post-share, .post-nav'), function (el) {
      if (el.closest('.sec-intro')) return;
      if (el.classList.contains('b-spacer')) return;
      var col = el.closest('.col'), d = 0;
      if (col && col.parentNode) d = Array.prototype.indexOf.call(col.parentNode.children, col) * 0.09;
      if (el.classList.contains('card')) d = (Array.prototype.indexOf.call(el.parentNode.children, el) % 4) * 0.09;
      if (d) el.style.setProperty('--d', Math.min(d, 0.45) + 's');
      el.classList.add('rv'); io.observe(el);
    });
    // safety net: never leave anything hidden (printing, odd browsers)
    window.addEventListener('beforeprint', function () { Array.prototype.forEach.call(document.querySelectorAll('.rv'), function (el) { el.classList.add('in'); }); });

    // page headers: a slowly turning 3D globe on the home page, floating shapes on the others (decoration only);
    // they and the words move a little with the mouse
    Array.prototype.forEach.call(intros, function (sec) {
      var deco = document.createElement('div');
      deco.setAttribute('aria-hidden', 'true');
      if (sec === hero) {
        deco.className = 'globe';
        var rings = '';
        for (var i = 0; i < 12; i++) rings += '<i style="transform:rotateY(' + (i * 15) + 'deg)"></i>';
        [-60, -30, 0, 30, 60].forEach(function (a) {
          var r = Math.cos(a * Math.PI / 180), z = Math.sin(a * Math.PI / 180) * 50;
          rings += '<i class="lat" style="transform:rotateX(90deg) translateZ(' + z.toFixed(1) + '%) scale(' + r.toFixed(3) + ')"></i>';
        });
        [[0, 0, 50], [70, 20, 50], [150, -35, 50], [230, 40, 50], [300, -10, 50]].forEach(function (d) {
          rings += '<b style="transform:rotateY(' + d[0] + 'deg) rotateX(' + d[1] + 'deg) translateZ(min(310px, 31vw))"></b>';
        });
        deco.innerHTML = '<div class="globe-in"><div class="globe-spin">' + rings + '</div></div>';
        var cue = document.createElement('span'); cue.className = 'scroll-cue'; cue.setAttribute('aria-hidden', 'true'); sec.appendChild(cue);
      } else {
        deco.innerHTML = '<span class="orb o1"></span><span class="orb o2"></span><span class="orb o3"></span>';
        deco.style.cssText = 'position:absolute;inset:0;z-index:1;pointer-events:none';
      }
      sec.insertBefore(deco, sec.querySelector('.sec-in'));
      if (finePointer) sec.addEventListener('pointermove', function (e) {
        var r = sec.getBoundingClientRect();
        sec.style.setProperty('--mx', (((e.clientX - r.left) / r.width - 0.5) * 2).toFixed(3));
        sec.style.setProperty('--my', (((e.clientY - r.top) / r.height - 0.5) * 2).toFixed(3));
      });
    });

    // numbers in a header (COVID-19 page) count up once; they always end on the exact text
    Array.prototype.forEach.call(document.querySelectorAll('.sec-intro .row .b-text h2'), function (h) {
      var txt = h.textContent, m = txt.match(/^(\D*)([\d,]+)(\D*)$/);
      if (!m) return;
      var end = parseInt(m[2].replace(/,/g, ''), 10), comma = m[2].indexOf(',') > -1, t0 = null;
      function fmt(n) { var s = String(n); return comma ? s.replace(/\B(?=(\d{3})+(?!\d))/g, ',') : s; }
      function step(t) {
        if (t0 === null) t0 = t;
        var k = Math.min(1, (t - t0) / 1600), e = 1 - Math.pow(1 - k, 3);
        h.textContent = k < 1 ? m[1] + fmt(Math.round(end * e)) + m[3] : txt;
        if (k < 1) requestAnimationFrame(step);
      }
      h.textContent = m[1] + '0' + m[3];
      setTimeout(function () { requestAnimationFrame(step); }, 350);
    });

    // 3D tilt (mouse and trackpad only): photos in columns tilt alone; photo cards, posters, coloured tiles and project
    // cards tilt as a whole, with their words floating above the photo
    if (finePointer) {
      var tiltable = document.querySelectorAll('main .row .b-image.lay-inline img, main .b-image.lay-card, main .b-image.lay-poster, main .b-text.tile, main .card');
      Array.prototype.forEach.call(tiltable, function (el) {
        var t = el;
        if (el.tagName === 'IMG') {
          if (el.closest('.sec-img')) return;
          t = document.createElement('span'); t.className = 'tilt' + (/\.png($|\?)/i.test(el.currentSrc || el.src) ? '' : ' boxy');
          el.parentNode.insertBefore(t, el); t.appendChild(el);
        } else t.classList.add('tilt', el.classList.contains('tile') ? 'flat' : 'glare');
        var frame = el.tagName === 'IMG' && el.closest('.framed');
        var max = el.tagName === 'IMG' ? 7 : el.classList.contains('card') ? 5 : 9;
        t.addEventListener('pointermove', function (e) {
          var r = t.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
          t.classList.add('on');
          t.style.setProperty('--ry', ((x - 0.5) * max * 2).toFixed(2) + 'deg');
          t.style.setProperty('--rx', ((0.5 - y) * max * 2).toFixed(2) + 'deg');
          t.style.setProperty('--gx', (x * 100).toFixed(1) + '%');
          t.style.setProperty('--gy', (y * 100).toFixed(1) + '%');
          if (frame) { frame.style.setProperty('--rx', t.style.getPropertyValue('--rx')); frame.style.setProperty('--ry', t.style.getPropertyValue('--ry')); }
        });
        t.addEventListener('pointerleave', function () {
          t.classList.remove('on'); t.style.setProperty('--rx', '0deg'); t.style.setProperty('--ry', '0deg');
          if (frame) { frame.style.setProperty('--rx', '0deg'); frame.style.setProperty('--ry', '0deg'); }
        });
      });
    }
  }

  // one scroll handler, run once per frame
  var bands = anim ? Array.prototype.slice.call(document.querySelectorAll('.sec-img > .bg')) : [];
  var ticking = false, stuckAt = head && !head.classList.contains('over') ? 240 : 320;
  function frame() {
    ticking = false;
    var y = window.pageYOffset || root.scrollTop, vh = window.innerHeight, max = root.scrollHeight - vh;
    if (bar) bar.style.setProperty('--p', max > 0 ? Math.min(1, y / max).toFixed(4) : 0);
    body.classList.toggle('stuck', y > stuckAt);
    body.classList.toggle('show-top', y > vh * 1.2);
    if (head) head.classList.toggle('scrolled', y > 24);
    if (!anim) return;
    bands.forEach(function (img) {
      var r = img.parentNode.getBoundingClientRect();
      if (r.bottom < -50 || r.top > vh + 50) return;
      var p = (r.top + r.height / 2 - vh / 2) / (vh + r.height);   // -0.5 … 0.5 while on screen
      img.style.setProperty('--py', (p * -14).toFixed(2) + '%');
    });
    if (hero) {
      var k = Math.min(1, y / (vh * 0.85));
      hero.style.setProperty('--hero-o', (1 - k * 0.9).toFixed(3));
      hero.style.setProperty('--hero-y', (k * 90).toFixed(1) + 'px');
    }
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  frame();
})();
