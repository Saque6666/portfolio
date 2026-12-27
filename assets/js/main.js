"use strict";
/* Shared behaviour for every portfolio page. No backend, no tracking. */
window.__resumeScrollDrive = function () {};
/* Heavy scroll-driven reveals (v1.0.5): elements enter only when scrolled
   into view, staggered within each section, instead of all at once. */
(function () {
  var reveals = Array.prototype.slice.call(document.querySelectorAll('.reveal, footer'));
  if (!('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('in'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var el = en.target;
      var siblings = el.parentElement ? Array.prototype.slice.call(el.parentElement.querySelectorAll('.reveal')) : [el];
      var idx = siblings.indexOf(el);
      el.style.transitionDelay = (Math.min(idx, 5) * 90) + 'ms';
      el.classList.add('in');
      io.unobserve(el);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
  reveals.forEach(function (el) { io.observe(el); });
  /* Safety: if anything is still hidden after 3s (e.g. observer never
     fires), reveal it rather than leaving content invisible. */
  setTimeout(function () {
    reveals.forEach(function (el) { if (!el.classList.contains('in')) el.classList.add('in'); });
  }, 3000);
})();

/* Skill layers */
document.querySelectorAll('.layer').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var key = btn.getAttribute('data-skill');
    document.querySelectorAll('.layer').forEach(function (b) {
      var on = b === btn;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    document.querySelectorAll('[data-detail]').forEach(function (d) {
      d.hidden = d.getAttribute('data-detail') !== key;
    });
  });
});

