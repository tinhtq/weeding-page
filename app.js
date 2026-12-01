(function () {
  'use strict';
  // Countdown target: 17/01/2027 (Thành hôn); the 10:00 time is a PLACEHOLDER (Vietnam time). Change this one line.
  var WEDDING = new Date('2027-01-17T10:00:00+07:00');

  var root = document.documentElement;
  root.classList.add('js');
  var $ = function (s) { return document.querySelector(s); };

  /* ---- language ---- */
  var T = {
    vi: { title: 'Quang Tịnh & Mỹ Trâm · Save the date', need: 'Vui lòng điền đầy đủ thông tin được yêu cầu.', ok: 'Cảm ơn bạn! Chúng mình đã nhận được phản hồi.', fail: 'Chưa gửi được. Bạn thử lại sau ít phút nhé.', noconf: 'Biểu mẫu chưa được cấu hình. Vui lòng liên hệ trực tiếp cô dâu chú rể.', sending: 'Đang gửi…', wishOk: 'Cảm ơn lời chúc của bạn!', copied: 'Đã sao chép số tài khoản.', photo: 'Ảnh', married: 'Chúng mình đã về chung một nhà' },
    en: { title: 'Quang Tịnh & Mỹ Trâm · Save the date', need: 'Please fill in the required fields.', ok: 'Thank you! We have your reply.', fail: 'Could not send. Please try again shortly.', noconf: 'This form is not configured yet. Please contact the couple directly.', sending: 'Sending…', wishOk: 'Thank you for your wishes!', copied: 'Account number copied.', photo: 'Photo', married: 'We are married' }
  };
  var btns = document.querySelectorAll('.lang button');
  function lang() { return root.dataset.l; }
  function setLang(l) {
    root.dataset.l = l; root.lang = l;
    btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.set === l)); });
    try { localStorage.setItem('lang', l); } catch (e) {}
    document.title = T[l].title;
  }
  var saved = null;
  try { saved = localStorage.getItem('lang'); } catch (e) {}
  setLang(saved === 'en' ? 'en' : 'vi');
  btns.forEach(function (b) { b.addEventListener('click', function () { setLang(b.dataset.set); }); });

  /* ---- personalised guest name: ?to=Anh%20Minh ---- */
  var to = new URLSearchParams(location.search).get('to');
  if (to) { $('#guest-name').textContent = to.slice(0, 60); $('#guest').hidden = false; }

  /* ---- countdown ---- */
  var cd = ['d', 'h', 'm', 's'].map(function (k) { return $('#cd-' + k); });
  function pad(n) { return n < 10 ? '0' + n : String(n); }
  function tick() {
    var ms = WEDDING - Date.now();
    if (ms <= 0) { cd.forEach(function (el) { el.textContent = '00'; }); return; }
    var s = Math.floor(ms / 1000);
    cd[0].textContent = Math.floor(s / 86400);
    cd[1].textContent = pad(Math.floor(s / 3600) % 24);
    cd[2].textContent = pad(Math.floor(s / 60) % 60);
    cd[3].textContent = pad(s % 60);
  }
  tick(); setInterval(tick, 1000);

  /* ---- music: off by default, starts only on a tap ---- */
  var audio = $('#bgm'), mbtn = $('#music');
  audio.volume = 0.45;
  mbtn.addEventListener('click', function () {
    if (audio.paused) {
      audio.play().then(function () { mbtn.setAttribute('aria-pressed', 'true'); }).catch(function () {});
    } else { audio.pause(); mbtn.setAttribute('aria-pressed', 'false'); }
  });

  /* ---- dock appears after the hero ---- */
  var dock = $('.dock'), hero = $('.hero');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { dock.classList.toggle('on', !es[0].isIntersecting); }, { threshold: 0.15 }).observe(hero);
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  } else {
    dock.classList.add('on');
    document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('in'); });
  }

  /* ---- gentle parallax on the interlude image ---- */
  var inter = $('.interlude'), interImg = inter && inter.querySelector('img');
  if (interImg && !reduce) {
    var ticking = false;
    var move = function () {
      var r = inter.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom > 0 && r.top < vh) {
        var p = (r.top + r.height / 2 - vh / 2) / (vh + r.height);
        interImg.style.transform = 'translate3d(0,' + (p * -14).toFixed(2) + '%,0)';
      }
      ticking = false;
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(move); } }, { passive: true });
    move();
  }

  /* ---- lightbox ---- */
  var links = Array.prototype.slice.call(document.querySelectorAll('#gallery a'));
  var lb = $('#lightbox'), lbImg = $('#lb-img'), lbCount = $('#lb-count'), cur = 0;
  function show(i) {
    cur = (i + links.length) % links.length;
    var a = links[cur];
    lbImg.src = a.getAttribute('href');
    lbImg.alt = a.querySelector('img').alt;
    lbCount.textContent = (cur + 1) + ' / ' + links.length;
  }
  if (lb && typeof lb.showModal === 'function') {
    links.forEach(function (a, i) {
      a.addEventListener('click', function (e) { e.preventDefault(); show(i); lb.showModal(); });
    });
    lb.addEventListener('click', function (e) {
      var act = e.target.closest('[data-lb]');
      if (act) { var k = act.dataset.lb; if (k === 'close') lb.close(); else show(cur + (k === 'next' ? 1 : -1)); }
      else if (e.target === lb) lb.close();
    });
    lb.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') show(cur + 1);
      if (e.key === 'ArrowLeft') show(cur - 1);
    });
    var sx = null;
    lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (sx === null) return;
      var dx = e.changedTouches[0].clientX - sx;
      if (Math.abs(dx) > 40) show(cur + (dx < 0 ? 1 : -1));
      sx = null;
    });
  }

  /* ---- forms ---- */
  var ENDPOINT = (window.SHEETS_ENDPOINT || '').trim();
  // text/plain keeps this a "simple" request, so Apps Script needs no CORS preflight.
  function post(body) {
    return fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (j) { if (!j || !j.ok) throw new Error('rejected'); return j; });
  }
  function invalid(el, bad) { if (bad) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid'); return bad; }

  var rf = $('#rsvp-form'), rs = $('#rsvp-status');
  rf.addEventListener('submit', function (e) {
    e.preventDefault();
    var t = T[lang()], att = rf.querySelector('input[name=attending]:checked');
    var badName = invalid(rf.name, !rf.name.value.trim());
    rs.className = 'status';
    if (badName || !att) {
      rs.textContent = t.need; rs.className = 'status err';
      (badName ? rf.name : rf.querySelector('input[name=attending]')).focus();
      return;
    }
    if (!ENDPOINT) { rs.textContent = t.noconf; rs.className = 'status err'; return; }
    rs.textContent = t.sending;
    post({ type: 'rsvp',
      name: rf.name.value.trim(), attending: att.value, guests: Number(rf.guests.value) || 1, side: rf.side.value,
      diet: rf.diet.value.trim(), message: rf.message.value.trim(), website: rf.website.value
    }).then(function () { rs.textContent = t.ok; rf.reset(); })
      .catch(function () { rs.textContent = t.fail; rs.className = 'status err'; });
  });

  var wall = $('#wall'), empty = $('#wall-empty');
  function addWish(w, top) {
    var li = document.createElement('li');
    var q = document.createElement('q'); q.textContent = w.message;
    var by = document.createElement('p'); by.className = 'by'; by.textContent = w.name;
    li.appendChild(q); li.appendChild(by);
    if (top && wall.firstChild) wall.insertBefore(li, wall.firstChild); else wall.appendChild(li);
    empty.hidden = true;
  }
  var SAMPLE = [
    { name: 'Gia đình bạn Minh', message: 'Chúc hai bạn trăm năm hạnh phúc, mãi bên nhau như hôm nay. (lời chúc mẫu)' },
    { name: 'Lan', message: 'Chúc mừng hai bạn! Hẹn gặp trong ngày vui. (lời chúc mẫu)' }
  ];
  if (ENDPOINT) {
    fetch(ENDPOINT + (ENDPOINT.indexOf('?') < 0 ? '?' : '&') + 'action=wishes').then(function (r) { return r.json(); })
      .then(function (rows) { rows.forEach(function (w) { addWish(w); }); })
      .catch(function () { SAMPLE.forEach(function (w) { addWish(w); }); });
  } else SAMPLE.forEach(function (w) { addWish(w); });

  var wf = $('#wish-form'), ws = $('#wish-status');
  wf.addEventListener('submit', function (e) {
    e.preventDefault();
    var t = T[lang()];
    var b1 = invalid(wf.name, !wf.name.value.trim()), b2 = invalid(wf.message, !wf.message.value.trim());
    ws.className = 'status';
    if (b1 || b2) { ws.textContent = t.need; ws.className = 'status err'; (b1 ? wf.name : wf.message).focus(); return; }
    if (!ENDPOINT) { ws.textContent = t.noconf; ws.className = 'status err'; return; }
    ws.textContent = t.sending;
    post({ type: 'wish', name: wf.name.value.trim(), message: wf.message.value.trim(), website: wf.website.value })
      .then(function (res) { addWish({ name: wf.name.value.trim(), message: wf.message.value.trim() }, true); ws.textContent = t.wishOk; wf.reset(); })
      .catch(function () { ws.textContent = t.fail; ws.className = 'status err'; });
  });

  /* ---- copy account number ---- */
  var cs = $('#copy-status');
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = document.getElementById(b.dataset.copy).textContent.replace(/\s+/g, '');
      var done = function () { cs.textContent = T[lang()].copied; };
      if (navigator.clipboard) navigator.clipboard.writeText(v).then(done, done); else done();
    });
  });

  /* ---- proposal video: load the Drive iframe only on click ---- */
  var vp = document.querySelector('.vid-poster');
  if (vp) vp.addEventListener('click', function () {
    var f = document.createElement('iframe');
    f.src = vp.dataset.src; f.title = 'Video cầu hôn / The proposal';
    f.allow = 'autoplay; fullscreen'; f.allowFullscreen = true; f.loading = 'lazy';
    vp.replaceWith(f); f.focus();
  });
})();
