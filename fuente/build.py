"""Arma la carpeta pwa/ a partir de app.html: index.html completo, manifest, service worker e íconos."""
import json, re, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent      # carpeta fuente/
OUT = ROOT.parent                          # la app se genera en la raíz del repositorio
(OUT / "icons").mkdir(parents=True, exist_ok=True)

BASKET = """
<path d="M150 262 C150 120 362 120 362 262" fill="none" stroke="#EBA3B5" stroke-width="24" stroke-linecap="round"/>
<circle cx="198" cy="252" r="44" fill="#CFDCC6"/>
<circle cx="306" cy="246" r="48" fill="#F0DCA6"/>
<path d="M300 200 q16 -26 40 -22 q-10 26 -40 22z" fill="#A9C29C"/>
<path d="M118 300 L394 300 L362 424 Q357 442 338 442 L174 442 Q155 442 150 424 Z" fill="#FFF3E6"/>
<g stroke="#F5C6D1" stroke-width="10" stroke-linecap="round">
<line x1="138" y1="340" x2="374" y2="340"/><line x1="148" y1="380" x2="364" y2="380"/><line x1="160" y1="418" x2="352" y2="418"/>
<line x1="200" y1="306" x2="208" y2="436"/><line x1="256" y1="306" x2="256" y2="436"/><line x1="312" y1="306" x2="304" y2="436"/>
</g>
<rect x="96" y="268" width="320" height="50" rx="25" fill="#EBA3B5"/>
<g transform="translate(256 150)">
<path d="M0 0 C-30 -40 -78 -30 -70 6 C-64 34 -24 22 0 0Z" fill="#F28FAD"/>
<path d="M0 0 C30 -40 78 -30 70 6 C64 34 24 22 0 0Z" fill="#F28FAD"/>
<path d="M-6 6 L-30 58 L-12 52 L-2 66 Z M6 6 L30 58 L12 52 L2 66 Z" fill="#E2789A"/>
<circle r="15" fill="#F9B9CB"/>
</g>"""

GRAD = ('<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#FAD0DC"/><stop offset="1" stop-color="#FDE6EE"/></linearGradient></defs>')
# La canastita del ícono lleva un cuerpo durazno (no blanco) para que nada se lea como "marco"
CANASTA = BASKET.replace('fill="#FFF3E6"', 'fill="#F8E8DA"')