/* Project data for the detail view */
var PROJECTS = {
  rakshavaani: { kicker: 'No. 01 · Live · v4.1.2', title: 'RakshaVaani',
    body: 'Voice-scam defence that detects fraudulent calls and messages and protects families in real time. Scam calls are one of the fastest-growing frauds in the world, and they target the people least equipped to spot them — so RakshaVaani is built to catch the fraud first and explain it in plain language. Built as a complete, installable multi-page product (v4.1.2).',
    tags: ['Applied AI', 'Scam Defence', 'Security'],
    honest: 'Honest label: the family alert in RakshaVaani is a practice simulation.',
    links: [['Open live ↗', 'https://rakshavaani.vercel.app']] },
  lrlink: { kicker: 'No. 02 · Live · v4.2.1', title: 'LRLink',
    body: 'Verified-receivable scoring and routing for logistics — turning transport documents into creditworthy proof. A transporter with a stack of lorry receipts has no easy way to show a lender those receivables are real; LRLink scores and routes them so the paperwork becomes something a business can borrow against. The verified-receivable wedge is the paid-pilot focus (v4.2.1).',
    tags: ['Logistics', 'Receivables', 'AI Scoring'],
    honest: 'Honest label: LRLink data is ephemeral demo storage without real auth or a database.',
    links: [['Open live ↗', 'https://lrlink.vercel.app']] },
  exportdoc: { kicker: 'No. 03 · Live · v1.1.2', title: 'ExportDoc Copilot',
    body: 'AI copilot for export documentation — checking shipment paperwork before errors become penalties, and feeding the verified-receivable score. One wrong code or missing certificate can hold a container at the port; the copilot reviews the documents first and flags the problems (v1.1.2).',
    tags: ['Trade', 'Documents', 'AI Copilot'],
    honest: 'Honest label: ExportDoc Copilot data is ephemeral demo storage without real auth or a database.',
    links: [['Open live ↗', 'https://exportdoc-copilot.vercel.app']] },
  rightsrail: { kicker: 'No. 04 · Live · v1.1.2', title: 'RightsRail',
    body: 'Entertainment royalties and metadata rails — tracking who is owed what, across every release. Music and video royalties pass through so many hands that artists lose track of what they are owed; RightsRail keeps the metadata and the money trail in one place (v1.1.2).',
    tags: ['Royalties', 'Metadata', 'Entertainment'],
    honest: 'Honest label: RightsRail uses ephemeral demo storage.',
    links: [['Open live ↗', 'https://rightsrail-five.vercel.app']] },
  billshield: { kicker: 'No. 05 · Live · v1.1.0', title: 'BillShield',
    body: 'Cloud bill waste detection — finding the idle, oversized and forgotten resources draining budgets. Cloud bills grow quietly: a test server left running, a database sized for a launch that never came. BillShield surfaces the waste so it can be switched off (v1.1.0).',
    tags: ['Cloud', 'Cost', 'AWS'],
    honest: 'Honest label: BillShield has no real cloud connectors yet.',
    links: [['Open live ↗', 'https://billshield-cloud.vercel.app']] },
  sprintsignal: { kicker: 'No. 06 · Live · v2.0.0', title: 'SprintSignal',
    body: 'Startup GTM and AI-visibility audit — deeper audit, citation tracking, competitor comparison, outbound templates, design-partner CRM and an eval runner. As AI assistants become the front door to the internet, startups need to know whether those assistants can see them, cite them and trust them. SprintSignal measures exactly that, and tells the team what to fix first (v2.0.0).',
    tags: ['GTM', 'AI Visibility', 'Agent Trust'],
    honest: '',
    links: [['Open live ↗', 'https://sprintsignal.vercel.app']] },
  nightwatch: { kicker: 'Hackathon · Solo · Dec 2026', title: 'Dependency Night Watch + Tech-Debt Crew',
    body: 'An autonomous overnight agent crew built for WeMakeDevs Night Shift: a multi-agent system on Omega with Scout, Fixer, Auditor and Reporter agents, Tirion plus a SonarQube quality gate passed with 0 open issues, checkpoint crash recovery, and a 6-hour autonomous run. Submitted solo. Certificate of Participation issued 24 Dec 2026 (ID 7GHPWDKQTVD); winners awaited early Jan 2027.',
    tags: ['Agent Crew', 'DevTools', 'Night Shift'],
    honest: '',
    links: [['Watch demo ↗', 'https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd'],
            ['GitHub ↗', 'https://github.com/Saque6666/night-crew_shift']] },
  wisage: { kicker: 'Earlier build', title: 'Wisage AI',
    body: 'AI academic learning assistant built on Gemini 2.5 Flash: exam formats for 2, 5 and 16-mark questions, KaTeX and Mermaid rendering, flashcards and audio, on Firebase. Students do not need another chatbot — they need exam formats, maths and diagram rendering, and revision tools in one place. Wisage puts all of it together.',
    tags: ['Applied AI', 'Education', 'Gemini'],
    honest: '',
    links: [['Watch film ↗', '/videos#wisage-film']] },
  buildien: { kicker: 'Earlier build', title: 'BUILD-IEN',
    body: 'AI career intelligence guided by the Claude-powered agent “Nen”: 138 countries, 20+ industries, 1000+ roles. Choosing a career means comparing all of that — too much for a spreadsheet and too personal for a generic list. Nen guides the search conversationally. Built with React, TypeScript, Node.js, Supabase, PostgreSQL and AWS.',
    tags: ['Career AI', 'Claude', 'Full-Stack'],
    honest: '',
    links: [['GitHub ↗', 'https://github.com/zifshaka-source/build-in']] },
  decisionai: { kicker: 'Earlier build', title: 'Decision Making AI',
    body: 'LangChain multi-step prompt chaining that turns a hard decision into structured, reasoned steps. Big decisions stall because the reasoning stays in your head; this breaks the decision into steps an LLM can work through one at a time, and shows its working. Built with OpenAI, React, Node.js and PostgreSQL.',
    tags: ['Decision Support', 'LangChain', 'OpenAI'],
    honest: '',
    links: [['GitHub ↗', 'https://github.com/zifshaka-source/wayin']] }
};

