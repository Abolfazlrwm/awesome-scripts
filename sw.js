/* Keep offline storage private to this gallery installation. Other projects
   on the same GitHub Pages origin share CacheStorage, not our worker scope. */
const scope = self.registration.scope;
const prefix = 'awesome-scripts:' + scope + ':';
const VERSION = prefix + 'shell-5';
const pages = ['', 'index.html', 'compare.html', 'search.html', 'stats.html'];
const shell = pages.concat([
  'manifest.json', 'data/catalog.js', 'data/stats.js', 'data/stats-history.js',
  'assets/favicon.svg', 'assets/icon-192.png', 'assets/icon-512.png'
]);
const urlFor = path => new URL(path, scope).href;
const pageUrls = new Set(pages.map(urlFor));
const assetUrls = new Set(shell.map(urlFor));
const searchFiles = new Set(['data/code-index.json.gz', 'data/code-texts.json.gz'].map(urlFor));
const searchManifest = urlFor('data/search-manifest.json');

function cacheable(response) {
  return response.ok && !response.redirected && !/\b(?:private|no-store)\b/i.test(response.headers.get('Cache-Control') || '');
}

async function latestManifest(request) {
  const cache = await caches.open(VERSION).catch(() => null);
  let response;
  try { response = await fetch(request, {cache: 'no-cache'}); }
  catch (networkError) {
    const fallback = cache && await cache.match(searchManifest);
    if (!fallback) throw networkError;
    return fallback;
  }
  if (cache && cacheable(response)) {
    try { await cache.put(searchManifest, response.clone()); } catch (_) { /* still serve it */ }
  }
  return response;
}

async function fingerprintedFile(request, canonical, digest) {
  const cache = await caches.open(VERSION).catch(() => null);
  const hit = cache && await cache.match(request);
  if (hit) return hit; // The page verifies hits before decoding, too.
  const response = await fetch(request);
  if (!cache || !cacheable(response)) return response;
  const bytes = await response.clone().arrayBuffer();
  const actual = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)),
    b => b.toString(16).padStart(2, '0')).join('');
  if (actual === digest) {
    try {
      await cache.put(request, response.clone());
      // Keep the current and previous versions per resource for old tabs,
      // but never let repeated updates accumulate full source archives forever.
      const revisions = (await cache.keys()).filter(key => key.url.split('?')[0] === canonical);
      await Promise.all(revisions.slice(0, -2).map(key => cache.delete(key)));
    } catch (_) { /* cache quotas must not block a valid network response */ }
  }
  return response;
}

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
  if (url.href === searchManifest) {
    event.respondWith(latestManifest(request));
    return;
  }
  const fingerprint = /^\?sha256=([0-9a-f]{64})$/.exec(url.search);
  if (searchFiles.has(canonical) && fingerprint) {
    event.respondWith(fingerprintedFile(request, canonical, fingerprint[1]));
    return;
  }
  if (!assetUrls.has(url.href)) return;
  event.respondWith((async () => {
    const cache = await caches.open(VERSION);
    const hit = await cache.match(request);
    if (hit) return hit;
    const response = await fetch(request);
    if (cacheable(response)) {
      try { await cache.put(request, response.clone()); } catch (_) { /* quota: still serve the response */ }
    }
    return response;
  })());
});
