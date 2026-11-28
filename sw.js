// Service worker: keeps a copy of the app on the device so it opens and works with no internet.
// When you publish a new version, bump VERSION so devices pick up the update.
const VERSION = "notes-board-v1";
const FONTS = "notes-board-fonts";   // Google Fonts, kept separately so app updates don't re-download them
const FILES = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./assets/cork.jpg",
  "./assets/wood.webp",
  "./assets/note-mint-0.webp", "./assets/note-mint-1.webp",
  "./assets/note-sky-0.webp", "./assets/note-sky-1.webp",
  "./assets/note-butter-0.webp", "./assets/note-butter-1.webp",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/maskable-512.png",
  "./icons/apple-touch-icon.png"
];

// Install: save all the app files.
self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

// Activate: delete copies from older versions (but keep the fonts).
self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION && k !== FONTS).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);

  // The page itself: try the network first (so updates arrive), fall back to the saved copy offline.
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req)
        .then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put("./index.html", copy)); return res; })
        .catch(() => caches.match("./index.html"))
    );
    return;
  }

  // Fonts: use the saved copy if there is one, otherwise download and save it for next time.
  if (url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com") {
    e.respondWith(
      caches.open(FONTS).then(c => c.match(req).then(hit => hit || fetch(req).then(res => {
        if (res.ok || res.type === "opaque") c.put(req, res.clone());
        return res;
      })))
    );
    return;
  }

  // Everything else from this site: saved copy first, network if it isn't saved.
  if (url.origin === location.origin) {
    e.respondWith(caches.match(req, { ignoreSearch: true }).then(hit => hit || fetch(req)));
  }
});
