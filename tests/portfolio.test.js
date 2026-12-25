// Portfolio test suite — run with: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const exists = (p) => fs.existsSync(path.join(ROOT, p));

const PAGES = ['index', 'about', 'skills', 'projects', 'experience', 'research',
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
  'https://www.linkedin.com/in/mohammed-saque-n',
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

test('watch-only: watch code only on home, Three.js vendored locally with CDN fallback', () => {
  assert.ok(exists('assets/vendor/three.min.js'), 'vendored three.min.js missing');
  assert.ok(fs.statSync(path.join(ROOT, 'assets/vendor/three.min.js')).size > 100000);
  assert.ok(read('index.html').includes('assets/vendor/three.min.js'));
  assert.ok(read('index.html').includes('cdn.jsdelivr.net/gh/Saque6666/portfolio@main/assets/vendor/three.min.js'),
    'home must fall back to the identical vendored file from the repo if the local file is absent');
  assert.ok(read('assets/js/watch.js').includes('__tries'), 'watch must wait/retry for THREE before giving up');
  assert.ok(read('index.html').includes('id="stage"'), 'home must have the watch stage');
  for (const p of PAGES.filter((x) => x !== 'index')) {
    assert.ok(!read(`${p}.html`).includes('id="stage"'), `${p} must not carry the 3D stage`);
    assert.ok(!read(`${p}.html`).includes('three.min.js'), `${p} must not load Three.js`);
  }
  const watch = read('assets/js/watch.js');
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
  for (const r of ['about', 'skills', 'projects', 'experience', 'research', 'videos', 'success', 'contact', 'privacy', 'terms', 'resume']) {
    assert.ok(sitemap.includes(`/${r}`), `sitemap missing /${r}`);
  }
});

test('honest labels present', () => {
  const all = PAGES.map((p) => read(`${p}.html`)).join('\n');
  assert.ok(all.includes('practice simulation'));
  assert.ok(all.includes('ephemeral demo storage'));
  assert.ok(all.includes('no real cloud connectors'));
});

test('vercel.json rewrites cover every route', () => {
  const cfg = JSON.parse(read('vercel.json'));
  const sources = cfg.rewrites.map((r) => r.source);
  for (const r of ['about', 'skills', 'projects', 'experience', 'research', 'videos', 'success', 'contact', 'privacy', 'terms', 'resume']) {
    assert.ok(sources.includes(`/${r}`), `vercel.json missing rewrite /${r}`);
  }
});