# Ícono de la app: osita rosada asomándose de su canastita con una fresa con carita, a sangre completa
FONDO = '''<defs>
<linearGradient id="fondo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFD9E4"/><stop offset=".55" stop-color="#FCE3EC"/><stop offset="1" stop-color="#FFEBDF"/></linearGradient>
<radialGradient id="luz" cx=".5" cy=".4" r=".6"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".75"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<linearGradient id="cesta" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6B3C5"/><stop offset="1" stop-color="#EE9DB4"/></linearGradient>
</defs>
<rect width="512" height="512" fill="url(#fondo)"/>
<rect width="512" height="512" fill="url(#luz)"/>
<g fill="#FFFFFF" opacity=".75">
<path d="M78 112c0-10 14-14 18-4 4-10 18-6 18 4 0 12-18 20-18 20s-18-8-18-20z"/>
<path d="M410 92c0-8 11-11 14-3 3-8 14-5 14 3 0 9-14 16-14 16s-14-7-14-16z"/>
<path d="M436 210l5 11 11 5-11 5-5 11-5-11-11-5 11-5z"/>
<path d="M70 236l4 9 9 4-9 4-4 9-4-9-9-4 9-4z"/>
</g>'''
FIGURA = '''
<!-- Osita -->
<g transform="translate(222 214)">
<circle cx="-62" cy="-66" r="34" fill="#F2A9BC"/><circle cx="-62" cy="-66" r="18" fill="#FFE3EA"/>
<circle cx="62" cy="-66" r="34" fill="#F2A9BC"/><circle cx="62" cy="-66" r="18" fill="#FFE3EA"/>
<ellipse cx="0" cy="0" rx="98" ry="90" fill="#F6BACA"/>
<ellipse cx="0" cy="30" rx="44" ry="33" fill="#FFF1F4"/>
<ellipse cx="0" cy="16" rx="14" ry="10" fill="#7A4258"/>
<path d="M0 26v10M-12 42c6 6 18 6 24 0" stroke="#7A4258" stroke-width="6" stroke-linecap="round" fill="none"/>
<circle cx="-38" cy="-8" r="10" fill="#4D2F3D"/><circle cx="38" cy="-8" r="10" fill="#4D2F3D"/>
<circle cx="-34" cy="-12" r="3.5" fill="#fff"/><circle cx="42" cy="-12" r="3.5" fill="#fff"/>
<ellipse cx="-62" cy="24" rx="15" ry="9" fill="#F48FAD" opacity=".7"/><ellipse cx="62" cy="24" rx="15" ry="9" fill="#F48FAD" opacity=".7"/>
<!-- moño -->
<g transform="translate(-74 -96) rotate(-18)"><path d="M0 0C-12-22-40-20-38 2-36 22-12 16 0 0Z" fill="#F07CA0"/><path d="M0 0C12-22 40-20 38 2 36 22 12 16 0 0Z" fill="#F07CA0"/><circle r="9" fill="#E2628B"/></g>
</g>
<!-- Fresa con carita -->
<g transform="translate(350 222) rotate(12)">
<path d="M0 66C-38 50-60 20-60-8c0-24 20-38 38-34 8 2 15 6 22 10 7-4 14-8 22-10 18-4 38 10 38 34 0 28-22 58-60 74z" fill="#F7849F"/>
<path d="M-36-38c12 4 24 10 36 14 12-4 24-10 36-14-4 16-18 24-36 24s-32-8-36-24z" fill="#9FD8AC"/>
<g fill="#FFE1E9"><ellipse cx="-38" cy="4" rx="3" ry="5"/><ellipse cx="38" cy="4" rx="3" ry="5"/><ellipse cx="-24" cy="40" rx="3" ry="5"/><ellipse cx="24" cy="40" rx="3" ry="5"/><ellipse cx="0" cy="54" rx="3" ry="5"/></g>
<circle cx="-15" cy="10" r="6" fill="#5A2E43"/><circle cx="15" cy="10" r="6" fill="#5A2E43"/>
<circle cx="-13" cy="8" r="2" fill="#fff"/><circle cx="17" cy="8" r="2" fill="#fff"/>
<path d="M-7 22c4 5 10 5 14 0" stroke="#5A2E43" stroke-width="4" stroke-linecap="round" fill="none"/>
<ellipse cx="-30" cy="22" rx="8" ry="5" fill="#E85D86" opacity=".5"/><ellipse cx="30" cy="22" rx="8" ry="5" fill="#E85D86" opacity=".5"/>
</g>
<!-- Canastita (sin contornos) -->
<path d="M92 300h328l-30 128c-4 18-18 30-36 30H158c-18 0-32-12-36-30z" fill="url(#cesta)"/>
<g fill="#FBD3DE"><rect x="112" y="340" width="288" height="12" rx="6"/><rect x="124" y="384" width="264" height="12" rx="6"/><rect x="138" y="426" width="236" height="10" rx="5"/></g>
<rect x="74" y="282" width="364" height="44" rx="22" fill="#F48FAD"/>
<rect x="96" y="290" width="150" height="10" rx="5" fill="#FFFFFF" opacity=".45"/>
<!-- corazón en la canasta -->
<path d="M256 412c-20-14-34-26-34-42 0-12 9-20 19-20 7 0 12 4 15 9 3-5 8-9 15-9 10 0 19 8 19 20 0 16-14 28-34 42z" fill="#FFFFFF" opacity=".9"/>'''
def icono(escala):
    t = f'translate({256*(1-escala)} {256*(1-escala)+12*escala}) scale({escala})'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{FONDO}<g transform="{t}">{FIGURA}</g></svg>'


# Se quitan los íconos viejos: con nombres nuevos el celular no puede reutilizar los anteriores
# (los nombres app-* se mantienen con el dibujo nuevo: si un celular guardó un manifest viejo, igual encuentra el ícono)
for viejo in ["icon-192.png", "icon-512.png", "apple-touch-icon.png", "maskable-512.png", "favicon.svg"]:
    (OUT / "icons" / viejo).unlink(missing_ok=True)
