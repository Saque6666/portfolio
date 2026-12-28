/* Minimal offline cache for the portfolio shell. */
const CACHE='saque-portfolio-v25';
const CORE=['/','/about','/skills','/projects','/experience','/research','/videos','/success','/contact','/resume','/assets/css/style.css','/assets/js/main.js','/manifest.webmanifest'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).catch(()=>{}));self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim();});
/* network-first v1.2.0: the old cache-first handler served stale CSS/JS to returning visitors, which is one reason new animation looked unchanged. Network first, cache only as offline fallback. */
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;var u=new URL(e.request.url);if(u.origin!==location.origin)return;e.respondWith(fetch(e.request).then(function(res){if(res.ok){var copy=res.clone();caches.open(CACHE).then(function(c){c.put(e.request,copy);}).catch(function(){});}return res;}).catch(function(){return caches.match(e.request).then(function(r){return r||caches.match('/');});}));});