/* Project filters + search + detail dialog */
var grid = document.getElementById('projectGrid');
var searchBox = document.getElementById('projectSearch');
var currentFilter = 'all';
function applyProjectFilter() {
  if (!grid) return;
  var q = (searchBox ? searchBox.value : '').trim().toLowerCase();
  var visible = 0;
  grid.querySelectorAll('.proj').forEach(function (card) {
    var okFilter = currentFilter === 'all' || card.getAttribute('data-cat') === currentFilter;
    var okSearch = !q || card.textContent.toLowerCase().indexOf(q) >= 0;
    var show = okFilter && okSearch;
    card.style.display = show ? '' : 'none';
    if (show) visible++;
  });
  var note = document.getElementById('noResults');
  if (note) note.style.display = visible === 0 ? 'block' : 'none';
}
document.querySelectorAll('.filter-btn').forEach(function (btn) {
  btn.addEventListener('click', function () {
    currentFilter = btn.getAttribute('data-filter');
    document.querySelectorAll('.filter-btn').forEach(function (b) {
      b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
    });
    applyProjectFilter();
  });
});
if (searchBox) searchBox.addEventListener('input', applyProjectFilter);

var dlg = document.getElementById('projDialog');
function openProject(key) {
  var p = PROJECTS[key];
  if (!p || !dlg) return;
  document.getElementById('dlgKicker').textContent = p.kicker;
  document.getElementById('dlgTitle').textContent = p.title;
  document.getElementById('dlgBody').textContent = p.body;
  document.getElementById('dlgTags').innerHTML = p.tags.map(function (t) {
    return '<span class="chip">' + t + '</span>';
  }).join('');
  var h = document.getElementById('dlgHonest');
  if (p.honest) { h.hidden = false; h.innerHTML = '<b>Honest label.</b> ' + p.honest.replace(/^Honest label: /, ''); }
  else { h.hidden = true; }
  document.getElementById('dlgLinks').innerHTML = p.links.map(function (l) {
    return '<a class="cta' + (l[0].indexOf('Open live') === 0 ? ' primary' : '') + '" href="' + l[1] + '" target="_blank" rel="noopener">' + l[0] + '</a>';
  }).join('');
  if (typeof dlg.showModal === 'function') dlg.showModal();
}
document.querySelectorAll('[data-detail-link]').forEach(function (a) {
  a.addEventListener('click', function (e) { e.preventDefault(); openProject(a.getAttribute('data-detail-link')); });
});
document.querySelectorAll('[data-close-dialog]').forEach(function (b) {
  b.addEventListener('click', function () { if (dlg) dlg.close(); });
});
if (dlg) dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });

/* Contact form: mailto fallback, no backend, nothing stored */
var form = document.getElementById('contactForm');
if (form) {
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = document.getElementById('cfName').value.trim();
    var email = document.getElementById('cfEmail').value.trim();
    var topic = document.getElementById('cfTopic').value;
    var msg = document.getElementById('cfMsg').value.trim();
    var status = document.getElementById('formStatus');
    if (!name || !email || !msg || email.indexOf('@') < 0) {
      status.textContent = 'Please fill in your name, a valid email and a message — then try again.';
      return;
    }
    var subject = encodeURIComponent('Portfolio contact — ' + topic + ' — ' + name);
    var body = encodeURIComponent('From: ' + name + ' <' + email + '>\nTopic: ' + topic + '\n\n' + msg);
    window.location.href = 'mailto:saquen6666@gmail.com?subject=' + subject + '&body=' + body;
    status.textContent = 'Your email app should now open with the message ready to send to saquen6666@gmail.com. Nothing was stored on this site.';
  });
}

/* PWA install prompt */
var deferredPrompt = null;
window.addEventListener('beforeinstallprompt', function (e) {
  e.preventDefault();
  deferredPrompt = e;
  var bar = document.getElementById('installBar');
  if (bar) bar.classList.add('show');
});
var installBtn = document.getElementById('installBtn');
if (installBtn) installBtn.addEventListener('click', function () {
  if (deferredPrompt) deferredPrompt.prompt();
});
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('/sw.js').catch(function () { /* offline support is best-effort */ });
  });
}

/* Success stats count-up lives in the heavy chrome block below (v1.0.5:
   slower, grander 1.6s count-up). Kept here as a no-op anchor so the
   original 900ms loop does not race it. */