(OUT / "icons" / "osita-icono.svg").write_text(icono(0.86))
(OUT / "icons" / "app-icono.svg").write_text(icono(0.86))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    for name, size, svg in [
        ("osita-192.png", 192, icono(0.90)),
        ("osita-512.png", 512, icono(0.90)),
        ("osita-adaptable-192.png", 192, icono(0.80)),
        ("osita-adaptable-512.png", 512, icono(0.80)),
        ("osita-apple-180.png", 180, icono(0.90)),
        ("osita-96.png", 96, icono(0.90)),
        ("osita-144.png", 144, icono(0.90)),
        ("osita-256.png", 256, icono(0.90)),
        ("osita-384.png", 384, icono(0.90)),
        ("osita-32.png", 32, icono(1.0)),
        # copias con los nombres anteriores
        ("app-192.png", 192, icono(0.90)),
        ("app-512.png", 512, icono(0.90)),
        ("app-adaptable-192.png", 192, icono(0.80)),
        ("app-adaptable-512.png", 512, icono(0.80)),
        ("app-apple-180.png", 180, icono(0.90)),
    ]:
        pg.set_viewport_size({"width": size, "height": size})
        pg.set_content(f'<html><body style="margin:0;background:transparent">'
                       f'<div style="width:{size}px;height:{size}px">{svg.replace("<svg ", f"<svg width={size} height={size} ")}</div></body></html>')
        pg.screenshot(path=str(OUT / "icons" / name), omit_background=True)
    b.close()

manifest = {
    "name": "Mi Canastita – Lista de compras",
    "short_name": "Mi Canastita",
    "description": "Lista de compras simple con íconos que cambian según el producto.",
    "lang": "es-PE",
    "id": "./",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#FFFAFB",
    "theme_color": "#FFFAFB",
    "icons": [
        {"src": "icons/osita-adaptable-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
        {"src": "icons/osita-adaptable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        {"src": "icons/osita-96.png", "sizes": "96x96", "type": "image/png", "purpose": "any"},
        {"src": "icons/osita-144.png", "sizes": "144x144", "type": "image/png", "purpose": "any"},
        {"src": "icons/osita-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/osita-256.png", "sizes": "256x256", "type": "image/png", "purpose": "any"},
        {"src": "icons/osita-384.png", "sizes": "384x384", "type": "image/png", "purpose": "any"},
        {"src": "icons/osita-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    ],
}
(OUT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))

SW = """// Service worker de Mi Canastita: guarda la app para que abra sin internet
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
"""
(OUT / "sw.js").write_text(SW)

src = (ROOT / "app.html").read_text()
src = re.sub(r"<title>.*?</title>\s*", "", src, count=1)
src = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\s*', "", src, count=1)

HEAD = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=0.9, viewport-fit=cover">
<title>Mi Canastita</title>
<meta name="description" content="Lista de compras simple con íconos que cambian según el producto.">
<meta name="theme-color" content="#FFFAFB" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#221A1F" media="(prefers-color-scheme: dark)">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/osita-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="icons/osita-192.png" sizes="192x192" type="image/png">
<link rel="icon" href="icons/osita-icono.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icons/osita-apple-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Mi Canastita">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}</style>
<script>window.VERSION_APP = "__VERSION__";</script>
"""
head_part, body_part = src.split("</style>", 1)
SWREG = """<script>
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function(){ navigator.serviceWorker.register('sw.js').catch(function(){}); });
}
</script>
"""
VERSION = re.search(r"const CACHE = '([^']+)'", SW).group(1)
HEAD = HEAD.replace("__VERSION__", VERSION)
(OUT / "version.json").write_text(json.dumps({"v": VERSION}))
html = HEAD + head_part + "</style>\n</head>\n<body>\n" + body_part + SWREG + "</body>\n</html>\n"
(OUT / "index.html").write_text(html)
print("ok", [str(x.relative_to(OUT)) for x in sorted(OUT.rglob("*")) if x.is_file()])
