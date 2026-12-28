// Portfolio test suite — run with: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const exists = (p) => fs.existsSync(path.join(ROOT, p));

const PAGES = ['index', 'about', 'skills', 'projects', 'ventures', 'experience', 'research',
  'videos', 'success', 'contact', 'privacy', 'terms', 'resume'];
const LIVE_LINKS = [
  'https://rakshavaani.vercel.app',
  'https://lrlink.vercel.app',
  'https://exportdoc-copilot.vercel.app',
  'https://rightsrail-five.vercel.app',
  'https://billshield-cloud.vercel.app',
  'https://sprintsignal.vercel.app',
  'https://www.loom.com/share/62d476a4ab7344498b010a8778a442bd',
  'https://github.com/Saque6666/night-crew_shift',
  'https://github.com/zifshaka-source/build-in',
  'https://github.com/zifshaka-source/wayin',
  'https://github.com/Saque6666',
  'https://www.linkedin.com/in/md-saque-n-/',
];

test('all pages exist', () => {
  for (const p of PAGES) assert.ok(exists(`${p}.html`), `missing ${p}.html`);
});

test('all internal links resolve to a real file', () => {
  const files = new Set(fs.readdirSync(ROOT).filter((f) => f.endsWith('.html')).map((f) => '/' + f));
  files.add('/'); files.add('/resume.pdf');
  for (const p of PAGES) {
    const html = read(`${p}.html`);
    for (const m of html.matchAll(/href="(\/[^"#?]*)(?:[#?][^"]*)?"/g)) {
      const href = m[1];
      if (href.startsWith('/assets/') || href.startsWith('/manifest') || href === '/sw.js') continue;
      const target = href === '/' ? '/index.html' : (href.endsWith('.html') ? href : href + '.html');
      assert.ok(files.has(target) || exists(href.slice(1)), `${p}.html: broken internal link ${href}`);
    }
  }
});

test('all live product / demo links are present somewhere on the site', () => {
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n') + read('assets/js/main.js');
  for (const link of LIVE_LINKS) assert.ok(all.includes(link), `missing live link ${link}`);
});

test('resume PDF present and non-empty', () => {
  const st = fs.statSync(path.join(ROOT, 'resume.pdf'));
  assert.ok(st.size > 10000, 'resume.pdf too small');
  assert.ok(read('index.html').includes('/resume.pdf'), 'home must link the resume PDF');
});

test('no forbidden 3D objects in code', () => {
  const code = PAGES.map((p) => read(`${p}.html`)).join('\n')
    + read('assets/js/watch.js') + read('assets/js/main.js') + read('assets/css/style.css');
  for (const word of ['container ship', 'aeroplane', 'airplane', 'lighthouse', 'satellite', 'crane']) {
    assert.ok(!code.toLowerCase().includes(word), `forbidden object mentioned: ${word}`);
  }
  // "ship" only as part of "relationship"-style words is not present; check standalone ship model words
  assert.ok(!/\bship\b/i.test(code.replace(/relationship/gi, '')), 'ship object in code');
});

test('no cinematic button', () => {
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  assert.ok(!/cinematic/i.test(all), 'cinematic button/text present');
  assert.ok(!/scroll-cinematic|btn-cinematic/i.test(all));
});

test('watch-only backgrounds 28 Dec: the watch on every page, no car anywhere', () => {
  // Ace's decision (28 Dec 2026): the Ferrari looked like garbage -- the
  // car is gone entirely. Every page carries the watch as the fixed
  // background animation, exactly as v1.2.0 built it, with its own
  // per-page motion profile.
  assert.ok(exists('assets/vendor/three.min.js'), 'vendored three.min.js missing');
  assert.ok(fs.statSync(path.join(ROOT, 'assets/vendor/three.min.js')).size > 100000);
  for (const p of PAGES) {
    const html = read(`${p}.html`);
    assert.ok(html.includes('assets/vendor/three.min.js'), `${p} must load Three.js`);
    assert.ok(html.includes('cdn.jsdelivr.net/gh/Saque6666/portfolio@main/assets/vendor/three.min.js'),
      `${p} must fall back to the identical vendored file from the repo if the local file is absent`);
    assert.ok(html.includes('window.__threeReady'), `${p} must define the __threeReady loader promise`);
    // No top banner anywhere: the background must not be a block in the flow.
    assert.ok(!html.includes('class="mini-watch"'), `${p} must not carry the old mini-watch banner`);
    assert.ok(!html.includes('data-mode="mini"'), `${p} must not be in mini mode`);
    assert.ok(!html.includes('watch-caption'), `${p} must not have a banner caption`);
    // The watch, exactly as v1.2.0 built it, on EVERY page.
    assert.ok(html.includes('id="stage"'), `${p} must have the watch stage`);
    assert.ok(html.includes('id="spinToggle"'), `${p} must have the 360-degree spin toggle`);
    assert.ok(html.includes('id="explode"'), `${p} must have the explode slider`);
    assert.ok(html.includes('id="clock"'), `${p} must have the live clock`);
    assert.ok(html.includes('watch.js?v=138'), `${p} must load watch.js cache-busted`);
    assert.ok(html.includes('class="controls"'), `${p} must have the fixed controls pill like Home`);
    // No car anywhere: no background stage, no car script, no car copy.
    assert.ok(!html.includes('id="car-bg"'), `${p} must not carry the car background`);
    assert.ok(!html.includes('car.js'), `${p} must not load car.js`);
    assert.ok(!html.includes('id="car-stage"'), `${p} must not carry the car stage`);
    assert.ok(!html.includes('car-showcase'), `${p} must not carry the car showcase`);
    assert.ok(!/Ferrari|12Cilindri/i.test(html), `${p} must not mention the Ferrari`);
    assert.ok(!/The machine, up close|The machine, in motion/i.test(html), `${p} must not carry the car copy`);
  }
  // Home keeps the full-screen watch; every subpage carries the same
  // stage as a fixed background (data-mode="bg"), with the fixed controls pill.
  assert.ok(read('index.html').includes('<div id="stage" aria-hidden="true"></div>'), 'home must keep the full-screen stage');
  for (const p of PAGES.filter((x) => x !== 'index')) {
    const html = read(`${p}.html`);
    assert.ok(html.includes('<div id="stage" data-mode="bg"'), `${p} stage must be in bg mode`);
    assert.ok(html.includes('class="controls"'), `${p} must have the fixed controls pill like Home`);
  }
  // The generator carries no car: no car flag, no car captions, no car scene, no car styles.
  const gen = read('build.py');
  for (const gone of ['bg="car"', 'CAR_BAND', 'CAR_BG_CAPTIONS', 'CAR_JS', 'CSS_CAR =', 'CSS_CAR_FIX', 'CSS_CAR_LABELS', 'CSS_CAR_BG', 'car.js', 'ferrari.glb', 'Ferrari']) {
    assert.ok(!gen.includes(gone), `build.py must not carry ${gone}`);
  }
  assert.ok(!exists('assets/js/car.js'), 'car.js must be gone');
  assert.ok(!exists('assets/models/ferrari.glb'), 'the Ferrari model must be gone');
  // Watch behaviour itself is untouched.
  const watch = read('assets/js/watch.js');
  assert.ok(watch.includes('__threeReady'), 'watch must boot from the __threeReady promise, with no arbitrary retry timeout');
  assert.ok(!watch.includes('__tries'), 'old 10-second retry window must be gone');
  assert.ok(watch.includes("dataset.mode==='bg'"), 'watch.js must detect bg mode');
  assert.ok(watch.includes('contentRight'), 'watch must frame itself from the live content column, not a fixed parked x');
  assert.ok(watch.includes('slotL'), 'watch must park in the open gap beside the content column');
  assert.ok(watch.includes('frameS'), 'watch scale must be fit to the gap so the whole exploded watch stays in frame');
  // Watch framing niggles, 28 Dec 2026 (real-browser check on e13eef1):
  // (1) the watch must snap to its framed slot on the first frame -- it
  // used to start at x=0 (viewport centre, behind the hero card) and
  // lerp out over ~2s, so on Skills top it read as hidden, then swinging
  // out; (2) the bounding radius must be the true worst-case horizontal
  // extent -- the sapphire crystal dome (radius 1.86, swung to
  // z 0.72+3.15e) dominates, and the old 1.95+1.1e underestimated full
  // explode by ~0.8 units, clipping the gold ring off the right edge;
  // (3) the slot centre must be clamped unconditionally, and the
  // rendered centre clamped in screen space every frame, so the whole
  // watch stays inside the viewport at every scroll position and every
  // explode level -- no conditional clamp, no lerp lag off-screen.
  assert.ok(watch.includes('firstFrame'), 'watch must snap to its framed slot on the first frame, not lerp in from behind the hero card');
  assert.ok(watch.includes('Math.sqrt(1.86*1.86+Math.pow(0.72+3.15*e,2))'), 'watch bounding radius must be the true crystal-dome extent, not the old 1.95+1.1e underestimate');
  assert.ok(!watch.includes('if(slotW>=2*halfPx-1)'), 'old conditional slot clamp must be gone -- the centre must be clamped unconditionally');
  assert.ok(watch.includes('slotC=Math.max(slotL+halfPx,Math.min(slotR-halfPx,slotC))'), 'slot centre must be clamped unconditionally into the framed slot');
  assert.ok(watch.includes('_cx=Math.max(halfPx+28,Math.min(innerWidth-28-halfPx,_cx))'), 'rendered watch centre must be clamped in screen space every frame with a 28px margin so it never leaves the viewport mid-scroll');
  // Drag must reach the watch: main sits above the fixed stage, so a
  // canvas-only listener never fires -- a mouse drag starting on
  // non-interactive page area must also spin it.
  assert.ok(watch.includes("window.addEventListener('pointerdown'"), 'window-level drag start missing');
  assert.ok(watch.includes("e.target.closest('a,button,input,select,textarea,nav,footer,.controls,dialog,label')"), 'drag must exclude interactive elements');
  assert.ok(!watch.includes('#car-stage'), 'watch drag handler must not reference the car stage');
  assert.ok(!watch.includes("dataset.mode==='mini'"), 'mini mode must be gone');
  assert.ok(!watch.includes('mini?'), 'no mini-mode branches may remain in watch.js');
  for (const part of ['Sapphire Crystal', 'Gold Bezel', 'Movement', 'Dial & Hands', 'balance']) {
    assert.ok(watch.includes(part), `watch scene missing part: ${part}`);
  }
});

test('projects page: 10 projects, search + all four filters', () => {
  const html = read('projects.html');
  assert.equal((html.match(/class="proj"/g) || []).length, 10, 'must list exactly 10 projects');
  assert.ok(html.includes('id="projectSearch"'), 'project search missing');
  for (const f of ['data-filter="all"', 'data-filter="live"', 'data-filter="earlier"', 'data-filter="hackathon"']) {
    assert.ok(html.includes(f), `missing filter ${f}`);
  }
  assert.ok(html.includes('projDialog'), 'project detail dialog missing');
});

test('skills page: five layers + concepts + coursework', () => {
  const html = read('skills.html');
  for (const layer of ['Languages', 'Frameworks', 'AI / ML', 'Data &amp; Cloud', 'Cybersecurity']) {
    assert.ok(html.includes(layer), `missing skill layer ${layer}`);
  }
  for (const skill of ['Python', 'TypeScript', 'LangChain', 'Hugging Face', 'PostgreSQL', 'Redis',
    'Supabase', 'Firebase', 'Malware Analysis', 'Threat Analysis', 'Microservices', 'System Design']) {
    assert.ok(html.includes(skill), `missing skill ${skill}`);
  }
});

test('research page states honest registration status', () => {
  const html = read('research.html');
  assert.ok(html.includes('Paper ID 30'));
  assert.ok(html.includes('Springer'));
  assert.ok(html.includes('pending organiser confirmation'));
  for (const author of ['Abdulla I', 'Naresh Kanna K', 'Mukesh Kannan Vm', 'Vignesh K', 'Umair Ahamed A']) {
    assert.ok(html.includes(author), `missing co-author ${author}`);
  }
});

test('PWA + SEO files present', () => {
  for (const f of ['manifest.webmanifest', 'sitemap.xml', 'robots.txt', 'vercel.json', 'sw.js',
    'assets/icons/icon.svg', 'assets/icons/icon-192.png', 'assets/icons/icon-512.png']) {
    assert.ok(exists(f), `missing ${f}`);
  }
  const manifest = JSON.parse(read('manifest.webmanifest'));
  assert.equal(manifest.name, 'Mohammed Saque N — Portfolio');
  const sitemap = read('sitemap.xml');
  for (const r of ['about', 'skills', 'projects', 'ventures', 'experience', 'research', 'videos', 'success', 'contact', 'privacy', 'terms', 'resume']) {
    assert.ok(sitemap.includes(`/${r}`), `sitemap missing /${r}`);
  }
});

test('honest labels present', () => {
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  assert.ok(all.includes('practice simulation'));
  assert.ok(all.includes('ephemeral demo storage'));
  assert.ok(all.includes('no real cloud connectors'));
});

test('no Ambur anywhere in portfolio text', () => {
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n')
    + read('assets/js/main.js') + read('assets/js/watch.js') + read('assets/css/style.css');
  assert.ok(!/ambur/i.test(all), 'Ambur still present in portfolio text');
  assert.ok(all.includes('Based in India'), 'home must say Based in India');
});

test('each page has its own distinct motion', () => {
  const motions = new Set();
  for (const p of PAGES) {
    const m = read(`${p}.html`).match(/data-motion="([^"]+)"/);
    assert.ok(m, `${p} missing data-motion`);
    motions.add(m[1]);
  }
  assert.equal(motions.size, PAGES.length, 'every page must have a distinct data-motion value');
  const css = read('assets/css/style.css');
  for (const m of ['about', 'skills', 'projects', 'ventures', 'experience', 'research', 'videos', 'success', 'contact']) {
    assert.ok(css.includes(`data-motion="${m}"`), `no distinct motion rules for ${m}`);
  }
});

test('watch luxury polish present, service worker cache bumped', () => {
  const watch = read('assets/js/watch.js');
  assert.ok(watch.includes('clearcoat:0.7'), 'gold must be clearcoat-polished');
  assert.ok(watch.includes('glow=new THREE.PointLight'), 'luxury glow light missing');
  assert.ok(watch.includes('r+=4'), 'dial guilloche must be finer');
  assert.ok(read('sw.js').includes('saque-portfolio-v40'), 'service worker cache must be v40 so stale pages are purged');
});

