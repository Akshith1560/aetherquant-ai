// Cache only public shells and content-hashed Next assets. Never intercept API calls.
const bucket = 'aq-shell-v1';
const pages = ['/', '/academy'];
self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(bucket);
  for (const path of pages) {
    const response = await fetch(path, {credentials:'omit'});
    if (!response.ok || response.redirected || !response.headers.get('Content-Type')?.includes('text/html')) continue;
    const html = await response.clone().text();
    const urls = new Set(Array.from(html.matchAll(/(?:src|href)="(\/_next\/static\/[^"]+\.(?:js|css)(?:\?[^"]*)?)"/g), m => m[1]));
    if (!urls.size) continue;
    await cache.addAll([...urls]);
    await cache.put(path,response);
  }
})()));
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
self.addEventListener('fetch', event => {
  const r=event.request, url=new URL(r.url);
  if(r.method!=='GET'||url.origin!==self.location.origin) return;
  if(r.mode==='navigate'&&pages.includes(url.pathname)&&!url.search){
    event.respondWith(fetch(r).catch(async()=> (await (await caches.open(bucket)).match(url.pathname,{ignoreVary:true}))||Response.error()));
  }else if(url.pathname.startsWith('/_next/static/')){
    event.respondWith((async()=> (await (await caches.open(bucket)).match(r,{ignoreVary:true}))||fetch(r))());
  }
});
