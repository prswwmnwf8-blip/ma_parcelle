// Service worker : garde l'application et les données en cache pour un usage sans réseau.
// Stratégie : réseau d'abord (pour avoir les mises à jour), cache si le réseau manque.
const CACHE = 'ma-parcelle-v3';
const BASE = ['./', 'index.html', 'donnees/173970000D1300.json'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(BASE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys()
    .then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    fetch(e.request)
      .then((r) => {
        // on garde aussi les polices Google (réponses opaques) et les autres parcelles consultées
        if (r.ok || r.type === 'opaque') { const copie = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copie)); }
        return r;
      })
      .catch(() => caches.match(e.request, { ignoreSearch: e.request.mode === 'navigate' }))
  );
});