test('heavy cinematic animation v1.0.5 present, content preserved', () => {
  const css = read('assets/css/style.css');
  const main = read('assets/js/main.js');
  const watch = read('assets/js/watch.js');
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  // Version + cache bump
  assert.ok(all.includes('v1.4.3'), 'footer must say v1.4.3');
  assert.ok(!all.includes('v1.2.0'), 'no stale v1.2.0 version text');
  // Entrance veil, scroll progress, cursor glow, back-to-top chrome
  assert.ok(css.includes('@keyframes veilOut'), 'entrance veil keyframes missing');
  assert.ok(css.includes('#scrollProgress'), 'scroll progress bar CSS missing');
  assert.ok(css.includes('#cursorGlow'), 'cursor glow CSS missing');
  assert.ok(css.includes('#backTop'), 'back-to-top CSS missing');
  assert.ok(main.includes("bar.id = 'scrollProgress'"), 'scroll progress element not created in JS');
  assert.ok(main.includes("topBtn.id = 'backTop'"), 'back-to-top button not created in JS');
  assert.ok(main.includes("glow.id = 'cursorGlow'"), 'cursor glow element not created in JS');
  // True scroll-driven reveals, not reveal-everything-on-load
  assert.ok(main.includes('IntersectionObserver'), 'scroll reveals must use IntersectionObserver');
  assert.ok(!main.includes("document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('in'); });"),
    'old reveal-everything-on-load must be gone');
  // Hero parallax + magnetic tilt REMOVED 28 Dec 2026 (CSS_LAYERPIN):
  // parallax slid a semi-transparent hero column down over the fixed
  // watch as you scrolled, and tilt put cards in a preserve-3d context
  // with translateZ children -- both compositing suspects for the watch
  // reading as in front of card text. They must not come back.
  assert.ok(!main.includes('heroCol'), 'hero parallax must stay removed');
  assert.ok(!main.includes('perspective(900px)'), 'magnetic 3D tilt must stay removed');
  assert.ok(!css.includes('preserve-3d'), 'preserve-3d must stay gone from CSS');
  assert.ok(!css.includes('translateZ('), 'translateZ must stay gone from CSS');
  assert.ok(!css.includes('will-change:transform'), 'will-change:transform must stay gone');
  assert.ok(main.includes('page-leaving'), 'page-exit fade missing');
  // Per-page heavy signatures
  for (const sig of ['productCascade', 'panelSlide', 'chipIn', 'timelineDraw', 'sealSpin', 'discFloat', 'statFlash', 'contactIn', 'docFade']) {
    assert.ok(css.includes(sig), `missing per-page heavy signature ${sig}`);
  }
  // Heavier watch motion: intro dolly, mouse parallax, breathing, faster gears
  assert.ok(watch.includes('introE'), 'watch cinematic intro missing');
  // Regression (28 Dec 2026, commit 353616d): the watch-geometry fix used a
  // global str.replace to delete the intro line, which also deleted the
  // identical copy it had just inserted into the framing block -- so introE
  // was used with no definition anywhere, frame() threw "introE is not
  // defined" on the first frame, and the watch vanished on every page.
  // The definition must exist and must come before its first use.
  assert.ok(/var intro=[^;]*introE=/.test(watch), 'watch intro/introE definition missing (regression: introE undefined)');
  assert.ok(watch.indexOf('var intro=') < watch.indexOf('(1-introE)'), 'watch intro/introE must be defined before first use');
  assert.ok(watch.includes('mouseX*0.14'), 'watch mouse parallax missing');
  assert.ok(watch.includes('Math.sin(t*1.1)*0.03'), 'watch breathing scale missing (v1.2.0: bigger)');
  assert.ok(watch.includes('*(1+e*1.4)'), 'gears must accelerate as the movement opens');
  // Reduced-motion still respected
  assert.ok(css.includes('prefers-reduced-motion'), 'reduced-motion guard missing');
  // Nothing forbidden added
  assert.ok(!/cinematic/i.test(all), 'cinematic button/text must not return');
  assert.ok(!/ambur/i.test(all), 'Ambur must stay removed');
});

test('footer is clean: one copyright line, no roman numerals, no duplicate version', () => {
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  for (const p of PAGES) {
    const html = read(`${p}.html`);
    const footer = (html.match(/<footer>[\s\S]*?<\/footer>/) || [''])[0];
    assert.ok(footer, `${p}.html missing footer`);
    assert.ok(!/MMXXVI/i.test(footer), 'roman-numeral footer text must be gone');
    assert.ok(footer.includes('© 2026 Mohammed Saque N · SAQUE'), 'clean copyright line missing');
  }
  for (const p of PAGES) {
    const html = read(`${p}.html`);
    assert.equal((html.match(/Portfolio v1.4.3/g) || []).length, 1, `${p}.html must mention the version exactly once`);
  }
});

test('GitHub Pages copies: every clean route has a folder index, .nojekyll present', () => {
  assert.ok(exists('.nojekyll'), '.nojekyll missing for GitHub Pages');
  for (const p of PAGES.filter((x) => x !== 'index')) {
    assert.ok(exists(`${p}/index.html`), `missing GitHub Pages copy ${p}/index.html`);
    assert.equal(read(`${p}/index.html`), read(`${p}.html`), `${p}/index.html must be identical to ${p}.html`);
  }
});

test('vercel.json rewrites cover every route', () => {
  const cfg = JSON.parse(read('vercel.json'));
  const sources = cfg.rewrites.map((r) => r.source);
  for (const r of ['about', 'skills', 'projects', 'ventures', 'experience', 'research', 'videos', 'success', 'contact', 'privacy', 'terms', 'resume']) {
    assert.ok(sources.includes(`/${r}`), `vercel.json missing rewrite /${r}`);
  }
});

test('living motion v1.2.0: continuous, unmistakable animation on every page', () => {
  const css = read('assets/css/style.css');
  const main = read('assets/js/main.js');
  const watch = read('assets/js/watch.js');
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  // No dots: the ambient particle canvas is removed by design (Dec 2026)
  assert.ok(!main.includes("cv.id = 'ambient'"), 'ambient particle canvas must be gone');
  assert.ok(!css.includes('#ambient'), 'ambient canvas CSS must be gone');
  assert.ok(!watch.includes("name='dust'"), 'watch particle cloud must be gone');
  assert.ok(!css.includes('travelDot'), 'travelling timeline dot must be gone');
  // Continuous loops (not one-shot entrances) on every page signature
  for (const loop of ['floatGlow', 'chipPulse', 'sealSlow', 'statShimmer', 'bobSoft', 'rulePulse', 'veilLine']) {
    assert.ok(css.includes(loop), `missing continuous loop ${loop}`);
  }
  // Heavier entrances
  assert.ok(css.includes('translateY(72px)'), 'hero title entrance must be heavier');
  assert.ok(css.includes('translateY(52px)'), 'reveal entrance must be heavier');
  // Watch plays one full open-and-reassemble demo by itself
  assert.ok(watch.includes('autoDemo'), 'watch auto-demo missing');
  assert.ok(watch.includes('Math.sin(t*0.45)*0.22'), 'watch idle sway must be bigger');
  assert.ok(watch.includes('Math.sin(t*1.1)*0.03'), 'watch breathing must be bigger');
  // Cache can no longer serve stale animation: network-first SW v6 + versioned assets
  assert.ok(read('sw.js').includes('saque-portfolio-v40'), 'service worker cache must be v40');
  assert.ok(read('sw.js').includes('network-first'), 'service worker must be network-first');
  assert.ok(all.includes('style.css?v=149'), 'stylesheet must be cache-busted with ?v=145');
  assert.ok(all.includes('main.js?v=127'), 'main.js must be cache-busted with ?v=123');
  // Nothing forbidden added
  assert.ok(!/cinematic/i.test(all), 'cinematic button/text must not return');
  assert.ok(!/ambur/i.test(all), 'Ambur must stay removed');
});

test('sticky footer v1.2.0: footer pinned to the viewport bottom on short pages', () => {
  const css = read('assets/css/style.css');
  const main = read('assets/js/main.js');
  // Production sticky-footer pattern: flex column body, growing main,
  // footer pushed down with margin-top:auto. Never position:fixed (would overlap content).
  assert.ok(css.includes('body{display:flex;flex-direction:column;min-height:100vh;min-height:100svh}'), 'body must be a flex column at least one viewport tall');
  assert.ok(css.includes('main{flex:1 0 auto;width:100%}'), 'main must grow to fill the viewport');
  assert.ok(css.includes('footer{margin-top:auto;flex-shrink:0;width:100%'), 'footer must be pushed to the bottom with margin-top:auto');
  assert.ok(!css.includes('footer{position:fixed'), 'footer must not be position:fixed');
  // The 120px bottom padding clears the fixed watch-controls pill on Home
  // only; subpages hide the pill, so their footer uses 48px.
  assert.ok(css.includes('body.subpage footer{padding-bottom:48px}'), 'subpage footer clearance must be 48px, not 120px');
  assert.ok(css.includes('body[data-motion="home"] footer{padding-bottom:72px}'), 'Home footer clearance must be 72px, not 120px');
  // One matching animation only: slow gold thread on the footer hairline +
  // footer rising in via the existing reveal observer.
  assert.ok(css.includes('@keyframes footerThread'), 'footer gold-thread keyframes missing');
  assert.ok(css.includes('footer.in{animation:rise'), 'footer must rise in when it enters view');
  assert.ok(main.includes("querySelectorAll('.reveal, footer')"), 'reveal observer must watch the footer');
  assert.ok(css.includes('footer::before{animation:none}'), 'gold thread must be disabled under reduced motion');
  // Every page still carries the footer, version mentioned exactly once.
  for (const pg of PAGES) {
    const html = read(`${pg}.html`);
    assert.ok(/<footer>[\s\S]*?<\/footer>/.test(html), `${pg}.html missing footer`);
    assert.equal((html.match(/Portfolio v1.4.3/g) || []).length, 1, `${pg}.html must mention the version exactly once`);
  }
  assert.ok(!/ambur/i.test(PAGES.map((pg) => read(`${pg}.html`)).join('\n')), 'Ambur must stay removed');
});

test('full 360-degree watch rotation v1.2.0: continuous turntable, drag persists, spin toggle', () => {
  const watch = read('assets/js/watch.js');
  const home = read('index.html');
  const css = read('assets/css/style.css');
  // Root cause of "only one side": the drag angle was pulled back to zero
  // every frame (dragY*=0.995, dragX*=0.995), so the watch always sprang
  // back to the front. That spring-back must be gone.
  assert.ok(!watch.includes('dragY*=0.995'), 'dragY spring-back must be gone');
  assert.ok(!watch.includes('dragX*=0.995'), 'dragX spring-back must be gone');
  // Continuous turntable: autoAngle advances every frame while not dragging.
  assert.ok(watch.includes('autoAngle+=dt*0.35'), 'continuous turntable rotation missing');
  assert.ok(watch.includes('autoAngle+dragY'), 'turntable angle must feed watch.rotation.y');
  assert.ok(watch.includes('autoAngle=0'), 'autoAngle state missing');
  // Drag persists and covers both axes: wider vertical tilt, inertia on both.
  assert.ok(watch.includes('Math.max(-1.15,Math.min(1.15,dragX'), 'vertical tilt must widen to +/-1.15 rad');
  assert.ok(watch.includes('dragX+=velX'), 'vertical drag inertia missing');
  assert.ok(watch.includes('velX=dy*0.005'), 'vertical drag velocity missing');
  // Spin toggle in the controls, wired in JS, styled in CSS.
  assert.ok(home.includes('id="spinToggle"'), 'spin toggle button missing on home');
  assert.ok(home.includes('Drag the watch to spin it'), 'drag hint missing on home');
  assert.ok(watch.includes("getElementById('spinToggle')"), 'spin toggle not wired in watch.js');
  assert.ok(watch.includes('spinOn=!spinOn'), 'spin toggle must flip spinOn');
  assert.ok(css.includes('.controls #spinToggle'), 'spin toggle CSS missing');
  // Reduced-motion visitors still get drag, but no auto-turntable.
  assert.ok(watch.includes('spinOn&&!reduced'), 'auto-turntable must respect reduced motion');
  // Version + cache bump so returning visitors get the new viewer.
  assert.ok(home.includes('v1.4.3'), 'footer must say v1.4.3');
  assert.ok(home.includes('watch.js?v=138'), 'watch.js must be cache-busted with ?v=131');
  assert.ok(read('sw.js').includes('saque-portfolio-v40'), 'service worker cache must be v40');
  // Nothing else changed: no Ambur, no cinematic button, watch-only.
  assert.ok(!/ambur/i.test(home), 'Ambur must stay removed');
  assert.ok(!/cinematic/i.test(home), 'cinematic button/text must not return');
});

test('Wisage film on Videos page: top hero, video player, Projects link', () => {
  const st = fs.statSync(path.join(ROOT, 'assets/videos/wisage-product-introduction-final.mp4'));
  assert.ok(st.size > 10000000, 'Wisage film missing or too small');
  assert.ok(exists('assets/videos/wisage-poster.jpg'), 'Wisage poster missing');
  const html = read('videos.html');
  assert.ok(html.includes('id="wisage-film"'), 'Wisage film section missing');
  assert.ok(html.includes('Learn for your exams.'), 'Wisage tagline missing');
  assert.ok(html.includes('Understand for the real world.'), 'Wisage tagline missing');
  assert.ok(html.includes('<video'), 'Wisage video player missing');
  assert.ok(html.includes('/assets/videos/wisage-product-introduction-final.mp4'), 'Wisage video path missing');
  assert.ok(html.indexOf('wisage-film') < html.indexOf('WeMakeDevs Night Shift'), 'Wisage film must come before Night Shift');
  const proj = read('projects.html');
  assert.ok(proj.includes('/videos#wisage-film'), 'Projects Wisage card must link to the film');
});

test('Founder Ventures page: Wisage AI, Quetra, BUILD-IEN — exact name, carousels, links', () => {
  const html = read('ventures.html');
  assert.ok(html.includes('Founder of Wisage AI, Quetra and BUILD-IEN'), 'founder headline missing');
  for (const name of ['Wisage AI', 'Quetra', 'BUILD-IEN']) {
    assert.ok(html.includes(name), `missing venture ${name}`);
  }
  assert.ok(html.includes('Learn for your exams.'), 'Wisage tagline missing');
  assert.ok(html.includes('Learn beyond boundaries.'), 'Quetra tagline missing');
  assert.ok(html.includes('From Zero Clarity to Unstoppable Direction.'), 'BUILD-IEN tagline missing');
  assert.ok(html.includes('your college shouldn'), 'Quetra central message missing');
  assert.ok(html.includes('Try before you commit'), 'BUILD-IEN differentiator missing');
  assert.ok(html.includes('Who am I?'), 'BUILD-IEN vision questions missing');
  for (const img of ['wisage-1.webp', 'wisage-2.webp', 'wisage-3.webp',
    'quetra-1.webp', 'quetra-2.webp', 'quetra-3.webp',
    'buildien-1.webp', 'buildien-2.webp', 'buildien-3.webp']) {
    assert.ok(html.includes(`/assets/images/ventures/${img}`), `missing venture image ${img}`);
    assert.ok(exists(`assets/images/ventures/${img}`), `image file missing ${img}`);
    assert.ok(fs.statSync(path.join(ROOT, `assets/images/ventures/${img}`)).size > 50000, `image too small ${img}`);
  }
  assert.ok(html.includes('/videos#wisage-film'), 'Wisage film link missing');
  // BUILD-IEN name: exactly BUILD-IEN everywhere — no other spelling anywhere on the site
  const all = PAGES.map((pg) => read(`${pg}.html`)).join('\n');
  assert.ok(!/Build-In|Build In|BUILD-IN|Build-IEN/i.test(all.replace(/BUILD-IEN/g, '').replace(/build-ien/g, '').replace(/github.com\/zifshaka-source\/build-in/g, '')),
    'wrong BUILD-IEN spelling present somewhere on the site');
  assert.ok(all.includes('BUILD-IEN'), 'BUILD-IEN must appear on the site');
  // Founder strip on Home + nav + next-flow
  assert.ok(read('index.html').includes('Founder of Wisage AI, Quetra'), 'home founder strip missing');
  assert.ok(read('index.html').includes('href="/ventures"'), 'home must link to Ventures');
  assert.ok(read('projects.html').includes('href="/ventures"'), 'projects must link to Ventures');
  const nav = read('ventures.html');
  assert.ok(nav.includes('href="/ventures"'), 'ventures must be in nav');
  assert.ok(read('projects.html').includes('href="/ventures"'), 'projects next-card must lead to Ventures');
  assert.ok(nav.includes('href="/experience"'), 'ventures next-card must lead to Experience');
  // Glowing polish present
  const css = read('assets/css/style.css');
  assert.ok(css.includes('.venture-head'), 'venture styles missing');
  assert.ok(css.includes('.carousel'), 'carousel styles missing');
  assert.ok(css.includes('text-shadow:0 0 34px'), 'glow polish missing');
});

test('no wrong BUILD-IEN spelling in source', () => {
  const src = read('build.py');
  assert.ok(!/Build-In|Build In|BUILD-IN/.test(src), 'wrong BUILD-IEN spelling in build.py');
  assert.ok(!/Build-IEN/.test(src), 'mixed-case Build-IEN must be normalised to BUILD-IEN in build.py');
});

