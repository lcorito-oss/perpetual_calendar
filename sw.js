/* Órbita — service worker: cachea todos los archivos para uso 100% offline.
   Estrategia "stale-while-revalidate": responde al instante desde la caché y, con
   conexión, actualiza los archivos en segundo plano. La versión nueva se ve en la
   siguiente apertura, sin tener que borrar nada. */
const CACHE = "orbita-v10";
const FILES = [
  "./",
  "./index.html",
  "./manifest.json",
  "./moon-surface.png",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-512.png",
  "./icons/apple-touch-icon.png"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE).then(cache => cache.addAll(FILES)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET" || new URL(req.url).origin !== self.location.origin) return;
  event.respondWith(
    caches.open(CACHE).then(async cache => {
      const cached = await cache.match(req, { ignoreSearch: true });
      const red = fetch(req).then(res => {
        if (res && res.ok) cache.put(req, res.clone());
        return res;
      }).catch(() => null);
      return cached || (await red) || (await cache.match("./index.html"));
    })
  );
});
