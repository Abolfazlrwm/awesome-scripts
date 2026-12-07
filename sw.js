/* Keep offline storage private to this gallery installation. Other projects
   on the same GitHub Pages origin share CacheStorage, not our worker scope. */
const scope = self.registration.scope;
const prefix = 'awesome-scripts:' + scope + ':';
const VERSION = prefix + 'shell-4';
const pages = ['', 'index.html', 'compare.html', 'search.html', 'stats.html'];
const shell = pages.concat([
  'manifest.json', 'data/catalog.js', 'data/stats.js', 'data/stats-history.js',
  'assets/favicon.svg', 'assets/icon-192.png', 'assets/icon-512.png'
]);
const urlFor = path => new URL(path, scope).href;
const pageUrls = new Set(pages.map(urlFor));
const assetUrls = new Set(shell.concat(['data/code-index.json.gz', 'data/code-texts.json.gz']).map(urlFor));

self.addEventListener('install', event => {
  event.waitUntil(caches.open(VERSION).then(cache => cache.addAll(shell.map(urlFor)))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(key => key.startsWith(prefix) && key !== VERSION).map(key => caches.delete(key))
  )).then(() => self.clients.claim()));
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || request.headers.has('Authorization') || request.cache === 'no-store') return;
  const url = new URL(request.url);
  const canonical = url.origin + url.pathname;
  if (request.mode === 'navigate' && pageUrls.has(canonical)) {
    // Filter and search terms are not cache keys. Use the precached public page
    // only on a network failure, never a different page or another app's cache.
    event.respondWith(fetch(request).catch(async error => {
      const cached = await (await caches.open(VERSION)).match(canonical);
      if (!cached) throw error;
      return cached;
    }));
    return;
  }
  if (!assetUrls.has(url.href)) return;
  event.respondWith((async () => {
    const cache = await caches.open(VERSION);
    const hit = await cache.match(request);
    if (hit) return hit;
    const response = await fetch(request);
    const policy = response.headers.get('Cache-Control') || '';
    if (response.ok && !response.redirected && !/\b(?:private|no-store)\b/i.test(policy)) {
      try { await cache.put(request, response.clone()); } catch (_) { /* quota: still serve the response */ }
    }
    return response;
  })());
});