/* ---- Heavy cinematic chrome (v1.0.5, additive) ----
   Scroll-progress bar, cursor glow, back-to-top, hero parallax,
   magnetic 3D tilt on cards, and a short page-exit fade on internal
   navigation. Pure chrome: no content, links or layout change. */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) return;
  /* Scroll progress + back-to-top, one rAF loop. */
  var bar = document.createElement('div');
  bar.id = 'scrollProgress';
  document.body.appendChild(bar);
  var topBtn = document.createElement('button');
  topBtn.id = 'backTop';
  topBtn.type = 'button';
  topBtn.setAttribute('aria-label', 'Back to top');
  topBtn.textContent = '↑';
  document.body.appendChild(topBtn);
  topBtn.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  var heroCol = document.querySelector('.hero .col, .page-hero .col');
  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var max = document.documentElement.scrollHeight - innerHeight;
      var p = max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0;
      bar.style.transform = 'scaleX(' + p + ')';
      topBtn.classList.toggle('show', scrollY > 700);
      if (heroCol && scrollY < innerHeight) {
        heroCol.style.transform = 'translateY(' + (scrollY * 0.32) + 'px)';
        heroCol.style.opacity = String(Math.max(0.35, 1 - scrollY / (innerHeight * 1.1)));
      }
    });
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  /* Cursor glow follows the pointer (fine pointers only). */
  if (window.matchMedia('(pointer: fine)').matches) {
    var glow = document.createElement('div');
    glow.id = 'cursorGlow';
    document.body.appendChild(glow);
    var gx = innerWidth / 2, gy = innerHeight / 2, tx = gx, ty = gy;
    window.addEventListener('pointermove', function (e) {
      tx = e.clientX; ty = e.clientY; glow.style.opacity = '1';
    }, { passive: true });
    (function glowLoop() {
      gx += (tx - gx) * 0.12; gy += (ty - gy) * 0.12;
      glow.style.left = gx + 'px'; glow.style.top = gy + 'px';
      requestAnimationFrame(glowLoop);
    })();
  }
  /* Magnetic 3D tilt on cards (desktop pointers only). */
  if (window.matchMedia('(pointer: fine)').matches) {
    document.querySelectorAll('.proj, .product, .pillar, .layer').forEach(function (card) {
      card.classList.add('tilt');
      card.addEventListener('pointermove', function (e) {
        var r = card.getBoundingClientRect();
        var rx = ((e.clientY - r.top) / r.height - 0.5) * -7;
        var ry = ((e.clientX - r.left) / r.width - 0.5) * 9;
        card.style.transform = 'perspective(900px) rotateX(' + rx.toFixed(2) + 'deg) rotateY(' + ry.toFixed(2) + 'deg) translateY(-6px)';
      });
      card.addEventListener('pointerleave', function () { card.style.transform = ''; });
    });
  }
  /* Short exit fade before internal navigation, so page changes feel
     cinematic instead of instant. Same-tab links only. */
  document.querySelectorAll('a[href^="/"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var href = a.getAttribute('href');
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target === '_blank') return;
      if (href.charAt(0) !== '/' || href.indexOf('.pdf') > -1) return;
      e.preventDefault();
      document.body.classList.add('page-leaving');
      setTimeout(function () { window.location.href = href; }, 260);
    });
  });
  /* Success stats: run the count-up slower and grander (v1.0.5). */
  document.querySelectorAll('.stat .big').forEach(function (el) {
    var target = parseInt(el.textContent.trim(), 10);
    if (isNaN(target) || target <= 0) return;
    var start = null;
    function tick2(ts) {
      if (!start) start = ts;
      var p = Math.min(1, (ts - start) / 1600);
      el.textContent = String(Math.round(target * (1 - Math.pow(1 - p, 4))));
      if (p < 1) requestAnimationFrame(tick2);
    }
    requestAnimationFrame(tick2);
  });
})();

