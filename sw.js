// Service worker de Mi Canastita: guarda la app para que abra sin internet
const CACHE = 'canastita-v20';
const APP = ['./', './index.html', './manifest.webmanifest', './icons/osita-192.png', './icons/osita-512.png',
             './icons/osita-adaptable-192.png', './icons/osita-adaptable-512.png', './icons/osita-apple-180.png', './icons/osita-icono.svg'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(APP)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.pathname.endsWith('/version.json')) return;   // siempre directo del servidor
  if (url.origin === location.origin && (url.pathname.endsWith('.webmanifest') || url.pathname.includes('/icons/'))) {
    // manifest e íconos: primero del servidor, así el celular siempre instala el ícono correcto
    e.respondWith(fetch(req, { cache: 'no-cache' }).then(r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put(req, c)); } return r; })
      .catch(() => caches.match(req)));
    return;
  }
  if (req.mode === 'navigate') {
    // Abre al instante con la copia guardada y la renueva en segundo plano para la próxima vez
    const red = fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' })
      .then(r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put('./index.html', c)); } return r; });
    e.respondWith(caches.match('./index.html').then(hit => {
      if (hit) { e.waitUntil(red.catch(() => {})); return hit; }
      return red.catch(() => caches.match('./index.html'));
    }));
    return;
  }
  if (url.origin === location.origin || url.host.endsWith('fonts.googleapis.com') || url.host.endsWith('fonts.gstatic.com')) {
    e.respondWith(caches.match(req).then(hit => {
      const net = fetch(req).then(r => { if (r.ok || r.type === 'opaque') { const c = r.clone(); caches.open(CACHE).then(x => x.put(req, c)); } return r; })
        .catch(() => hit);
      return hit || net;
    }));
  }
});