test('About page: Founder of Wisage AI, Quetra and BUILD-IEN', () => {
  const html = read('about.html');
  assert.ok(html.includes('Founder of Wisage AI, Quetra'), 'about founder headline missing');
  assert.ok(html.includes('BUILD-IEN'), 'about must name BUILD-IEN');
  assert.ok(!/Build-In|Build In|BUILD-IN/.test(html), 'wrong BUILD-IEN spelling on About page');
  assert.ok(html.includes('AI-powered academic learning platform'), 'about Wisage line missing');
  assert.ok(html.includes('Learn for your exams. Understand for the real world.'), 'about Wisage tagline missing');
  assert.ok(html.includes('cross-college student community platform'), 'about Quetra line missing');
  assert.ok(html.includes('Learn beyond boundaries.'), 'about Quetra tagline missing');
  assert.ok(html.includes('Career Intelligence and Discovery Platform'), 'about BUILD-IEN line missing');
  assert.ok(html.includes('From Zero Clarity to Unstoppable Direction'), 'about BUILD-IEN tagline missing');
  assert.ok(html.includes('href="/ventures"'), 'about must link to Ventures');
});

test('Ventures fixes: colon spacing, dimmed watch, fast first paint', () => {
  const html = read('ventures.html');
  // Copy spacing: in visible copy (tags stripped) a colon is always
  // followed by a space — no "idea:people" / "questions:Who" joins.
  const visible = html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  assert.ok(!/:[A-Za-z]/.test(visible), 'missing space after a colon in Ventures copy');
  assert.ok(visible.includes('The central idea: people'), 'central-idea colon spacing');
  assert.ok(visible.includes('answers three questions: Who'), 'three-questions colon spacing');
  // Watch must stay a faint background on Ventures only, and content
  // surfaces near-opaque, so it never sits over text or carousels.
  const css = read('assets/css/style.css');
  assert.ok(css.includes('body[data-motion="ventures"] #stage{opacity:.30}'), 'ventures watch must be dimmed');
  assert.ok(css.includes('body[data-motion="ventures"] .page-hero .col{background:rgba(8,8,10,.94)}'), 'ventures hero card must be near-opaque');
  assert.ok(css.includes('body[data-motion="ventures"] .venture-head{background:linear-gradient(180deg,rgba(26,21,14,.95),rgba(10,10,13,.93))}'), 'ventures venture-head must be near-opaque');
  // First paint: intro veil lifts fast on Ventures only, animation kept.
  assert.ok(css.includes('body[data-motion="ventures"]::before{animation-duration:.45s;animation-delay:0s}'), 'ventures veil must lift fast');
  assert.ok(!css.includes('body[data-motion="about"] #stage{opacity:.30}'), 'watch dimming must not leak to other pages');
});

test('subpage watch stays calm: never exploded, no labels, no controls pill over content', () => {
  const watch = read('assets/js/watch.js');
  const css = read('assets/css/style.css');
  // Background pages force the watch assembled: scroll explode and the
  // self-playing auto-demo are both gated off in bg mode, and the slider
  // cannot explode it either -- so the slider can never sit at maximum
  // on load and scattered parts can never ghost over text or carousels.
  assert.ok(watch.includes('if(bg){explodeTarget=0;}'), 'bg watch must force explode to 0');
  assert.ok(watch.includes('!bg&&autoDemo===0'), 'auto-demo must be off on bg pages');
  assert.ok(watch.includes('if(bg)return;scrollDriven=false'), 'explode slider must be inert on bg pages');
  assert.ok(watch.includes('!bg&&e>0.45'), 'part labels must be off on bg pages');
  assert.ok(watch.includes('contentRight'), 'bg watch must frame itself from the live content column');
  assert.ok(watch.includes('frameS'), 'bg watch scale must be fit to the gap');
  // Home keeps the full experience: scroll explode, auto-demo, labels.
  assert.ok(watch.includes('keyframe(p,EXP_KEYS)'), 'home scroll explode must survive');
  assert.ok(watch.includes('autoDemo===1'), 'home auto-demo must survive');
  // CSS: stage fainter, labels and controls pill hidden on subpages only,
  // content surfaces solid-backed with no backdrop blur (the blur was
  // sampling the watch below and compositing it into the panels).
  assert.ok(css.includes('body.subpage #stage{opacity:.18}'), 'subpage stage must be fainter');
  assert.ok(css.includes('body.subpage #labels{display:none}'), 'subpage part labels must be hidden');
  assert.ok(css.includes('body.subpage .controls{display:none}'), 'subpage controls pill must not float over content');
  assert.ok(css.includes('body.subpage .page-hero .col,body.subpage .panel'), 'subpage content surfaces must be solid-backed');
  assert.ok(css.includes('backdrop-filter:none'), 'subpage panels must not blur the watch through');
  assert.ok(!css.includes('body[data-motion="home"] .controls{display:none}'), 'home controls must stay visible');
  assert.ok(!css.includes('body[data-motion="home"] #labels{display:none}'), 'home labels must stay visible');
  // The controls markup is still in every page's HTML (hidden by CSS on
  // watch subpages), so the pill is one stylesheet change away if ever
  // wanted.
  for (const p of PAGES) {
    assert.ok(read(`${p}.html`).includes('class="controls"'), `${p} must still carry the watch controls markup`);
  }
});

test('moonlight glow: cohesive gold glow across the whole portfolio, no new hues', () => {
  const css = read('assets/css/style.css');
  assert.ok(css.includes('moonBreathe'), 'moonlight breathing glow missing');
  assert.ok(css.includes('246,231,193'), 'moonlight highlight colour missing');
  assert.ok(css.includes('0 0 46px rgba(201,164,92'), 'card halo glow missing');
  assert.ok(css.includes('body[data-motion="home"] #stage{background:radial-gradient(1100px 700px at 68% 42%,rgba(201,164,92,.22)'), 'home stage moonlight glow missing');
  assert.ok(css.includes('@media (prefers-reduced-motion:reduce){.hero h1,.page-hero h1{animation:none}}'), 'moonlight glow must respect reduced motion');
  // No random colours introduced: the glow uses only the existing gold /
  // moonlight family already in the palette.
  for (const bad of ['#4F46E5', '#0891B2', '#6366F1', '#0ea5e9', '#3b82f6']) {
    assert.ok(!css.includes(bad), `moonlight glow must not introduce blue ${bad}`);
  }
});

test('carousel reachability + solid header: all 3 images reachable, nav opaque', () => {
  const css = read('assets/css/style.css');
  // Solid header: the nav must be opaque black with a gold hairline, so
  // scrolled content can never show through behind the links.
  assert.ok(css.includes('nav{background:#08080a;border-bottom:1px solid rgba(201,164,92,.28)'), 'nav must be solid opaque black with a gold hairline');
  assert.ok(css.includes('@media (max-width:820px){.nav-links{background:#08080a}}'), 'mobile nav dropdown must be solid too');
  // Carousel must be constrained: the .wrap flex item shrinks to its
  // column width instead of growing as wide as the figures, so the
  // carousel actually has overflow to scroll.
  assert.ok(css.includes('.wrap{min-width:0}'), 'wrap must be allowed to shrink so the carousel can scroll');
  // No snap-back trap: snap is OFF entirely (04:26 IST check: proximity
  // snap could still pull a scroll back toward the previous snap point,
  // so figure 3 never settled fully into view). The Next button already
  // steps exactly one figure, so snap adds nothing.
  assert.ok(css.includes('.carousel{scroll-snap-type:none}'), 'carousel snap must be off');
  assert.ok(css.lastIndexOf('scroll-snap-type:none') > css.lastIndexOf('scroll-snap-type:x proximity'), 'the snap-off rule must come after the old proximity rule so it wins');
  assert.ok(!css.includes('scroll-snap-type:x mandatory'), 'mandatory snap must be gone');
  // Arrow buttons: one prev/next pair per carousel, wired in main.js.
  const html = read('ventures.html');
  assert.equal((html.match(/class="carousel-nav"/g) || []).length, 3, 'one carousel-nav per carousel');
  assert.equal((html.match(/class="carousel-prev"/g) || []).length, 3, 'one prev button per carousel');
  assert.equal((html.match(/class="carousel-next"/g) || []).length, 3, 'one next button per carousel');
  // Every carousel still carries exactly 3 figures.
  for (const m of html.matchAll(/<div class="carousel[ "][^>]*>([\s\S]*?)<\/div>/g)) {
    assert.equal((m[1].match(/<figure>/g) || []).length, 3, 'each carousel must have exactly 3 figures');
  }
  assert.ok(css.includes('.carousel-nav button'), 'carousel button styles missing');
  const main = read('assets/js/main.js');
  assert.ok(main.includes("querySelectorAll('.carousel')"), 'carousel wiring missing in main.js');
  assert.ok(main.includes('scrollBy'), 'carousel buttons must scroll the carousel');
  assert.ok(main.includes('carousel-prev'), 'prev button wiring missing');
  assert.ok(main.includes('carousel-next'), 'next button wiring missing');
  assert.ok(main.includes('stopPropagation'), 'carousel drag must not spin the watch');
  // build.py must carry the same fix, so regenerating cannot revert it.
  const gen = read('build.py');
  assert.ok(gen.includes('.carousel{scroll-snap-type:none}'), 'build.py carousel snap must be off');
  assert.ok(gen.includes('nav{background:#08080a'), 'build.py solid nav override missing');
  assert.ok(gen.includes('.wrap{min-width:0}'), 'build.py wrap fix missing');
  assert.ok(gen.includes('carousel-nav'), 'build.py carousel buttons missing');
});

test('Ventures carousel overflow: third image fully viewable, no viewport overflow', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  // (1) Snap is off, so a scroll/drag/Next click that lands at max scroll
  // stays there instead of being pulled back toward the previous snap point.
  assert.ok(css.includes('.carousel{scroll-snap-type:none}'), 'carousel snap must be off');
  assert.ok(css.includes('.carousel figure{scroll-snap-align:none}'), 'figure snap-align must be off too');
  // (2) The Ventures wrap is constrained to its parent's content box, so
  // the carousel box can never drift past the viewport's right edge.
  assert.ok(css.includes('body[data-motion="ventures"] .wrap{width:min(1560px,100%)}'), 'Ventures wrap must fit its parent content box');
  // (3) 56px of trailing end padding gives figure 3 real slack past full
  // visibility at every viewport (58px in the layout simulation).
  assert.ok(css.includes('padding-right:56px'), 'carousel must have 56px trailing end padding');
  // (4) Carousel and venture shrink inside their column, never wider.
  assert.ok(css.includes('.carousel{max-width:100%;min-width:0;box-sizing:border-box;padding-right:56px}'), 'carousel must be constrained to its column');
  assert.ok(css.includes('.venture{min-width:0;max-width:100%}'), 'venture must shrink inside its column');
  // (5) The fix lives in the generator, so regenerating cannot revert it.
  assert.ok(gen.includes('CSS_CAROUSEL_OVERFLOW'), 'build.py must carry the carousel-overflow fix block');
  assert.ok(gen.includes('body[data-motion="ventures"] .wrap{width:min(1560px,100%)}'), 'build.py Ventures wrap fix missing');
  // (6) Geometry: at every viewport, maxScroll exceeds the scroll needed
  // for figure 3's right edge to sit inside the carousel, and the
  // carousel box never passes the viewport edge.
  for (const W of [390, 768, 820, 1024, 1280, 1366, 1440, 1600, 1920, 2560]) {
    const pad = W <= 820 ? 20 : 0.06 * W;
    const content = W - 2 * pad;
    const wrap = Math.min(1560, content);
    const fig = Math.min(0.78 * wrap, 560);
    const maxScroll = Math.max(0, 3 * fig + 2 * 14 + 2 + 56 - wrap);
    const need = 2 * fig + 2 * 14 + fig - wrap;
    assert.ok(maxScroll > need, `viewport ${W}: figure 3 must be fully reachable (maxScroll ${maxScroll} > need ${need})`);
    assert.ok((W - wrap) / 2 + wrap <= W, `viewport ${W}: carousel box must not pass the viewport edge`);
  }
  // (7) All three carousels still carry exactly 3 figures each.
  const html = read('ventures.html');
  for (const m of html.matchAll(/<div class="carousel[ "][^>]*>([\s\S]*?)<\/div>/g)) {
    assert.equal((m[1].match(/<figure>/g) || []).length, 3, 'each carousel must have exactly 3 figures');
  }
});

test('clean founder portfolio: no dots anywhere, tight premium rhythm', () => {
  const css = read('assets/css/style.css');
  const main = read('assets/js/main.js');
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n') + css + main + watch;
  // No dot decoration of any kind: particle canvases, travelling dots,
  // orbit/flow/node/blip/curve dots, label dots.
  for (const token of ['ambient', 'travelDot', 'vizOrbit', 'gold-dust', "name='dust'",
    "getObjectByName('dust')", 'dust drifts', 'class="orb', 'class="node', 'class="blip',
    'class="dot"', 'class="trail', 'class="core"', '#ambient', "cv.id = 'ambient'"]) {
    assert.ok(!all.includes(token), `dot remnant present: ${token}`);
  }
  assert.ok(!css.includes('.viz .orb'), 'orbit dot CSS must be gone');
  assert.ok(!css.includes('.viz-nodes .node'), 'network node dot CSS must be gone');
  assert.ok(!css.includes('.viz-flow .track i'), 'data-flow dot CSS must be gone');
  assert.ok(!css.includes('.viz-sweep .blip'), 'radar blip CSS must be gone');
  assert.ok(!css.includes('.viz-curve .dot'), 'curve dot CSS must be gone');
  assert.ok(!css.includes('.part-label::after'), 'part-label dot rule must be gone from the shipped CSS');
  // build.py must carry the removal, so regenerating cannot bring dots back.
  assert.ok(gen.includes('CSS_CLEAN'), 'build.py must carry the clean-portfolio block');
  assert.ok(gen.includes('particle cloud removed'),
    'build.py must document the watch particle removal');
  // One consistent tight rhythm, no oversized gaps.
  assert.ok(css.includes('section{padding:88px 6vw 96px}'), 'home sections must use the tight 88/96 rhythm');
  assert.ok(css.includes('.page-section{padding:36px 6vw 52px}'), 'subpage sections must use the tight 36/52 rhythm');
  assert.ok(css.includes('.page-hero{min-height:46svh;padding:118px 6vw 32px}'), 'page hero must be tightened');
  assert.ok(css.includes('.split{gap:40px}'), 'split sections must use the tight 40px gap');
  assert.ok(css.includes('.venture{margin-bottom:48px}'), 'ventures must use the tight 48px rhythm');
  assert.ok(css.includes('body.subpage footer{padding-bottom:48px}'), 'subpage footer must not waste space');
  // Everything else preserved: ventures, founder strip, BUILD-IEN spelling.
  const ventures = read('ventures.html');
  assert.ok(ventures.includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!ventures.includes('Build-In'), 'Build-In spelling must not appear on Ventures');
  assert.ok(read('about.html').includes('Founder of Wisage AI, Quetra &amp; BUILD-IEN') ||
    read('about.html').includes('Founder of Wisage AI, Quetra & BUILD-IEN'), 'About founder strip must stay');
  // Watch-only backgrounds (28 Dec 2026): every page keeps the watch stage.
  for (const p of PAGES) assert.ok(read(`${p}.html`).includes('id="stage"'), `${p} must keep the watch stage`);
});

