/* AccelPro Academy — behaviour. No libraries. */
(function () {
  'use strict';
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---- mobile menu ---- */
  var burger = $('.burger'), nav = $('#nav');
  burger.addEventListener('click', function () {
    var o = nav.classList.toggle('open');
    burger.setAttribute('aria-expanded', String(o));
  });
  $$('a', nav).forEach(function (a) { a.addEventListener('click', function () { nav.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); }); });

  /* ---- reveal on scroll ---- */
  var rv = $$('.rv');
  if (reduce || !('IntersectionObserver' in window)) { rv.forEach(function (e) { e.classList.add('in'); }); }
  else {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: .12, rootMargin: '0px 0px -40px 0px' });
    rv.forEach(function (e) { io.observe(e); });
  }

  /* ---- hero: rotating word ---- */
  var words = ['faster.', 'sharper.', 'future-ready.', 'indispensable.'];
  var sw = $('#swap');
  if (sw && !reduce) {
    var i = 0;
    setInterval(function () {
      i = (i + 1) % words.length;
      var cur = sw.firstElementChild, nx = document.createElement('span');
      nx.textContent = words[i]; nx.className = 'pre'; sw.appendChild(nx);
      void nx.offsetWidth;
      cur.classList.add('out'); nx.classList.remove('pre');
      setTimeout(function () { cur.remove(); }, 650);
    }, 2600);
  }

  /* ---- hero: particle network ---- */
  var cv = $('#net');
  if (cv && !reduce) {
    var cx = cv.getContext('2d'), W, H, pts = [], mouse = { x: -999, y: -999 }, running = true;
    var size = function () {
      var d = Math.min(devicePixelRatio || 1, 2), r = cv.getBoundingClientRect();
      W = r.width; H = r.height; cv.width = W * d; cv.height = H * d; cx.setTransform(d, 0, 0, d, 0, 0);
      var n = Math.min(90, Math.round(W * H / 14000));
      pts = []; for (var k = 0; k < n; k++) pts.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .35, vy: (Math.random() - .5) * .35 });
    };
    size(); addEventListener('resize', size);
    cv.parentNode.addEventListener('pointermove', function (e) { var r = cv.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top; });
    cv.parentNode.addEventListener('pointerleave', function () { mouse.x = mouse.y = -999; });
    new IntersectionObserver(function (e) { running = e[0].isIntersecting; if (running) loop(); }).observe(cv);
    var loop = function () {
      if (!running) return;
      cx.clearRect(0, 0, W, H);
      for (var a = 0; a < pts.length; a++) {
        var p = pts[a];
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > W) p.vx *= -1; if (p.y < 0 || p.y > H) p.vy *= -1;
        var dx = p.x - mouse.x, dy = p.y - mouse.y, dd = dx * dx + dy * dy;
        if (dd < 14000) { p.x += dx / 60; p.y += dy / 60; }
        for (var b = a + 1; b < pts.length; b++) {
          var q = pts[b], ex = p.x - q.x, ey = p.y - q.y, d2 = ex * ex + ey * ey;
          if (d2 < 15000) { cx.strokeStyle = 'rgba(227,178,60,' + (.28 * (1 - d2 / 15000)) + ')'; cx.lineWidth = 1; cx.beginPath(); cx.moveTo(p.x, p.y); cx.lineTo(q.x, q.y); cx.stroke(); }
        }
        cx.fillStyle = 'rgba(243,235,217,.7)'; cx.fillRect(p.x - 1, p.y - 1, 2, 2);
      }
      requestAnimationFrame(loop);
    };
    loop();
  }

  /* ---- hero: capability radar ---- */
  var NS = 'http://www.w3.org/2000/svg';
  var labs = ['AI', 'LEAD', 'TECH', 'GROWTH', 'FINANCE'];
  function pt(i, r) { var a = -Math.PI / 2 + i * 2 * Math.PI / 5; return [Math.cos(a) * r, Math.sin(a) * r]; }
  function mk(n, at) { var e = document.createElementNS(NS, n); for (var k in at) e.setAttribute(k, at[k]); return e; }
  var rings = $('#rings'), spokes = $('#spokes'), dots = $('#dots'), labelsG = $('#labels');
  if (rings) {
    [40, 80, 120, 160].forEach(function (r) { rings.appendChild(mk('polygon', { points: labs.map(function (_, i) { return pt(i, r).join(','); }).join(' ') })); });
    labs.forEach(function (l, i) {
      var p = pt(i, 160); spokes.appendChild(mk('line', { x1: 0, y1: 0, x2: p[0], y2: p[1] }));
      var lp = pt(i, 184), t = mk('text', { x: lp[0], y: lp[1] + 4, 'text-anchor': Math.abs(lp[0]) < 5 ? 'middle' : (lp[0] > 0 ? 'start' : 'end') }); t.textContent = l; labelsG.appendChild(t);
      dots.appendChild(mk('circle', { r: 5, fill: '#e3b23c' }));
    });
    var poly = $('#poly'), poly2 = $('#poly2'), dl = $$('circle', dots);
    var from = [.25, .3, .2, .28, .22], to = [.9, .85, .8, .92, .88];
    var draw = function (t) {
      var k = reduce ? 1 : (Math.sin(t / 2400) + 1) / 2;
      var A = from.map(function (f, i) { return pt(i, 160 * (f + (to[i] - f) * k)); });
      var B = from.map(function (f, i) { return pt(i, 160 * (f + .06)); });
      poly.setAttribute('points', A.map(function (p) { return p.join(','); }).join(' '));
      poly2.setAttribute('points', B.map(function (p) { return p.join(','); }).join(' '));
      A.forEach(function (p, i) { dl[i].setAttribute('cx', p[0]); dl[i].setAttribute('cy', p[1]); });
      if (!reduce) requestAnimationFrame(draw);
    };
    draw(0);
  }
  var radar = $('#radar');
  if (radar && !reduce && matchMedia('(hover:hover)').matches) {
    radar.parentNode.addEventListener('pointermove', function (e) {
      var r = radar.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      radar.style.transform = 'perspective(900px) rotateY(' + (x * 10) + 'deg) rotateX(' + (-y * 10) + 'deg)';
    });
    radar.parentNode.addEventListener('pointerleave', function () { radar.style.transform = ''; });
  }

  /* ---- count-up stats ---- */
  $$('[data-count]').forEach(function (el) {
    var end = +el.dataset.count, suf = el.dataset.suffix || '';
    if (reduce) return;
    el.textContent = '0' + suf;
    new IntersectionObserver(function (es, ob) {
      if (!es[0].isIntersecting) return; ob.disconnect();
      var t0 = performance.now();
      (function step(t) { var k = Math.min(1, (t - t0) / 1400); el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3))) + suf; if (k < 1) requestAnimationFrame(step); })(t0);
    }).observe(el);
  });

  /* ---- finder ---- */
  var data = {
    ai: { a: 'AI Academy', t: 'ai', d: 'Learn to use AI tools on the documents, decisions and projects you handle every week.' },
    lead: { a: 'Leadership Academy', t: 'lead', d: 'Lead teams, run decisions and carry people with you.' },
    mkt: { a: 'Digital Marketing Academy', t: 'mkt', d: 'Attract, convert and keep customers online, with AI in the loop.' },
    tech: { a: 'Tech Academy', t: 'tech', d: 'Work with data and build with technology, from first analysis to pipelines.' },
    fin: { a: 'Finance Academy', t: 'fin', d: 'Understand how money, markets and financial technology work.' }
  };
  var who = {
    me: ['Option 01 · Talk first', 'Start with a short conversation. We confirm the level and suggest a programme.', 'Talk first'],
    biz: ['Option 02 · Join a programme', 'A programme matched to your business and your role. Ask for a quote.', 'Join a programme'],
    team: ['Option 03 · Train your team', 'A cohort built around your tools, your data rules and your goals.', 'Train your team']
  };
  var sel = {};
  function showRes() {
    var res = $('#res');
    if (!sel.q1 || !sel.q2) return;
    var d = data[sel.q1], w = who[sel.q2];
    res.innerHTML = '<div class="out"><div><span class="k">Your match</span><h4>' + d.a + '</h4><p>' + d.d + '</p></div><div><span class="k">' + w[0] + '</span><p style="margin:8px 0 18px">' + w[1] + '</p><a class="btn" href="#contact" data-prog="' + w[2] + '" data-acad="' + d.a + '">Talk to us about this <span class="arr">→</span></a></div></div>';
    bindProg();
  }
  ['q1', 'q2'].forEach(function (id) {
    var g = $('#' + id);
    $$('.opt', g).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('.opt', g).forEach(function (o) { o.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true'); sel[id] = b.dataset.v; showRes();
      });
    });
  });

  /* ---- academies tabs ---- */
  var tabs = $$('.tab'), panels = $$('.panel');
  function pick(t, focus) {
    tabs.forEach(function (x) { var on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; });
    panels.forEach(function (p) { p.hidden = p.id !== t.getAttribute('aria-controls'); });
    if (focus) t.focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { pick(t); });
    t.addEventListener('keydown', function (e) {
      var k = e.key, n = k === 'ArrowDown' || k === 'ArrowRight' ? i + 1 : k === 'ArrowUp' || k === 'ArrowLeft' ? i - 1 : -1;
      if (n >= 0) { e.preventDefault(); pick(tabs[(n + tabs.length) % tabs.length], true); }
    });
  });

  /* ---- example session (typed) ---- */
  var scr = $('#scr'), script = [
    ['d', '# Exercise: turn a 30-page vendor contract into a decision note\n\n'],
    ['u', '> You: Summarise the payment, liability and exit terms in this contract.\n  Flag anything unusual. Quote the clause number for each point.\n\n'],
    ['m', 'AI: Payment: 45 days from invoice (clause 4.2).\n    Liability: capped at 12 months of fees (clause 9.1).\n    Exit: 90 days notice, no refund (clause 14.3).\n    Unusual: auto-renewal with a 60-day window (clause 14.5).\n\n'],
    ['d', '# Next step in class: check each clause yourself, then ask AI to draft\n# three questions for the vendor. You decide what goes out.\n']
  ], timer;
  function type() {
    clearTimeout(timer); scr.textContent = '';
    if (reduce) { scr.innerHTML = script.map(function (l) { return '<span class="' + l[0] + '">' + l[1].replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</span>'; }).join(''); return; }
    var li = 0, ci = 0, span = null, cur = document.createElement('span'); cur.className = 'cursor';
    (function next() {
      if (li >= script.length) { cur.remove(); return; }
      if (ci === 0) { span = document.createElement('span'); span.className = script[li][0]; scr.appendChild(span); }
      span.textContent += script[li][1][ci++]; scr.appendChild(cur);
      if (ci >= script[li][1].length) { li++; ci = 0; timer = setTimeout(next, 500); }
      else timer = setTimeout(next, script[li][0] === 'm' ? 14 : 22);
    })();
  }
  if (scr) {
    var started = false;
    new IntersectionObserver(function (es) { if (es[0].isIntersecting && !started) { started = true; type(); } }).observe(scr);
    $('#rep').addEventListener('click', type);
  }

  /* ---- method progress line ---- */
  var steps = $('#steps');
  if (steps) new IntersectionObserver(function (es, ob) { if (es[0].isIntersecting) { $('#prog').style.width = '100%'; ob.disconnect(); } }, { threshold: .4 }).observe(steps);

  /* ---- prefill contact form from buttons ---- */
  function bindProg() {
    $$('[data-prog]').forEach(function (a) {
      if (a.dataset.bound) return; a.dataset.bound = 1;
      a.addEventListener('click', function () {
        var s = $('#f-prog'), v = a.dataset.prog, ac = a.dataset.acad;
        [ac, v].forEach(function (x) { if (!x) return; $$('option', s).forEach(function (o) { if (o.textContent === x) s.value = o.value; }); });
        if (ac && !$('#f-msg').value) $('#f-msg').value = 'I am interested in the ' + ac + '.';
      });
    });
  }
  bindProg();

  /* ---- contact form: posts to /api/enquiries (Vercel function, stores in Blob) ---- */
  var f = $('#cf'), msg = $('#cf-msg');
  f.addEventListener('submit', function (e) {
    e.preventDefault(); msg.className = ''; msg.textContent = '';
    var d = {};
    ['name', 'email', 'phone', 'programme', 'message', 'website'].forEach(function (k) { d[k] = f.elements[k] ? f.elements[k].value : ''; });
    if (d.website) return;
    if (!d.name.trim() || !/^\S+@\S+\.\S+$/.test(d.email) || d.message.trim().length < 15 || !f.consent.checked) { msg.className = 'warn'; msg.textContent = 'Please add your name, a valid email, a message of at least 15 characters, and tick the consent box.'; return; }
    msg.textContent = 'Sending…';
    fetch('/api/enquiries', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(d) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.error || 'x'); return j; }); })
      .then(function (j) { msg.className = 'ok'; msg.textContent = j.message || 'Thank you. We will reply soon.'; f.reset(); })
      .catch(function (err) { msg.className = 'warn'; msg.textContent = err.message && err.message !== 'x' ? err.message : 'Could not send. Please email info@accelpro.academy.'; });
  });
})();
