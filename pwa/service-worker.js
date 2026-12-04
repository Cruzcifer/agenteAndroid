/* PWA shell registration. The live dashboard requires an internet connection. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