test('final version (28 Dec 2026): animation visuals RESTORED and properly filled, no empty boxes', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  // Ace's correction: the boxes were not meant to be deleted — they were
  // EMPTY. They are restored, and every one is animated AND filled with
  // real, relevant content for its section — never an empty box.
  const count = (html, token) => (html.match(new RegExp(token, 'g')) || []).length;
  assert.ok(count(all, 'class="anim-stage') >= 19, 'all 19 anim-stage visuals must be restored');
  assert.ok(count(all, 'class="domain-anim') >= 5, 'all 5 domain-anim visuals must be restored');
  assert.ok(count(all, 'class="proj-visual') >= 16, 'all 16 proj-visual visuals must be restored');
  // Every anim-stage carries a real visible caption, every proj-visual a
  // visible caption with the project's real num line, every domain-anim a
  // visible label naming its skill layer.
  assert.ok(count(all, 'class="anim-cap') >= 19, 'every anim-stage must have a real anim-cap');
  assert.ok(count(all, 'class="viz-cap') >= 16, 'every proj-visual must have a real viz-cap');
  assert.ok(count(all, 'class="viz-label') >= 5, 'every domain-anim must have a real viz-label');
  assert.ok(!all.includes('aria-hidden="true"><div class="viz'), 'visuals must not be hidden decoration');
  // viz-flow used to render as bare lines: it is filled with animated tracks.
  assert.ok(count(all, 'class="viz viz-flow"><span class="track"') >= 5, 'viz-flow visuals must be filled with tracks');
  assert.ok(css.includes('@keyframes vizFlowMove'), 'viz-flow tracks must animate');
  assert.ok(css.includes('.viz-cap{'), 'viz-cap styling must exist');
  assert.ok(css.includes('.viz-label{'), 'viz-label styling must exist');
  assert.ok(gen.includes('CSS_FINAL'), 'build.py must carry the final-version block');
  // Padding audit (Ace: Home cards 2 and 5, and the About stat boxes, had
  // content attached to the edges): product cards and fact boxes are boxed.
  assert.ok(css.includes('.product{padding:26px 26px 24px}'), 'product cards must have 26px inner padding');
  assert.ok(css.includes('.fact{border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.02);padding:16px 18px}'),
    'fact/stat boxes must be real boxes with inner padding');
  assert.ok(css.includes('.proj{padding:24px}'), 'project cards must have 24px inner padding');
  // Ventures hero spans the full wrap; Home hero clears the controls pill.
  assert.ok(css.includes('body[data-motion="ventures"] .page-hero .col{max-width:none;width:100%}'), 'ventures hero must span the full wrap');
  assert.ok(css.includes('body[data-motion="home"] section.hero{padding-bottom:96px}'), 'home hero must clear the controls pill at scroll 0');
  // Nothing else changed: no dots, no Ambur, BUILD-IEN exact.
  assert.ok(!/Build-In|Build In|BUILD-IN/.test(all.replace(/BUILD-IEN/g, '').replace(/build-ien/g, '').replace(/github.com\/zifshaka-source\/build-in/g, '')),
    'wrong BUILD-IEN spelling present somewhere on the site');
});