/* ---- Living ambient motion (v1.0.7) ----
   A fixed gold-dust canvas drifts over every page, forever — so the site
   is visibly alive the moment it loads and never goes still. This is the
   fix for "the animation looks the same": earlier motion was entrance-only
   and finished in ~2s. Pure 2D canvas, ~46 particles, no libraries. */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) return;
  var cv = document.createElement('canvas');
  cv.id = 'ambient';
  cv.setAttribute('aria-hidden', 'true');
  document.body.appendChild(cv);
  var ctx = cv.getContext('2d');
  var W = 0, H = 0, parts = [], N = 46, t0 = performance.now();
  function size() { W = cv.width = innerWidth; H = cv.height = innerHeight; }
  size();
  window.addEventListener('resize', size);
  for (var i = 0; i < N; i++) {
    parts.push({ x: Math.random(), y: Math.random(), r: 0.7 + Math.random() * 2.1,
      s: 0.00005 + Math.random() * 0.00013, drift: 0.00002 + Math.random() * 0.00007,
      tw: Math.random() * Math.PI * 2, ts: 0.4 + Math.random() * 0.9 });
  }
  function tick(now) {
    var t = (now - t0) / 1000;
    ctx.clearRect(0, 0, W, H);
    for (var j = 0; j < parts.length; j++) {
      var p = parts[j];
      var x = ((p.x + t * p.drift) % 1) * W;
      var y = (((p.y - t * p.s) % 1) + 1) % 1 * H;
      var a = 0.16 + 0.5 * Math.abs(Math.sin(t * p.ts + p.tw));
      ctx.beginPath(); ctx.arc(x, y, p.r * 3, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(232,207,154,' + (a * 0.14).toFixed(3) + ')'; ctx.fill();
      ctx.beginPath(); ctx.arc(x, y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(242,221,171,' + a.toFixed(3) + ')'; ctx.fill();
    }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();

/* ---- Venture carousels: every image reachable (28 Dec 2026) ----
   The third image could not be reached: the carousel never scrolled
   (its column would not shrink, so it grew as wide as its figures)
   and mandatory snap could pull a scroll back. The CSS fix constrains
   the column and softens the snap; this wiring adds the rest, so all
   three images per venture are reachable by scroll, touch drag, mouse
   drag, keyboard, and the prev/next buttons below each carousel.
   Mouse drag stops at the carousel so it never spins the watch
   (watch.js drags from any non-interactive area); touch keeps native
   scrolling. Buttons scroll exactly one figure (figure width + the
   14px flex gap) and disable at each end. */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var behavior = reduced ? 'auto' : 'smooth';
  document.querySelectorAll('.carousel').forEach(function (carousel) {
    var nav = carousel.nextElementSibling;
    if (!nav || !nav.classList || !nav.classList.contains('carousel-nav')) {
      nav = carousel.parentNode ? carousel.parentNode.querySelector('.carousel-nav') : null;
    }
    var prev = nav ? nav.querySelector('.carousel-prev') : null;
    var next = nav ? nav.querySelector('.carousel-next') : null;
    function step() {
      var fig = carousel.querySelector('figure');
      var w = fig ? fig.getBoundingClientRect().width : carousel.clientWidth * 0.78;
      return w + 14;
    }
    function updateButtons() {
      var max = carousel.scrollWidth - carousel.clientWidth;
      if (prev) prev.disabled = carousel.scrollLeft <= 1;
      if (next) next.disabled = carousel.scrollLeft >= max - 1;
    }
    if (prev) prev.addEventListener('click', function () {
      carousel.scrollBy({ left: -step(), behavior: behavior });
    });
    if (next) next.addEventListener('click', function () {
      carousel.scrollBy({ left: step(), behavior: behavior });
    });
    carousel.addEventListener('scroll', updateButtons, { passive: true });
    window.addEventListener('resize', updateButtons);
    updateButtons();
    /* Mouse drag-to-scroll (touch uses native scrolling). */
    var dragging = false, startX = 0, startLeft = 0;
    carousel.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      dragging = true; startX = e.clientX; startLeft = carousel.scrollLeft;
      try { carousel.setPointerCapture(e.pointerId); } catch (err) {}
      e.stopPropagation();
    });
    carousel.addEventListener('pointermove', function (e) {
      if (!dragging) return;
      carousel.scrollLeft = startLeft - (e.clientX - startX);
    });
    carousel.addEventListener('pointerup', function () { dragging = false; });
    carousel.addEventListener('pointercancel', function () { dragging = false; });
    carousel.addEventListener('dragstart', function (e) { e.preventDefault(); });
  });
})();
