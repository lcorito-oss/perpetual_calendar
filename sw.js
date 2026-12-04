/* Perpetuo — service worker: guarda todos los archivos para usar la app 100% sin conexión.
   Estrategia "stale-while-revalidate": responde al instante desde la caché y, con conexión,
   actualiza los archivos en segundo plano; la versión nueva se ve en la siguiente apertura. */
const CACHE = "perpetuo-v4";
const FILES = [
  "./", "./index.html", "./manifest.json", "./moon-surface.png",
  "./fonts/Cardo-Bold.ttf",
  "./textures/mesa.jpg", "./textures/pino.jpg", "./textures/laton.jpg", "./textures/papel.jpg",
  "./maquina/tablero.jpg", "./maquina/dia.webp", "./maquina/mes.webp", "./maquina/sem.webp",
  "./maquina/p1.webp", "./maquina/p2.webp", "./maquina/p3.webp", "./maquina/p4.webp", "./maquina/p5.webp",
  "./maquina/p6.webp", "./maquina/p7.webp", "./maquina/p8.webp",
  "./maquina/tapa.webp", "./maquina/marco.webp", "./maquina/bisel.webp",
  "./icons/icon-192.png", "./icons/icon-512.png", "./icons/icon-maskable-512.png", "./icons/apple-touch-icon.png"
];

self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(FILES)).then(() => self.skipWaiting()));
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
      const red = fetch(req).then(res => { if (res && res.ok) cache.put(req, res.clone()); return res; }).catch(() => null);
      return cached || (await red) || (await cache.match("./index.html"));
    })
  );
});