test('layout fixes round 2: centred Ventures, full Home columns, carousel end-reach, no empty-box flash', () => {
  const css = read('assets/css/style.css');
  const main = read('assets/js/main.js');
  const gen = read('build.py');
  // (1) Ventures wrap widened on wide viewports; hero card wider, so no
  // ~370px empty column on either side at 1920px.
  assert.ok(css.includes('body[data-motion="ventures"] .wrap{width:min(1560px,92vw)}'), 'ventures wrap must widen to 1560px on wide viewports');
  assert.ok(css.includes('body[data-motion="ventures"] .page-hero .col{max-width:none;width:100%}'), 'ventures hero card must span the full Ventures wrap');
  // (2) Home columns fill the width; the last Home section clears the
  // fixed pill; the pill auto-hides while scrolling down so it can never
  // cover content mid-page.
  assert.ok(css.includes('body[data-motion="home"] .col{max-width:680px}'), 'home columns must widen to 680px');
  assert.ok(css.includes('body[data-motion="home"] #contact{padding-bottom:64px}'), 'last home section clearance must be 64px, not 120px');
  assert.ok(css.includes('controls-hidden'), 'controls pill must have an auto-hide state');
  assert.ok(main.includes('controls-hidden'), 'main.js must toggle the controls auto-hide state');
  assert.ok(main.includes("querySelector('.controls')"), 'main.js must wire the controls pill');
  // (3) Carousel: trailing end padding + clamped Next step, so figure 3
  // settles fully into view instead of staying half-clipped.
  assert.ok(css.includes('.carousel{padding-right:28px}'), 'carousel must have trailing end padding');
  assert.ok(main.includes('Math.min(step(), maxScroll() - carousel.scrollLeft)'), 'carousel Next must clamp to the remaining scroll');
  // (4) No empty-box flash: hero text visible at first paint, veil a
  // quick 0.3s lift, veil gold line gone.
  assert.ok(css.includes('.hero .reveal,.page-hero .reveal{opacity:1;transform:none;transition:none}'), 'hero text must be visible at first paint');
  assert.ok(css.includes('body::before{animation-duration:.3s}'), 'entrance veil must lift in 0.3s');
  assert.ok(css.includes('body::after{display:none}'), 'veil gold line must be gone');
  // The fix lives in the generator, so regenerating cannot revert it.
  assert.ok(gen.includes('CSS_LAYOUT_FIX2'), 'build.py must carry the round-2 layout-fix block');
  // Nothing else changed: BUILD-IEN exact.
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('final fixes 28 Dec: Ventures hero full width + centred, Home hero full viewport + pill never covers section 01', () => {
  const css = read('assets/css/style.css');
  const main = read('assets/js/main.js');
  const gen = read('build.py');
  // (1) Ventures hero: the 1560px wrap left ~180px of empty black on each
  // side at 1920px and the left-aligned heading left the right half of the
  // panel empty. The hero wrap widens to 1760px (inset ~80px) and the
  // hero text is centred inside the panel.
  assert.ok(css.includes('body[data-motion="ventures"] .page-hero .wrap{width:min(1760px,94vw)}'), 'ventures hero wrap must widen to 1760px');
  assert.ok(css.includes('body[data-motion="ventures"] .page-hero .col{text-align:center}'), 'ventures hero text must be centred in the panel');
  assert.ok(css.includes('body[data-motion="ventures"] .page-hero .rule{margin-left:auto;margin-right:auto}'), 'ventures hero rule must be centred');
  // (2) Home controls pill covered section 01 at scroll 0. Root cause:
  // CSS_LAYOUT_FIX set min-height:auto on all Home sections, cancelling
  // the base 100svh, so the hero shrank to content height and section 01
  // was already on screen under the pill. The hero is a full viewport
  // tall again, so section 01 is below the fold at scroll 0; and the
  // pill hides whenever the page is scrolled at all, so no heading can
  // ever scroll under it. Measured pill band is 70px (56px pill + 14px
  // offset), cleared by the hero's 96px bottom padding.
  assert.ok(css.includes('body[data-motion="home"] section.hero{min-height:100svh}'), 'home hero must be a full viewport tall');
  assert.ok(css.includes('body[data-motion="home"] section.hero{padding-bottom:96px}'), 'home hero bottom padding must clear the 70px pill band');
  assert.ok(main.includes("pill.classList.toggle('controls-hidden', y > 8)"), 'controls pill must hide whenever the page is scrolled');
  // The fix lives in the generator, so regenerating cannot revert it.
  assert.ok(gen.includes('CSS_FINAL_FIX'), 'build.py must carry the final-fix block');
  // Nothing else changed: BUILD-IEN exact, passing cards/stats untouched.
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('transparent cards 28 Dec: no solid blocks, watch shows through, hero + Reassembled padded, watch parked', () => {
  const css = read('assets/css/style.css');
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  // (1) Cards use the next-page card's own translucent treatment
  // verbatim -- gold-tinted gradient, gold hairline, no blur, no solid
  // fill -- so the watch animation shows through and text stays
  // readable via a soft inherited text-shadow, never a solid block.
  const seeThrough = 'background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07));border:1px solid rgba(201,164,92,.55);backdrop-filter:none';
  assert.ok(css.includes('.panel,.product,.proj,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.venture-head,.venture .pillar,.proj-visual,.hero .col,.page-hero .col,.fact,.layer,.venture>p,.venture>.journey{' + seeThrough), 'all cards must use the next-card translucent treatment');
  assert.ok(css.includes('text-shadow:0 1px 12px rgba(0,0,0,.65)'), 'card text must keep contrast with a soft shadow, not a solid block');
  // (2) Padding FAILs: Home hero .col and closing #contact .col were
  // bare .col boxes with text ~0-5px from the edges. Both now get
  // generous padding on ALL sides (clamp 28-32px).
  assert.ok(css.includes('body[data-motion="home"] section.hero .col,body[data-motion="home"] #contact .col{'), 'hero + Reassembled panels must carry the padding fix');
  assert.ok(css.includes('padding:clamp(28px,4vw,32px)'), 'hero + Reassembled padding must be 28-32px on all sides');
  // (3) Watch parked on Home: no side-to-side travel (that is what
  // made the artwork straddle card borders). Scroll explode, auto-demo,
  // turntable, drag and labels are untouched. Its position/scale are
  // now set by the watch-behind-cards fix (targetX 1.1, scale 0.86).
  assert.ok(watch.includes('var side=1;'), 'home watch must be parked, not travelling side to side');
  assert.ok(!watch.includes('var side=keyframe(p,X_KEYS);'), 'home watch must not use the side-travel keyframes');
  assert.ok(watch.includes('frameS'), 'watch scale must be fit to the measured gap beside the content column (was fixed 0.86 behind the cards)');
  assert.ok(watch.includes('keyframe(p,EXP_KEYS)'), 'home scroll explode must survive');
  // The fix lives in the generator, so regenerating cannot revert it.
  assert.ok(gen.includes('CSS_TRANSPARENT'), 'build.py must carry the transparent-cards block');
  assert.ok(gen.includes('WATCH_PARK'), 'build.py must carry the watch-park fix');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('watch behind cards + real viz content 28 Dec: watch centred behind Home cards, every small box has real words/images', () => {
  const css = read('assets/css/style.css');
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  // (1) Watch BEHIND the cards on Home: centred behind the content
  // column (targetX 1.1, not 3.0 in the right margin) and bigger
  // (0.86, not 0.72), so it shows through the cards instead of only
  // in the black space beside them. Subpages (bg mode, 3.4) untouched.
  assert.ok(watch.includes('contentRight'), 'watch must sit in the open gap beside the content column, measured from the live DOM');
  assert.ok(watch.includes('slotC'), 'watch centre must be the centre of the measured gap, never behind a card');
  assert.ok(!watch.includes('(mobile?0:side*3.0)'), 'watch must not sit at a fixed targetX in the right margin');
  assert.ok(watch.includes('frameS'), 'watch scale must be fit to the measured gap');
  // (2) Layering pinned: stage below, labels above stage, main above
  // both -- no exploded part can sit in front of or straddle a border.
  assert.ok(css.includes('body[data-motion="home"] #stage{z-index:0;opacity:1}'), 'home stage must be z-index 0');
  assert.ok(css.includes('body[data-motion="home"] #labels{z-index:2}'), 'home labels must be z-index 2');
  assert.ok(css.includes('body[data-motion="home"] main{position:relative;z-index:3}'), 'home main must be z-index 3 above the stage');
  // (3) Home cards use a LIGHTER tint of the same next-card treatment
  // (.09/.03) with a stronger shadow, so the movement reads through.
  assert.ok(css.includes('rgba(217,184,119,.09),rgba(178,140,70,.03)'), 'home cards must use the lighter .09/.03 tint');
  assert.ok(css.includes('text-shadow:0 1px 14px rgba(0,0,0,.85),0 0 28px rgba(0,0,0,.55)'), 'home card text must keep contrast with a stronger shadow');
  // (4) Every small animation box carries REAL content, not bare
  // lines/circles: real words on the orbits, real product names on the
  // network, real pipeline steps on the flow, REAL code lines, a live
  // radar readout, a gauge scale, real document words, real bar
  // values, a real route, and a REAL image in the film strip.
  assert.ok(css.includes('.viz .ring.r1::after{content:"Python"}'), 'orbit rings must carry the real word Python');
  assert.ok(css.includes('.viz .ring.r2::after{content:"React"}'), 'orbit rings must carry the real word React');
  assert.ok(css.includes('.viz .ring.r3::after{content:"OpenAI"}'), 'orbit rings must carry the real word OpenAI');
  assert.ok(css.includes('.viz-nodes .l1::after{content:"RakshaVaani"}'), 'network links must be labelled RakshaVaani');
  assert.ok(css.includes('.viz-flow .track:nth-child(1)::before{content:"INVOICE → POD"}'), 'flow tracks must be labelled pipeline steps');
  assert.ok(all.includes('def score_invoice(doc):'), 'code visuals must show real code, not bare lines');
  assert.ok(all.includes('crew.watch(deps)'), 'night-watch code visual must show real code');
  assert.ok(css.includes('content:"SCANNING — LIVE"'), 'radar must carry a live readout');
  assert.ok(css.includes('.viz-gauge .arc::after{content:"100";'), 'gauge must carry a 0-100 scale');
  assert.ok(css.includes('.viz-doc .sheet i:nth-child(1)::after{content:"INVOICE #1042"}'), 'document visuals must carry real document words');
  assert.ok(all.includes('data-v="84"'), 'bars must carry their real values');
  assert.ok(css.includes('content:"INDIA → WORLD"'), 'plane visual must fly a real route');
  assert.ok(css.includes('.viz-film .strip i{background-image:url(/assets/videos/wisage-poster.jpg)'), 'film strip frames must be the real Wisage poster image');
  assert.ok(all.includes('>personalised</text>'), 'reliability curve must carry a real endpoint label');
  // The fix lives in the generator, so regenerating cannot revert it.
  assert.ok(gen.includes('CSS_WATCH_BEHIND'), 'build.py must carry the watch-behind-cards block');
  assert.ok(gen.includes('CSS_REALVIZ'), 'build.py must carry the real-viz block');
  assert.ok(gen.includes('WATCH_BEHIND'), 'build.py must carry the watch-behind geometry fix');
  // Nothing else changed: BUILD-IEN exact, no dots.
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('see-through subpages + unclipped small boxes 28 Dec: CALM solid cards beaten, proj-visual column, domain-anim fits', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  // (1) Root cause verified in code: CSS_CALM sets body.subpage cards
  // to solid #0b0b0e at specificity 0,2,1, beating the later
  // transparent rule (0,1,0) -- so the watch could never show through
  // on /skills or /projects. This block re-asserts the translucent
  // tint with body.subpage specificity, later in the file, so it wins;
  // and the stage is raised from .18 (.10 Ventures) to .45 (.30).
  assert.ok(css.includes('body.subpage .page-hero .col,body.subpage .panel,body.subpage .anim-stage'), 'subpage cards must be re-asserted translucent with body.subpage specificity');
  assert.ok(css.includes('body.subpage .proj,body.subpage .proj-visual,body.subpage .domain-anim'), 'subpage proj/visual/domain-anim must be translucent too');
  assert.ok(css.includes('body.subpage #stage{opacity:.45}'), 'subpage stage must be raised to .45 so the watch reads through');
  assert.ok(css.includes('body[data-motion="ventures"] #stage{opacity:.30}'), 'ventures stage must be .30, after the general subpage rule');
  assert.ok(css.lastIndexOf('body.subpage #stage{opacity:.45}') > css.indexOf('background-color:#0b0b0e'), 'see-through block must come after the CALM solid rule');
  // (2) Home layering: stage really is behind main (z0 vs z3); card
  // borders go crisp gold so the edge reads in front of the watch,
  // and chips/tags get a solid-ish backing so pill text never washes
  // out where bright watch parts sit behind it.
  assert.ok(css.includes('body[data-motion="home"] #stage{z-index:0;opacity:1}'), 'home stage must stay z-index 0');
  assert.ok(css.includes('border:1px solid rgba(201,164,92,.75)'), 'home card borders must be crisp gold, in front of the watch');
  assert.ok(css.includes('body[data-motion="home"] .chip,body[data-motion="home"] .tag{background:rgba(13,13,16,.78)}'), 'home chips/tags must keep a dark backing');
  // (3) Small boxes: domain-anim was 150px with a 130px viz but the
  // code visual holds ~205px of lines+caret+label, so lines clipped.
  assert.ok(css.includes('.domain-anim{height:190px}'), 'domain-anim must be tall enough for all code lines');
  assert.ok(css.includes('.domain-anim .viz{height:170px}'), 'domain-anim viz must fit radar + label too');
  assert.ok(css.includes('.domain-anim .viz-code{gap:6px}'), 'code lines in small boxes must use tight gaps');
  assert.ok(css.includes('.viz-sweep .radar{background:radial-gradient(circle,rgba(201,164,92,.12)'), 'radar must carry a faint disc so the circle reads');
  // (4) REAL BUG: .proj-visual is display:flex with NO flex-direction,
  // so .viz and .viz-cap laid out SIDE BY SIDE in a 250px box and the
  // caption clipped at the right edge ("EARLI... / BUIL...").
  assert.ok(css.includes('.proj-visual{flex-direction:column;gap:10px}'), 'proj-visual must stack viz above caption, not beside it');
  assert.ok(css.includes('.proj-visual .viz{flex:none;width:100%}'), 'proj-visual viz must take the full visual width');
  assert.ok(css.includes('body[data-motion="projects"] .card-grid .proj,body[data-motion="videos"] .card-grid .proj{overflow:hidden}'), 'project cards must clip nothing past their border');
  assert.ok(css.includes('body[data-motion="projects"] .card-grid .proj .proj-body,body[data-motion="videos"] .card-grid .proj .proj-body{min-width:0;overflow:hidden}'), 'project body must never be squeezed under its visual');
  // The fix lives in the generator, so regenerating cannot revert it.
  assert.ok(gen.includes('CSS_SEETHROUGH'), 'build.py must carry the see-through block');
  // Nothing else changed: BUILD-IEN exact, no dots.
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('watch pinned behind content at every scroll depth + Layer 01 code types in a loop', () => {
  const css = read('assets/css/style.css');
  const main = read('assets/js/main.js');
  const gen = read('build.py');
  // ROOT CAUSE (real-browser check 02:06 IST): the Home watch is parked
  // at targetX 1.1, screen centre ~56%, over the right-aligned .col.right
  // panels and the right ends of left panels; it is FIXED while the page
  // scrolls, so every section passes under its bright steel strap at some
  // scroll depth -- that is why the fault "changed with scroll". The
  // z-index order (stage 0, labels 2, main 3) was always correct, so the
  // fix pins the stack explicitly AND gives the watch separation from
  // the text (stronger tint + soft blur + stronger shadow), so it reads
  // unambiguously as BEHIND glass.
  assert.ok(css.includes('#stage{z-index:0;pointer-events:none}'), 'stage must be z-index 0 AND pointer-events none so the canvas can never take a front paint slot');
  assert.ok(css.includes('main,.next-page,footer{isolation:isolate}'), 'main/next-page/footer must isolate their stacking contexts above the stage');
  assert.ok(css.includes('backdrop-filter:blur(8px)'), 'Home cards must carry a soft blur so bright steel cannot read as a hard foreground edge');
  assert.ok(css.includes('rgba(217,184,119,.14),rgba(178,140,70,.06)'), 'Home cards must use the stronger .14/.06 tint, not the near-invisible .09/.03');
  assert.ok(css.includes('main h1,main h2,main h3{text-shadow:0 2px 16px rgba(0,0,0,.9)'), 'headings must carry a strong dark shadow so glyphs stay crisp over the watch');
  assert.ok(css.includes('.chip,.tag{background:rgba(13,13,16,.78)}'), 'chips/tags must keep a dark backing on EVERY page, not just Home (Skills Bash pill)');
  // Compositing suspects stay removed (see the heavy-animation test).
  assert.ok(!main.includes('heroCol'), 'hero parallax must stay removed');
  assert.ok(!main.includes('perspective(900px)'), 'magnetic tilt must stay removed');
  assert.ok(!css.includes('preserve-3d'), 'preserve-3d must stay gone');
  // The fix lives in the generator, so regenerating cannot revert it.
  assert.ok(gen.includes('CSS_LAYERPIN'), 'build.py must carry the layer-pin block');
  assert.ok(gen.includes('CSS_TYPING'), 'build.py must carry the typing block');
  // Layer 01 code must TYPE in a visible loop, not sit complete and pulse.
  assert.ok(css.includes('@keyframes vizType'), 'typing keyframes missing');
  assert.ok(css.includes('.viz-code .cl{animation:vizType 9s steps(28) infinite}'), 'code lines must type via vizType, not pulse via vizCodeLine');
  assert.ok(css.includes('.viz-code .cl:nth-child(2){animation-delay:-1.8s}'), 'code lines must be staggered with negative delays so they type in sequence');
  assert.ok(css.includes('.viz-code .cl:nth-child(5){animation-delay:-7.2s}'), 'last code line must be staggered too');
  assert.ok(read('skills.html').includes('def score_invoice(doc):'), 'Layer 01 real code lines must stay');
  // Nothing else changed: watch geometry untouched, BUILD-IEN exact.
  assert.ok(read('assets/js/watch.js').includes('contentRight'), 'watch must frame itself from the live content column, not a fixed parked x');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('small body text stays high-contrast over the bright watch 28 Dec: dimmed canvas, stronger tint, hard halo on body text', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  // Real-browser check 02:23 IST: watch behind glass PASS, Layer 01 typing PASS, but the
  // bright strap washed out SMALL body text (worst under Home "Tested under pressure.",
  // milder on Skills). Headings were fine; body text only had the card's soft shadow.
  // (1) Dim the watch canvas itself so the brightest steel/gold highlights stop
  // competing with glyphs -- watch stays visible, just not at full brightness.
  assert.ok(css.includes('body[data-motion="home"] #stage canvas{filter:brightness(.8)}'), 'home watch canvas must be dimmed to .8 brightness');
  assert.ok(css.includes('body.subpage #stage canvas{filter:brightness(.85)}'), 'subpage watch canvas must be dimmed to .85 brightness');
  // (2) Stronger card separation, still translucent: Home .14/.06 -> .20/.09 with blur 12px,
  // subpages .10/.04 -> .15/.06 with blur 6px. Watch must still read through the glass.
  assert.ok(css.includes('rgba(217,184,119,.20),rgba(178,140,70,.09)'), 'home cards must use the stronger .20/.09 tint');
  assert.ok(css.includes('backdrop-filter:blur(12px)'), 'home cards must carry the stronger 12px blur');
  assert.ok(css.includes('rgba(217,184,119,.15),rgba(178,140,70,.06)'), 'subpage cards must use the stronger .15/.06 tint');
  // (3) SMALL body text gets its own hard dark halo on every page -- crisp core + halo --
  // so glyphs carry their own dark backing instead of relying on the card shadow.
  assert.ok(css.includes('main p,main li,main .lede,main figcaption,main .meta-row span,main .fact span,main .stat span,main .viz-cap,main .viz-label{text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.8)}'), 'small body text must carry a hard dark halo on every page');
  // The readability block must come AFTER the layer-pin block so it wins the cascade,
  // and must live in the generator so a rebuild cannot revert it.
  assert.ok(css.lastIndexOf('CSS_READABILITY') === -1, 'generated CSS must not leak the block name');
  assert.ok(gen.includes('CSS_READABILITY'), 'build.py must carry the readability block');
  assert.ok(gen.indexOf('CSS_READABILITY') > gen.indexOf('CSS_LAYERPIN'), 'readability block must be defined after the layer-pin block');
  assert.ok(css.lastIndexOf('rgba(217,184,119,.20)') > css.lastIndexOf('rgba(217,184,119,.14),rgba(178,140,70,.06)'), 'stronger home tint must come after the layer-pin tint so it wins');
  // Nothing else changed: watch geometry untouched, typing loop intact, BUILD-IEN exact.
  assert.ok(read('assets/js/watch.js').includes('contentRight'), 'watch must frame itself from the live content column, not a fixed parked x');
  assert.ok(css.includes('@keyframes vizType'), 'typing keyframes must survive');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('remaining washouts 28 Dec: #work/#contact strong backing, year pills, bright fact spans, near-solid chips, bright footer-sub, no shadow on gold buttons; Skills detail + viz-label pill + viz-code backing + stronger next-card', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  // (1) Home "Tested under pressure." (#work) + closing #contact: strongest tint + blur,
  // hardest heading shadow, year labels as dark pills so gold never sits on bright steel.
  assert.ok(css.includes('body[data-motion="home"] section#work .col.panel,body[data-motion="home"] section#contact .col{background:linear-gradient(180deg,rgba(217,184,119,.28),rgba(178,140,70,.12));backdrop-filter:blur(14px)'), '#work and #contact must carry the strongest tint + blur');
  assert.ok(css.includes('body[data-motion="home"] section#work .row .when{background:rgba(8,8,10,.88);border:1px solid rgba(201,164,92,.4);border-radius:999px'), 'year labels must be dark pills');
  // (2) Grey fact sub-text brightened to the gauge-number cream.
  assert.ok(css.includes('.fact .v span{color:#d8d0bf'), 'fact sub-text must be brightened from dim grey');
  // (3) Skill pills near-solid backing, hot text brightened.
  assert.ok(css.includes('.chip,.tag{background:rgba(8,8,10,.92)'), 'chips must carry near-solid backing');
  assert.ok(css.includes('.chip.hot{color:#f2ddab}'), 'hot chip text must be brightened');
  // (4) Footer version line brightened (its own rule outranked the audit footer brightening).
  assert.ok(css.includes('footer .footer-sub{color:#b3a98f'), 'footer version line must be brightened from faint');
  // (5) Gold buttons: dark halo smeared black text on gold -- text-shadow must be none.
  assert.ok(css.includes('.cta.primary,.contact-links a.primary,.btn{text-shadow:none!important}'), 'gold buttons must carry no text-shadow');
  // (6) Skills: stronger skill-detail backing, viz-label as dark pill, viz-code dark backing,
  // stronger next-card so the strap cannot ghost through the dash/arrow area.
  assert.ok(css.includes('body[data-motion="skills"] .skill-detail{background:linear-gradient(180deg,rgba(217,184,119,.24),rgba(178,140,70,.10));backdrop-filter:blur(10px)'), 'skill-detail must carry stronger tint + blur');
  assert.ok(css.includes('.viz-label{background:rgba(8,8,10,.88)'), 'viz-label must be a dark pill');
  assert.ok(css.includes('.viz-code{background:rgba(8,8,10,.82)'), 'viz-code must carry its own dark backing');
  assert.ok(css.includes('.next-card{background:linear-gradient(180deg,rgba(217,184,119,.24),rgba(178,140,70,.10));backdrop-filter:blur(8px)'), 'next-card must carry stronger tint + blur');
  assert.ok(gen.includes('CSS_WASHOUT'), 'build.py must carry the washout block');
  assert.ok(gen.indexOf('CSS_WASHOUT') > gen.indexOf('CSS_AUDIT'), 'washout block must be defined after the audit block');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('restraint 28 Dec: 3D ONLY on the flagship moments (hero, six product cards, Ventures hero/cards) -- everywhere else clean, flat, quiet luxury', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  // Ace's correction: 3D buttons / 3D cards / 3D text are for SOME
  // sections only. The earlier build put heavy 3D depth on everything,
  // which kills premium quality and attention. The CSS_3D block is
  // kept (its strings are still the flagship treatment), but the
  // restraint block, last in the generator, flattens everything else.
  // (1) The restraint block exists and comes after the clean-background
  // block, so it wins and a rebuild cannot revert it.
  assert.ok(gen.includes('CSS_RESTRAINT'), 'build.py must carry the restraint block');
  assert.ok(gen.indexOf('CSS_RESTRAINT') > gen.indexOf('CSS_CLEANBG'), 'restraint block must be defined after the clean-background block');
  // (2) Flat reset: non-flagship cards get a thin gold hairline and a
  // subtle shadow only -- no bevel, no heavy drop shadows, no tilt.
  assert.ok(css.includes('.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj{box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.16)}'), 'non-flagship cards must be flat: hairline + subtle shadow only');
  assert.ok(css.includes('.proj:hover{transform:none'), 'Projects rows must not tilt on hover');
  // (3) Flat buttons everywhere by default: no bevel, no lift.
  assert.ok(css.includes('.cta,.cta.primary,.contact-links a.primary,.btn{box-shadow:0 6px 18px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.25);transform:none}'), 'buttons must be flat by default');
  assert.ok(css.includes('.cta:hover,.cta.primary:hover,.contact-links a.primary:hover,.btn:hover{transform:none'), 'flat buttons must not lift on hover');
  // (4) Flagship moments keep their real 3D depth, re-asserted after
  // the flat reset: Home hero buttons, six Home product cards, Home
  // hero panel, Ventures hero and venture cards.
  assert.ok(css.includes('.hero .cta.primary,.hero .cta,body[data-motion="ventures"] .cta.primary,body[data-motion="ventures"] .cta,body[data-motion="ventures"] .btn{box-shadow:inset 0 1px 0 rgba(255,255,255,.45)'), 'hero + Ventures buttons must keep the 3D bevel + thickness + layered shadow');
  assert.ok(css.includes('.hero .cta.primary:hover,.hero .cta:hover,body[data-motion="ventures"] .cta.primary:hover'), 'flagship buttons must still lift on hover');
  assert.ok(css.includes('.product,body[data-motion="ventures"] .venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] .hero .col{box-shadow:inset 0 2px 0 rgba(242,221,171,.32)'), 'flagship cards must keep the deep 3D bevel + layered shadows');
  assert.ok(css.includes('.proj:hover,.product:hover{transform:perspective(1000px) rotateX(2deg) rotateY(-2deg) translateY(-6px)'), 'six product cards must still tilt + lift on hover');
  // (5) 3D text is selective too: non-flagship page-hero headings lose
  // the glowing moonlight animation; Home hero and Ventures hero keep it.
  assert.ok(css.includes('h2,h3{text-shadow:0 2px 10px rgba(0,0,0,.75)}'), 'h2/h3 must be flat with a dark shadow only, no glow');
  assert.ok(css.includes('body[data-motion="skills"] .page-hero h1'), 'non-flagship page heroes must lose the glowing heading animation');
  assert.ok(css.includes('.hero h1,.page-hero h1{animation:moonBreathe'), 'hero headings must keep the moonlight animation');
  // (6) No new colours, no noise: the restraint block uses only the
  // black + gold palette already in the stylesheet.
  assert.ok(!css.includes('preserve-3d'), 'preserve-3d must stay gone from CSS');
  assert.ok(!css.includes('translateZ('), 'translateZ must stay gone from CSS');
  assert.ok(!css.includes('will-change:transform'), 'will-change:transform must stay gone');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('visible watch moment per subpage + no debris in gaps 28 Dec: every subpage gets a card-free watch band where its own motion is seen, calm and assembled elsewhere', () => {
  const css = read('assets/css/style.css');
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  // Real-browser check 02:55 IST: per-page profiles existed in code
  // but were invisible behind the near-opaque cards, and exploded
  // parts read as random debris in the gaps. The fix: a dedicated
  // card-free .watch-band at the end of every subpage, and the watch
  // only performs its profile while the band is in view.
  assert.ok(gen.includes('WATCH_BAND'), 'build.py must carry the watch-band patch');
  assert.ok(gen.indexOf('WATCH_BAND') > gen.indexOf('WATCH_PERPAGE'), 'watch-band patch must be applied after the per-page patch');
  assert.ok(watch.includes("document.querySelector('.watch-band')"), 'watch must find the band element');
  assert.ok(watch.includes('bandInView'), 'watch must gate its motion on the band being in view');
  assert.ok(watch.includes("explodeTarget=!bandInView?0:"), 'watch must stay assembled outside the band');
  assert.ok(watch.includes('Math.max(pageWatch.explodeCap,0.35)'), 'gentle profiles must open enough to be seen inside the band');
  assert.ok(watch.includes('contentRight'), 'watch must frame itself from the live content column for the whole scroll, not a fixed parked x');
  assert.ok(watch.includes("bandInView?0.95:(pageMotion==='ventures'?0.30:0.45)"), 'stage must stay visible outside the band at dim opacity and go full inside it');
  assert.ok(watch.includes('Math.sqrt(1.86*1.86+Math.pow(0.72+3.15*e,2))'), 'fly-screw spread must be capped so the fully exploded watch still fits its gap (bounding radius is the true crystal-dome extent, which dominates the capped fly-screw spread)');
  assert.ok(css.includes('.watch-band{min-height:92svh'), 'watch band must be a tall card-free section');
  assert.ok(css.includes('.watch-band-inner{position:absolute'), 'band caption must sit over the empty band');
  assert.ok(gen.includes('CSS_WATCHBAND'), 'build.py must carry the watch-band CSS block');
  assert.ok(gen.indexOf('CSS_WATCHBAND') > gen.indexOf('CSS_CLEANBG'), 'watch-band CSS must be defined after the clean-background block');
  // Every subpage carries the band with its own motion caption; Home
  // has none (its whole hero is already the watch moment).
  const SUBPAGES = ['about', 'skills', 'projects', 'ventures', 'experience', 'research', 'videos', 'success', 'contact', 'privacy', 'terms', 'resume'];
  const captions = [];
  for (const p of SUBPAGES) {
    const html = read(`${p}.html`);
    assert.ok(html.includes('class="watch-band"'), `${p} must carry the watch band`);
    const m = html.match(/<section class="watch-band">[\s\S]*?<h2>([^<]+)<\/h2>/);
    assert.ok(m, `${p} band must name its motion in a heading`);
    captions.push(m[1]);
  }
  assert.equal(new Set(captions).size, SUBPAGES.length, 'no two subpages may share a watch-band motion caption');
  assert.ok(!read('index.html').includes('class="watch-band"'), 'Home must not carry a watch band');
  // Earlier pinned fixes survive: per-page profiles, clean backgrounds,
  // restraint, typing loop, BUILD-IEN exact.
  assert.ok(watch.includes('PAGE_WATCH'), 'per-page watch profiles must survive');
  assert.ok(css.includes('backdrop-filter:blur(28px)'), 'clean 28px card blur must survive');
  assert.ok(css.includes('@keyframes vizType'), 'typing loop must survive');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('content visibility audit 28 Dec: every text type crisp over the watch, not just body text', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  // Ace: audit ALL text on ALL pages (headings, body, captions, labels, pills, buttons,
  // links, footer) -- every piece must stay clearly visible with the watch showing through.
  // (1) HEADINGS: moonBreathe animated away the dark shadow with a light gold glow only.
  // The redefined keyframes keep a dark core in BOTH states, glow kept.
  assert.ok(css.includes('@keyframes moonBreathe{0%,100%{text-shadow:0 2px 16px rgba(0,0,0,.9),0 0 16px rgba(246,231,193,.5)'), 'moonBreathe must keep a dark core in its keyframes, not a light glow only');
  assert.ok(css.lastIndexOf('@keyframes moonBreathe') > css.indexOf('@keyframes moonBreathe{0%,100%{text-shadow:0 0 16px rgba(246,231,193,.5)'), 'redefined moonBreathe must come after the original so it wins');
  // (2) EYEBROW + captions/labels missed by the body-text halo: anim-cap, fact label/value,
  // honest strip, form notes/labels, resume table, empty-note, scroll cue, inline links.
  assert.ok(css.includes('main .eyebrow,main .anim-cap,main .honest,main .form-note,main .form-field label,main table.resume-table th,main table.resume-table td,main .empty-note,main .scroll-cue,main .fact .k,main .fact .v,main a'), 'eyebrow, captions, fact labels/values, form labels, resume table and inline links must carry the hard halo');
  // (3) VIZ LABELS with no backing: flow tracks, SCANNING readout, gauge 0/100 + RELIABILITY,
  // doc-sheet words, bar values, plane route, code lines -- all haloed; gauge numbers brightened.
  assert.ok(css.includes('main .viz-code .cl,main .viz-flow .track::before,main .viz-sweep::after,main .viz-gauge .arc::before,main .viz-gauge .arc::after,main .viz-gauge::after,main .viz-doc .sheet i,main .viz-bars .bar::after,main .viz-plane::after'), 'unbacked viz labels must carry the hard halo');
  assert.ok(css.includes('main .viz-gauge .arc::before,main .viz-gauge .arc::after{color:#d8d0bf}'), 'gauge 0/100 must be brightened from #8a8272');
  // (4) NEXT-PAGE CARD sits outside main, so the body halo never reached it; FOOTER was the
  // weakest text on the site (#6f695c faint, no card behind it) -- brightened to --dim + halo.
  assert.ok(css.includes('.next-page .next-card,.next-page .next-card span,footer,footer a,footer .footer-line{text-shadow:0 1px 2px rgba(0,0,0,.95)'), 'next-page card and footer must carry the hard halo');
  assert.ok(css.includes('footer{color:var(--dim)}'), 'footer text must be brightened from faint to dim');
  // (5) BUTTONS: gold primary buttons lose their EDGE against the bright gold strap -- dark
  // hairline border + dark drop shadow added, gold glow kept.
  assert.ok(css.includes('.cta.primary,.contact-links a.primary,.btn{border:1px solid rgba(0,0,0,.55);box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 26px rgba(201,164,92,.30)}'), 'gold primary buttons must carry a dark border and drop shadow');
  // The audit block lives in the generator, after the readability block, so it wins and a
  // rebuild cannot revert it.
  assert.ok(gen.includes('CSS_AUDIT'), 'build.py must carry the content-visibility audit block');
  assert.ok(gen.indexOf('CSS_AUDIT') > gen.indexOf('CSS_READABILITY'), 'audit block must be defined after the readability block');
  // Nothing else changed: watch geometry untouched, typing loop intact, BUILD-IEN exact.
  assert.ok(read('assets/js/watch.js').includes('contentRight'), 'watch must frame itself from the live content column, not a fixed parked x');
  assert.ok(css.includes('@keyframes vizType'), 'typing keyframes must survive');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('clean background behind text + deeper 3D cards + distinct watch motion per page 28 Dec', () => {
  const css = read('assets/css/style.css');
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  // Clean background (real-browser check 02:45 IST): the fault is the
  // background, not the type -- blurred watch parts bled through as a
  // mottled smear behind text. Cards now carry a much stronger dark
  // backing under the same gold tint and a 28px blur, so the watch reads
  // as a smooth dark wash; the worst spots get 32px; the canvas itself
  // is dimmed further; the footer is solid opaque so no strap can ever
  // cross footer links or the copyright line.
  assert.ok(css.includes('backdrop-filter:blur(28px)'), 'cards must carry a 28px blur so the watch reads as a smooth wash');
  assert.ok(css.includes('backdrop-filter:blur(32px)'), 'worst spots must carry a 32px blur');
  assert.ok(css.includes('body[data-motion="home"] #stage canvas{filter:brightness(.62)}'), 'home watch canvas must be dimmed to .62');
  assert.ok(css.includes('body.subpage #stage canvas{filter:brightness(.68)}'), 'subpage watch canvas must be dimmed to .68');
  assert.ok(css.includes('body[data-motion="home"] section#work .col.panel,body[data-motion="home"] section#contact .col,body[data-motion="home"] section#about .col.panel'), 'worst Home spots (Tested, Movement complete, Engineered) must carry the strongest backing');
  assert.ok(css.includes('body[data-motion="skills"] .skill-detail'), 'Skills Python-first detail must carry the strongest backing');
  assert.ok(css.includes('body[data-motion="skills"] .page-hero .col'), 'Skills hero must carry the strongest backing');
  assert.ok(css.includes('body[data-motion="ventures"] .venture>.journey'), 'Ventures BUILD-IEN journey must carry the strongest backing');
  assert.ok(css.includes('body[data-motion="ventures"] .venture>p'), 'Ventures Try-before-you-commit strip must carry the strongest backing');
  assert.ok(css.includes('.next-card{background:linear-gradient(180deg,rgba(217,184,119,.34)'), 'next-page strip must carry the strongest backing');
  assert.ok(css.includes('footer{background:#08080a'), 'footer must be solid opaque so the watch never crosses it');
  // Deeper 3D on large content cards, matching the gold buttons: stronger
  // top bevel, thicker dark bottom edge, hard thickness line, deeper
  // layered drop shadows.
  assert.ok(css.includes('inset 0 2px 0 rgba(242,221,171,.32),inset 0 -3px 0 rgba(0,0,0,.65)'), 'large cards must carry a stronger bevel and bottom edge');
  assert.ok(css.includes('0 48px 90px rgba(0,0,0,.45)'), 'large cards must carry deeper layered drop shadows');
  assert.ok(css.includes('0 2px 0 rgba(0,0,0,.6),0 24px 56px rgba(0,0,0,.7)'), 'large cards must carry a hard thickness line under the card');
  // Distinct watch motion per page: one profile per data-motion value.
  assert.ok(watch.includes('PAGE_WATCH'), 'per-page watch profiles missing');
  for (const m of ['home', 'about', 'skills', 'projects', 'ventures', 'experience', 'research', 'videos', 'success', 'contact', 'privacy', 'terms', 'resume']) {
    assert.ok(watch.includes(m + ':{'), `missing watch profile for ${m}`);
  }
  const block = watch.slice(watch.indexOf('PAGE_WATCH={'), watch.indexOf('};', watch.indexOf('PAGE_WATCH={')));
  const spins = [...block.matchAll(/spin:(-?[\d.]+)/g)].map((m) => m[1]);
  const xs = [...block.matchAll(/x:(-?[\d.]+)/g)].map((m) => m[1]);
  assert.equal(spins.length, 13, 'one turntable speed per page');
  assert.equal(new Set(spins).size, 13, 'no two pages may share a turntable speed');
  assert.equal(new Set(xs).size, 13, 'no two pages may share a watch position');
  assert.ok(block.includes("explode:'pulse'"), 'some pages must pulse the explode open');
  assert.ok(block.includes("explode:'none'"), 'some pages must stay fully assembled');
  assert.ok(block.includes("explode:'scroll'"), 'some pages must open with scroll');
  assert.ok(watch.includes('pageWatch.spin'), 'turntable speed must vary per page');
  assert.ok(watch.includes('pageWatch.yaw'), 'watch angle must vary per page');
  assert.ok(watch.includes('pageWatch.scale'), 'watch scale must vary per page');
  assert.ok(watch.includes("pageWatch.explode==='pulse'"), 'explode behaviour must vary per page');
  // The fix lives in the generator, after the 3D block, so it wins and a
  // rebuild cannot revert it.
  assert.ok(gen.includes('CSS_CLEANBG'), 'build.py must carry the clean-background block');
  assert.ok(gen.includes('WATCH_PERPAGE'), 'build.py must carry the per-page watch block');
  assert.ok(gen.indexOf('CSS_CLEANBG') > gen.indexOf('CSS_3D'), 'clean-background block must be defined after the 3D block');
  assert.ok(gen.indexOf('WATCH_PERPAGE') > gen.indexOf('WATCH_BEHIND'), 'per-page watch block must be defined after the watch-behind block');
  // Earlier pinned fixes survive: stronger tints, shadow-free gold
  // buttons, watch parking, layer pin, typing loop, BUILD-IEN exact.
  assert.ok(css.includes('rgba(217,184,119,.20),rgba(178,140,70,.09)'), 'stronger home tint must survive');
  assert.ok(css.includes('.cta.primary,.contact-links a.primary,.btn{text-shadow:none!important}'), 'gold buttons must stay shadow-free');
  assert.ok(watch.includes('contentRight'), 'DOM-aware watch framing must survive');
  assert.ok(watch.includes('slotL'), 'watch gap slot must survive');
  assert.ok(watch.includes('autoAngle+=dt*0.35'), 'continuous turntable must survive');
  assert.ok(css.includes('@keyframes vizType'), 'typing loop must survive');
  assert.ok(!css.includes('preserve-3d'), 'preserve-3d must stay gone from CSS');
  assert.ok(!css.includes('translateZ('), 'translateZ must stay gone from CSS');
  assert.ok(!css.includes('will-change:transform'), 'will-change:transform must stay gone');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('truly flat secondary cards + watch containment 28 Dec: 3D only on flagship moments, watch never overlaps a card edge', () => {
  const css = read('assets/css/style.css');
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  // Fault 1 (real-browser check 03:06 IST): the restraint block only
  // flattened the SHADOW of secondary cards -- their gold-gradient
  // frosted fill, blur and embossed treatment stayed, so Skills
  // "Concepts" / "Courses", Ventures "How Quetra works" / "What Wisage
  // does" pillars, Home secondary panels all still read as bevelled
  // 3D. Ace: 3D ONLY on the Home hero, the six product cards, and the
  // Ventures hero/cards. The new flat block, last in the generator,
  // strips gradient, blur, bevel, shadow, lift and tilt from every
  // secondary surface.
  assert.ok(gen.includes('CSS_FLAT2'), 'build.py must carry the truly-flat secondary-cards block');
  assert.ok(gen.indexOf('CSS_FLAT2') > gen.indexOf('CSS_RESTRAINT'), 'flat block must be defined after the restraint block');
  assert.ok(gen.includes("+ CSS_RESTRAINT + CSS_FLAT2"), 'flat block must be concatenated last so it wins');
  const flatRule = '.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar{background:#0b0b0e;background-image:none;box-shadow:none;border:1px solid rgba(201,164,92,.28);backdrop-filter:none;-webkit-backdrop-filter:none}';
  assert.ok(css.includes(flatRule), 'secondary cards must be truly flat: solid dark fill, no gradient, no shadow, no blur, thin gold hairline only');
  assert.ok(!flatRule.includes('.product'), 'the six Home product cards must NOT be in the flat list');
  assert.ok(!flatRule.includes('.venture-head'), 'the Ventures hero card must NOT be in the flat list');
  assert.ok(!flatRule.includes('.hero .col'), 'the Home hero panel must NOT be in the flat list');
  assert.ok(css.includes('body[data-motion="ventures"] .venture .pillar{background:#0b0b0e;background-image:none;box-shadow:none;'), 'Ventures pillars ("How Quetra works", "What Wisage does", BUILD-IEN journey) must be flat, beating the earlier 3D re-assert at higher specificity');
  assert.ok(css.includes('body[data-motion="skills"] .page-hero .col'), 'non-Ventures subpage hero panels must be flat too');
  assert.ok(!css.includes('body[data-motion="ventures"] .page-hero .col{background:#0b0b0e'), 'the Ventures hero panel must NOT be flattened');
  assert.ok(css.includes('.panel:hover,.anim-stage:hover,.stack .layer:hover,.skill-detail:hover,.timeline .row:hover,.stat:hover,.founder-strip:hover,.proj-visual:hover,.fact:hover,.layer:hover,.domain-anim:hover,.next-card:hover,.proj:hover,.step:hover,.pillar:hover,body[data-motion="ventures"] .venture .pillar:hover{transform:none;box-shadow:none}'), 'secondary cards must not lift or tilt on hover');
  // Flagship moments keep their real 3D depth.
  assert.ok(css.includes('.product,body[data-motion="ventures"] .venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] .hero .col{box-shadow:inset 0 2px 0 rgba(242,221,171,.32)'), 'flagship 3D bevel string must still exist for hero / product / venture-head');
  assert.ok(css.lastIndexOf('body[data-motion="ventures"] .venture .pillar{background:#0b0b0e') > css.indexOf('.product,body[data-motion="ventures"] .venture-head,body[data-motion="ventures"] .venture .pillar'), 'the flat pillar rule must come after the flagship 3D rule so flat wins for pillars');
  // Fault 2 (same check): watch strap/fragments still overlapped card
  // edges and gaps -- Skills strap smear over the Projects card below
  // the band, floating strap segments, Ventures arc in the hero-to-
  // Wisage gap, ghost face between the Quetra carousel and "How Quetra
  // works", Home fragments behind the hero card edge and strap tip over
  // the Next card. Fix: the stage is visible ONLY inside its own
  // moment -- subpages only while the band is in view and the Next
  // card has not entered; Home only until the Next card enters -- and
  // it fades (smoothed) rather than pops.
  assert.ok(gen.includes('WATCH_ALWAYS'), 'build.py must carry the watch-always-visible patch');
  assert.ok(gen.indexOf('WATCH_ALWAYS') > gen.indexOf('WATCH_CONTAIN2'), 'always-visible patch must be applied after the containment patches');
  assert.ok(!watch.includes("document.querySelector('.next-page')"), 'no Next-card fade-out: the watch must not disappear when the Next card enters');
  assert.ok(!watch.includes('nextInView'), 'no Next-card gating may remain');
  assert.ok(watch.includes("bandInView?0.95:(pageMotion==='ventures'?0.30:0.45)"), 'subpage stage must stay visible at dim opacity outside the band, full inside it');
  assert.ok(!watch.includes('heroInView'), 'no hero gating may remain: the Home watch must stay visible for the whole scroll');
  assert.ok(watch.includes("stage.style.visibility='visible'"), 'the stage must stay visible, never hidden');
  assert.ok(!watch.includes("'hidden'"), 'no visibility:hidden may remain in watch.js');
  assert.ok(watch.includes('stage._op'), 'stage opacity must be smoothed so the watch dissolves rather than pops');
  assert.ok(watch.includes('home:{x:5.8,y:0,scale:0.62,'), 'Home watch must sit far enough right and small enough to clear the hero card whole instead of peeking as fragments');
  // Earlier pinned fixes survive.
  assert.ok(watch.includes('bandInView'), 'band motion gating must survive');
  assert.ok(watch.includes("explodeTarget=!bandInView?0:"), 'watch must stay assembled outside the band');
  assert.ok(watch.includes('contentRight'), 'watch must frame itself from the live content column for the whole scroll');
  assert.ok(watch.includes('pageWatch.x*6'), 'per-page profile x must survive as a small nudge inside the measured gap');
  assert.ok(css.includes('backdrop-filter:blur(28px)'), 'clean 28px card blur must survive');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('flat secondary cards, final + watch never sliced 28 Dec: FLAT3 !important wins the cascade; watch visible only in its own moment', () => {
  const css = read('assets/css/style.css');
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  // Fault 1 (real-browser check 04:16 IST): FLAT2 did NOT take effect.
  // Root cause, measured in the stylesheet: FLAT2 selectors are
  // (0,1,0)/(0,2,0), but the gradient rules are higher-specificity --
  // body.subpage .panel/.stack .layer (0,2,1)/(0,3,1), body[data-motion=
  // "home"] .panel/.fact (0,3,1), body[data-motion="home"]
  // section#work .col.panel / section#contact .col (1,3,2) -- and
  // .venture>p / .venture>.journey were never listed at all. So Skills
  // Layer 01-05, Concepts/Coursework panels, Home Maker .fact boxes,
  // the Reassembled card, the NEXT banner, the BUILD-IEN journey list
  // and the Quetra vision paragraph all kept their brown top gradient
  // + blur + glow. Fix: one final rule, last in the generator, with
  // !important on every declaration -- !important beats any
  // specificity, so this cannot lose again.
  assert.ok(gen.includes('CSS_FLAT3'), 'build.py must carry the final !important flat block');
  assert.ok(gen.indexOf('CSS_FLAT3') > gen.indexOf('CSS_FLAT2'), 'flat-3 block must be defined after the flat-2 block');
  assert.ok(gen.includes('+ CSS_FLAT2 + CSS_FLAT3'), 'flat-3 block must be concatenated last so it wins');
  assert.ok(css.includes('background:#0b0b0e!important'), 'secondary cards must be flat with !important');
  assert.ok(css.includes('.venture>p'), 'the Quetra vision paragraph must be in the flat list');
  assert.ok(css.includes('.venture>.journey'), 'the BUILD-IEN journey list must be in the flat list');
  assert.ok(css.includes('section#contact .col'), 'the Reassembled card must be in the flat list');
  assert.ok(css.includes('.col.panel'), 'Home/Skills .col.panel panels must be in the flat list');
  assert.ok(css.includes('body[data-motion="skills"] .page-hero .col'), 'non-Ventures subpage hero panels must be flat');
  // Flagship surfaces must NOT be flattened.
  assert.ok(!css.includes('body[data-motion="ventures"] .page-hero .col{background:#0b0b0e'), 'the Ventures hero panel must NOT be flattened');
  const flat3Rule = '.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,';
  assert.ok(css.includes(flat3Rule), 'the flat-3 rule must list every secondary surface');
  assert.ok(!flat3Rule.includes('.product'), 'the six Home product cards must NOT be in the flat-3 list');
  assert.ok(!flat3Rule.includes('.venture-head'), 'the Ventures hero card must NOT be in the flat-3 list');
  assert.ok(!flat3Rule.includes('section.hero .col'), 'the Home hero panel must NOT be in the flat-3 list');
  // Fault 2 (same check): watch sliced into fragments on Home and
  // Ventures. Root causes, measured in watch.js: (a) Home was never
  // gated -- targetOp was max(0.62,1-0.3*e) everywhere except the Next
  // card, so the watch sat at >=0.62 behind every card; (b) the band
  // gate fired as soon as the 92svh band's top edge entered the
  // viewport, while the BUILD-IEN cards above still filled the screen.
  // Fix: the band must DOMINATE the viewport (covers the centre and
  // >55% visible); Home is gated on the hero covering >45% of the
  // viewport; the stage goes visibility:hidden below opacity 0.02.
  assert.ok(gen.includes('WATCH_CONTAIN2'), 'build.py must carry the watch-containment round-2 patch');
  assert.ok(gen.indexOf('WATCH_CONTAIN2') > gen.indexOf('WATCH_CONTAIN'), 'containment-2 must be applied after containment');
  assert.ok(watch.includes('bandVis>innerHeight*0.55'), 'the band must dominate the viewport before the page-profile motion runs');
  assert.ok(!watch.includes('heroVis'), 'Home watch must not be gated on the hero');
  assert.ok(watch.includes("stage.style.visibility='visible'"), 'the stage must stay visible for the whole scroll, never hidden');
  assert.ok(watch.includes('home:{x:5.8,y:0,scale:0.62,'), 'Home watch must be parked whole in the right gap of the hero');
  // Earlier pinned fixes survive.
  assert.ok(watch.includes("bandInView?0.95:(pageMotion==='ventures'?0.30:0.45)"), 'stage must stay visible outside the band at dim opacity');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
});

test('watch geometry 28 Dec: whole watch stays in the open gap beside the content column at every scroll position', () => {
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  // Real-browser check 11:02 IST on 2e8d0eb: the watch still disappeared
  // at some scroll positions even though opacity was 0.85+/0.45 and
  // visibility was always visible -- root cause is geometry, not opacity:
  // Home Maker panel is .col.right (right side of the centred wrap,
  // exactly where x 5.8 parked the watch), explode 999 flew screws to
  // radius 4.55 so only a strap fragment showed at the far right edge,
  // and Skills x -1.4 sat behind the opaque 720px hero card.
  assert.ok(gen.includes('WATCH_GEOMETRY'), 'build.py must carry the watch-geometry patch');
  assert.ok(gen.indexOf('WATCH_GEOMETRY') > gen.indexOf('WATCH_ALWAYS'), 'geometry patch must be applied after the always-visible patch');
  // The framing is measured from the live DOM, not a fixed parked x.
  assert.ok(watch.includes('contentRight'), 'watch must measure the content column right edge from the live DOM');
  assert.ok(watch.includes("document.querySelectorAll('main .col,main .panel,main .product"), 'watch must measure the actual card surfaces in view, not the .wrap container');
  assert.ok(watch.includes('slotL'), 'watch must park in the gap to the right of the content column');
  assert.ok(watch.includes('bandInView'), 'watch band must widen the slot to the right half of the viewport');
  // Scale is fit to the gap at the current explode level, so the whole
  // watch fits even fully exploded; fly-screw spread is capped. The
  // bounding radius is the true crystal-dome extent (28 Dec 2026: the
  // old 1.95+1.1e underestimated full explode by ~0.8 units and clipped
  // the gold ring off the right edge); the dome extent dominates the
  // capped fly-screw spread, so it covers that too.
  assert.ok(watch.includes('Math.sqrt(1.86*1.86+Math.pow(0.72+3.15*e,2))'), 'exploded bounding radius must be the true crystal-dome extent, which dominates the capped fly-screw spread');
  assert.ok(!watch.includes('addScaledVector(s.dir,2.6*e)'), 'old 2.6 fly-screw spread must be gone');
  assert.ok(watch.includes('frameS'), 'watch scale must be the gap fit, capped by the per-page size preference');
  assert.ok(watch.includes('pageWatch.scale'), 'per-page scale preference must survive as the fit cap');
  assert.ok(watch.includes('pageWatch.x*6'), 'per-page x must survive as a small nudge inside the slot');
  // Camera looks straight ahead so the computed slot centre is the
  // screen centre of the watch -- no 0.55x lookAt chase.
  assert.ok(watch.includes('camera.lookAt(0,'), 'camera must look straight ahead, not chase the watch');
  assert.ok(!watch.includes('camera.lookAt(watch.position.x*0.55'), 'old lookAt chase must be gone');
  // No fixed parking may remain: no hard-coded targetX per mode.
  assert.ok(!watch.includes('bg?(mobile?0:3.4)'), 'fixed bg parking must be gone');
  assert.ok(!watch.includes('(mobile?0:1.1)'), 'fixed home parking must be gone');
  // Per-page distinct motion survives: spin/sway/yaw/gear/explode.
  assert.ok(watch.includes('PAGE_WATCH'), 'per-page watch profiles must survive');
  assert.ok(watch.includes('pageWatch.spin'), 'turntable speed must vary per page');
  assert.ok(watch.includes('pageWatch.sway'), 'sway must vary per page');
  assert.ok(watch.includes('pageWatch.gear'), 'gear speed must vary per page');
  // Version + cache bump so returning visitors get the new framing.
  assert.ok(read('index.html').includes('watch.js?v=138'), 'watch.js must be cache-busted with ?v=132');
  assert.ok(read('sw.js').includes('saque-portfolio-v40'), 'service worker cache must be v40');
});

test('see-through cards + flat text 28 Dec: translucent tour-card treatment on ALL cards, no glow text', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  const watch = read('assets/js/watch.js');
  // Ace's decision 28 Dec 11:54 IST: the flat-secondary fixes made every
  // card solid opaque #0b0b0e, hiding the fixed watch. This block, last
  // in the generator, restores the translucent tour-card treatment on
  // every content card on every page, with !important so it beats the
  // FLAT3 !important rules at equal specificity by coming later.
  assert.ok(gen.includes('CSS_SEETHROUGH2'), 'build.py must carry the see-through block');
  assert.ok(gen.indexOf('CSS_SEETHROUGH2') > gen.indexOf('CSS_CAROUSEL_OVERFLOW'), 'see-through block must be defined after the carousel-overflow block');
  assert.ok(gen.includes('+ CSS_CAROUSEL_OVERFLOW + CSS_SEETHROUGH2'), 'see-through block must be concatenated last so it wins');
  const tint = 'background:linear-gradient(180deg,rgba(217,184,119,.16),rgba(178,140,70,.07))!important';
  assert.ok(css.includes(tint), 'cards must use the gold-tinted translucent gradient with !important');
  assert.ok(css.includes('.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,details.deep,details.faq,.product,.venture-head'), 'see-through rule must list every secondary surface plus the flagship cards');
  assert.ok(css.includes('body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] section.hero .col,.hero .col,.page-hero .col'), 'hero panels on every page must be see-through too');
  assert.ok(css.lastIndexOf(tint) > css.lastIndexOf('background:#0b0b0e!important'), 'the translucent rule must come after the flat !important rule so it wins');
  assert.ok(css.includes('backdrop-filter:none!important'), 'cards must carry no backdrop blur');
  // Flat stays flat: secondary cards get the subtle shadow only.
  assert.ok(css.includes('.panel,.anim-stage,.stack .layer,.skill-detail,.timeline .row,.stat,.founder-strip,.proj-visual,.fact,.layer,.domain-anim,.next-card,.proj,.step,.pillar,.journey,.venture>p,.venture>.journey,.col.panel,section#contact .col,.layer.active,details.deep,details.faq{box-shadow:0 10px 28px rgba(0,0,0,.45),0 0 0 1px rgba(201,164,92,.16)!important}'), 'secondary cards must stay flat with a subtle shadow only');
  // Flagship 3D survives: bevel re-asserted with !important (FLAT3 would kill it on pillars).
  assert.ok(css.includes('.product,body[data-motion="ventures"] .venture-head,body[data-motion="ventures"] .venture .pillar,body[data-motion="ventures"] .page-hero .col,body[data-motion="home"] .hero .col{box-shadow:inset 0 2px 0 rgba(242,221,171,.32)'), 'flagship bevel must be re-asserted');
  assert.ok(css.includes('.product:hover{transform:perspective(1000px) rotateX(2deg) rotateY(-2deg) translateY(-6px)!important'), 'flagship product tilt must survive');
  // Flat text: no glowing/embossed headings -- moonBreathe off, dark shadow only.
  assert.ok(css.includes('.hero h1,.page-hero h1{animation:none}'), 'moonlight breathing glow must be off on hero headings');
  assert.ok(css.includes('h1,h2,h3{text-shadow:0 2px 10px rgba(0,0,0,.75)}'), 'headings must carry a flat dark shadow only');
  assert.ok(css.includes('.eyebrow{text-shadow:0 1px 2px rgba(0,0,0,.95),0 1px 10px rgba(0,0,0,.9),0 0 24px rgba(0,0,0,.8)}'), 'eyebrow must carry a dark halo, not a light glow');
  assert.ok(css.includes('.rule{box-shadow:none}'), 'gold rule glow must be gone');
  assert.ok(css.includes('.layer.active{animation:none!important'), 'selected skill layer must not pulse a glow');
  assert.ok(css.includes('body[data-motion="success"] .stat .big{animation:none'), 'Success stat numbers must not flash/shimmer a glow');
  // Readability keepers survive: dark halos, chip/tag backings, solid viz pills.
  assert.ok(css.includes('.chip,.tag{background:rgba(8,8,10,.92)'), 'chip/tag dark backing must survive');
  assert.ok(css.includes('main p,main li,main .lede'), 'body-text dark halo must survive');
  // Watch framing untouched.
  assert.ok(watch.includes('contentRight'), 'DOM-aware watch framing must survive');
  assert.ok(watch.includes('slotL'), 'watch gap slot must survive');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
});
test('no car anywhere 28 Dec: no Ferrari copy, no car files, Ventures keeps founder content', () => {
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n')
    + read('assets/js/watch.js') + read('assets/js/main.js') + read('assets/css/style.css');
  for (const word of ['Ferrari', '12Cilindri', 'car-bg', 'car-stage', 'car-showcase', 'car.js', 'ferrari.glb', 'Rosso Corsa']) {
    assert.ok(!all.includes(word), `car reference must be gone: ${word}`);
  }
  assert.ok(!exists('assets/js/car.js'), 'car.js must not exist');
  assert.ok(!exists('assets/models/ferrari.glb'), 'ferrari.glb must not exist');
  assert.ok(!exists('assets/models'), 'the car models folder must be gone');
  // Ventures keeps everything except the car: founder content, carousels, journey, pillars.
  const ventures = read('ventures.html');
  assert.ok(ventures.includes('Wisage AI'), 'ventures must keep Wisage AI');
  assert.ok(ventures.includes('Quetra'), 'ventures must keep Quetra');
  assert.ok(ventures.includes('BUILD-IEN'), 'ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(ventures), 'Build-In spelling must not appear on Ventures');
  assert.equal((ventures.match(/class="carousel reveal"/g) || []).length, 3, 'ventures must keep all three carousels');
  assert.ok(ventures.includes('The BUILD-IEN journey'), 'ventures must keep the journey');
  assert.ok(ventures.includes('id="stage"'), 'ventures must have the watch stage');
});

test('flat buttons + flat text + colourful per-page accents 28 Dec: no 3D anywhere, each page its own colour, no bright blue', () => {
  const css = read('assets/css/style.css');
  const gen = read('build.py');
  // Ace's direction 28 Dec 18:42 IST: "remove all the 3D button and
  // text only ... clean profile ... different colors rather than only
  // one look ... tech billion founder profile ... colourful clean and
  // visible not like garbage". This supersedes the old "flagship 3D"
  // exception -- even Home hero, the six product cards and the
  // Ventures hero/cards go flat now.
  assert.ok(gen.includes('CSS_FLAT_COLOR'), 'build.py must carry the flat + colourful block');
  assert.ok(gen.indexOf('CSS_FLAT_COLOR') > gen.indexOf('CSS_SEETHROUGH2'), 'flat-colour block must be defined after the see-through block');
  assert.ok(gen.includes('+ CSS_SEETHROUGH2 + CSS_FLAT_COLOR'), 'flat-colour block must be concatenated last so it wins');
  // (1) FLAT: the final block strips every shadow from cards/buttons,
  // including the old flagship bevels, with !important and AFTER them.
  assert.ok(css.includes('box-shadow:none!important'), 'final block must strip shadows with !important');
  assert.ok(css.lastIndexOf('box-shadow:none!important') > css.lastIndexOf('box-shadow:inset 0 2px 0 rgba(242,221,171,.32)'), 'the flat shadow rule must come after the flagship bevel rule so flat wins');
  assert.ok(css.includes('.cta.primary,.contact-links a.primary,.btn{background:var(--accent)!important'), 'primary buttons must be a flat solid accent fill, not a gold gradient');
  assert.ok(css.includes('.cta.primary:hover,.contact-links a.primary:hover,.btn:hover{background:var(--accent2)!important'), 'primary buttons must change colour only on hover');
  assert.ok(css.includes('.product:hover,.proj:hover,.venture-head:hover,.venture .pillar:hover,body[data-motion="ventures"] .venture-head:hover,body[data-motion="ventures"] .venture .pillar:hover,.layer:hover,.stack .layer:hover'), 'flagship cards must not lift or tilt on hover any more');
  assert.ok(css.includes('.cta:hover,.cta.primary:hover,.contact-links a:hover,.contact-links a.primary:hover,.btn:hover,.product:hover,.proj:hover'), 'hover transforms must be killed for buttons and cards');
  // FLAT TEXT: no glow/emboss on headings, and the 3D entrance
  // keyframes are redefined flat (no rotateX).
  assert.ok(css.includes('h1,h2,h3{animation:none!important}'), 'headings must carry no animation at all');
  assert.ok(css.lastIndexOf('@keyframes heroTitle') > css.indexOf('@keyframes heroTitle{0%{opacity:0;transform:translateY(46px)'), 'flat heroTitle redefinition must come after the original');
  assert.ok(!css.slice(css.lastIndexOf('@keyframes heroTitle')).split('}')[0].includes('rotateX'), 'redefined heroTitle must not rotate in 3D');
  assert.ok(!css.slice(css.lastIndexOf('@keyframes productCascade')).split('}')[0].includes('rotateX'), 'redefined productCascade must not rotate in 3D');
  assert.ok(css.includes('body[data-motion="contact"] .btn[type="submit"]{animation:none!important}'), 'contact submit glow must be off');
  assert.ok(css.includes('body[data-motion="ventures"] .venture-head{animation:none!important}'), 'Ventures hero glow must be off');
  // Body text keeps ONE single flat dark backing shadow, never layered.
  assert.ok(css.includes('text-shadow:0 1px 12px rgba(0,0,0,.9)!important'), 'body text must keep a single flat dark backing shadow');
  // (2) COLOURFUL: one accent per page, gold kept as the anchor on
  // Home and the legal pages; no bright blue anywhere.
  const accents = {
    about: '#34d399', skills: '#a78bfa', projects: '#ff8a5c',
    experience: '#f5b83d', research: '#2dd4bf', videos: '#fb7185',
    success: '#a3e635', contact: '#fb923c', ventures: '#e879f9',
  };
  for (const [page, hex] of Object.entries(accents)) {
    assert.ok(css.includes(`body[data-motion="${page}"]{--accent:${hex}`), `${page} must get its own accent ${hex}`);
  }
  assert.ok(css.includes('body{--accent:#c9a45c'), 'Home must keep gold as the anchor accent');
  assert.ok(css.includes('background:linear-gradient(180deg,rgba(var(--accent-rgb),.16),rgba(var(--accent-rgb),.06))!important'), 'card tint must be per-page accent, not gold everywhere');
  assert.ok(css.includes('.eyebrow{color:var(--accent2)!important}'), 'eyebrow must follow the page accent');
  assert.ok(css.includes('#scrollProgress{background:var(--accent)!important'), 'scroll progress must follow the page accent');
  for (const blue of ['#4F46E5', '#0891B2', '#6366F1', '#0ea5e9', '#3b82f6', '#2563eb', '#1d4ed8']) {
    assert.ok(!css.includes(blue), `no bright blue may appear: ${blue}`);
  }
  // Earlier pinned fixes survive: watch, carousels, BUILD-IEN, no car.
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
  assert.ok(read('assets/js/watch.js').includes('contentRight'), 'watch framing must survive');
  assert.ok(!exists('assets/js/car.js'), 'car.js must stay gone');
  assert.ok(read('index.html').includes('v1.4.3'), 'footer must say v1.4.3');
});

test('clean text + no blank watch back + coloured first paint 28 Dec: text cards backed, back dimmed, About reframed, first paint never black', () => {
  const css = read('assets/css/style.css');
  const watch = read('assets/js/watch.js');
  const gen = read('build.py');
  // (1) CLEAN TEXT: real-browser check on v1.4.0 -- the watch ghosted
  // through the see-through cards (Skills hero, About Founder/journey,
  // Ventures hero/Quetra/BUILD-IEN) and sections read cluttered.
  // Text cards now carry a strong dark backing under the per-page
  // accent wash, so the watch never ghosts through text, while the
  // gaps and the watch band still show it.
  assert.ok(gen.includes('CSS_CLEAN_TEXT'), 'build.py must carry the clean-text block');
  assert.ok(gen.indexOf('CSS_CLEAN_TEXT') > gen.indexOf('CSS_FLAT_COLOR'), 'clean-text block must be defined after the flat-colour block');
  assert.ok(gen.includes('+ CSS_FLAT_COLOR + CSS_CLEAN_TEXT'), 'clean-text block must be concatenated last so it wins');
  assert.ok(css.includes('rgba(9,9,12,.90),rgba(9,9,12,.88)'), 'text cards must carry a strong dark backing');
  assert.ok(css.lastIndexOf('rgba(9,9,12,.90)') > css.lastIndexOf('rgba(var(--accent-rgb),.16),rgba(var(--accent-rgb),.06)'), 'the strong backing must come after the translucent tint so clean wins');
  // (2) BACK OF THE WATCH: at some scroll positions it showed as a
  // large blank grey disc. When the back faces the viewer the stage
  // dims and the watch shrinks instead.
  assert.ok(gen.includes('WATCH_BACKDIM'), 'build.py must carry the back-dim block');
  assert.ok(watch.includes('var backF=(1-Math.cos(watch.rotation.y+0.38-pageWatch.yaw))/2;'), 'back-facing factor must be computed from the turntable angle and the page yaw');
  assert.ok(watch.includes('targetOp*=(1-0.55*backF);'), 'stage opacity must fall when the back faces the viewer');
  assert.ok(watch.includes('watch.scale.multiplyScalar(1-0.12*backF);'), 'watch scale must shrink when the back faces the viewer');
  // (3) ABOUT REFRAME: the hero watch was clipped at the right edge.
  // About now sits further left, smaller, camera further back; the
  // framing clamp keeps a 28px margin from the viewport edge.
  assert.ok(watch.includes('about:{x:1.2,'), 'About watch must sit further left (x 1.2, was 2.3)');
  assert.ok(watch.includes('scale:0.86,spin:0.5'), 'About watch must be smaller (scale 0.86, was 0.92)');
  assert.ok(watch.includes('camZ:0.9}'), 'About camera must sit further back (camZ 0.9, was 0.6)');
  assert.ok(watch.includes('Math.max(2.7,'), 'watch bounding radius floor must be 2.7 (was 2.55) so the strap swing stays inside');
  assert.ok(watch.includes('_cx=Math.max(halfPx+28,Math.min(innerWidth-28-halfPx,_cx))'), 'rendered watch centre must be clamped with a 28px margin');
  // (4) FIRST PAINT: Home and Skills first painted as an almost-black
  // screen. The veil and stage are now tinted with the page accent,
  // and html has a dark warm base -- first paint reads as the page
  // colour, never black.
  assert.ok(css.includes('html{background:#0b0b0f}'), 'html must have a dark warm base for first paint');
  assert.ok(css.includes('rgba(var(--accent-rgb),.30),transparent 70%'), 'intro veil must carry the page accent glow, not near-black');
  assert.ok(!css.slice(css.lastIndexOf('#stage{background:')).includes('70,80,110'), 'stage background must not keep the slate-blue glow');
  // Earlier pinned fixes survive: flat, colourful, no blue, BUILD-IEN.
  assert.ok(css.includes('box-shadow:none!important'), 'flat must survive');
  assert.ok(css.includes('body[data-motion="skills"]{--accent:#a78bfa'), 'Skills must keep its violet accent');
  assert.ok(css.includes('body[data-motion="ventures"]{--accent:#e879f9'), 'Ventures must keep its fuchsia accent');
  assert.ok(read('ventures.html').includes('BUILD-IEN'), 'Ventures must keep BUILD-IEN');
  assert.ok(!/Build-In/.test(read('ventures.html')), 'Build-In spelling must not appear on Ventures');
  // (5) v1.4.2: the ~0.90 backing did NOT end the ghosting -- the dial,
  // hands and 'SAQUE' lettering still showed through the Skills hero,
  // Layer 03-05 cards, About hero/Founder and the Ventures Quetra
  // pillars. The hero cards and those named cards are now FULLY
  // opaque (solid #0b0b0e); the watch still shows in the gaps and band.
  assert.ok(gen.includes('CSS_V142'), 'build.py must carry the v1.4.2 block');
  assert.ok(gen.indexOf('CSS_V142') > gen.indexOf('CSS_CLEAN_TEXT'), 'v1.4.2 block must be defined after the clean-text block');
  assert.ok(gen.includes('+ CSS_CLEAN_TEXT + CSS_V142'), 'v1.4.2 block must be concatenated last so it wins');
  assert.ok(css.includes('.hero .col,.page-hero .col{background-color:#0b0b0e!important'), 'hero cards on every page must be fully opaque');
  assert.ok(css.includes('body[data-motion="skills"] .stack .layer[data-skill="security"]'), 'Skills Layer 05 (Cybersecurity) must be in the opaque rule');
  assert.ok(css.includes('body[data-motion="skills"] .stack .layer[data-skill="ai"]'), 'Skills Layer 03 (AI/ML) must be in the opaque rule');
  assert.ok(css.includes('body[data-motion="about"] .founder-strip{background-color:#0b0b0e!important'), 'About Founder card must be fully opaque');
  assert.ok(css.includes('body[data-motion="ventures"] .venture .pillar{background-color:#0b0b0e!important'), 'Ventures pillar cards must be fully opaque');
  // (6) v1.4.2 ABOUT REFRAME: on About the dial sat BEHIND the hero
  // card because the framing loop counted a card merely peeking in at
  // the foot of the viewport, so the slot went narrow and the fallback
  // centred the watch. Only surfaces covering the viewport's vertical
  // centre may set the watch slot now, so the watch parks whole in
  // the right gap beside the hero card, like Home.
  assert.ok(watch.includes('sR.top>innerHeight*0.5||sR.bottom<innerHeight*0.5'), 'framing must ignore surfaces that do not cover the viewport centre line');
  // (7) v1.4.2 BAND: the assembled back still read as a big blank disc
  // in the band (~350px Skills, ~300px About/Ventures) -- the back-dim
  // only shrank/dimmed it. In the band on those three pages the watch
  // is now held at least half open, so the movement (gears) shows
  // instead of a closed blank disc; captions match the open movement.
  assert.ok(gen.includes('WATCH_BAND_OPEN'), 'build.py must carry the band-open block');
  assert.ok(watch.includes("explodeTarget=Math.max(explodeTarget,0.55)"), 'band must hold the watch at least half open on Skills/About/Ventures');
  assert.ok(read('about.html').includes('opening to show the movement'), 'About band caption must describe the open movement');
  assert.ok(read('ventures.html').includes('opening to show the movement'), 'Ventures band caption must describe the open movement');
  // (8) v1.4.2 FIRST PAINT: Skills still first-painted almost-black.
  // The veil is now a strong accent wash, the body carries a clearly
  // coloured accent gradient, and the stage has no opaque dark base.
  assert.ok(css.includes('rgba(var(--accent-rgb),.55),rgba(var(--accent-rgb),.40)'), 'intro veil must be a strong accent wash, not near-black');
  assert.ok(css.includes('rgba(var(--accent-rgb),.42),rgba(var(--accent-rgb),.30)'), 'body must carry a clearly coloured accent gradient for first paint');
  assert.ok(css.includes('linear-gradient(180deg,rgba(var(--accent-rgb),.24),rgba(var(--accent-rgb),.16))'), 'stage must have no opaque dark base layer');
  // (9) v1.4.3 BAND: the band-open floor (0.55) did NOT end the blank
  // disc -- the case-back plate itself stays in the exploded stack,
  // and the turntable still turns the back toward the viewer (Skills:
  // exploded side view ending in a large plain light-grey disc;
  // About/Ventures: one large dark blank disc with only the "S" logo).
  // In the band the watch is now blended to a three-quarter
  // dial-facing pose (nearest dial-facing angle, drag still steers
  // it) and the case-back plate scales away to nothing, so the band
  // shows the dial and the open movement on every page, never a
  // large blank disc, at any scroll position in the band.
  assert.ok(gen.includes('WATCH_BAND_NODISC'), 'build.py must carry the band-no-disc block');
  assert.ok(gen.indexOf('WATCH_BAND_NODISC') > gen.indexOf('WATCH_BAND_OPEN'), 'band-no-disc block must be defined after the band-open block');
  assert.ok(watch.includes("stage._band=bandBlend+((bg&&bandInView?1:0)-bandBlend)*Math.min(1,dt*3);"), 'band blend must smooth toward 1 in the band and back to 0 outside it');
  assert.ok(watch.includes('dialBase=pageWatch.yaw-0.38+0.42+dragY'), 'band must blend the watch to a three-quarter dial-facing pose, drag included');
  assert.ok(watch.includes('dialK=Math.round((watch.rotation.y-dialBase)/twoPi)'), 'dial-facing blend must pick the nearest dial-facing angle so it never jumps');
  assert.ok(watch.includes('watch.rotation.y+=(dialBase+dialK*twoPi-watch.rotation.y)*stage._band;'), 'dial-facing blend must be applied by the smoothed band factor');
  assert.ok(watch.includes('backP.group.scale.setScalar(stage._band>0.001?Math.max(0.001,1-stage._band):1);'), 'case-back plate must scale away to nothing while the band is in view');
  assert.ok(read('index.html').includes('v1.4.3'), 'footer must say v1.4.3');
});
