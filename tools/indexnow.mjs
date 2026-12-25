// Tells Bing, Yandex and other IndexNow search engines that the pages changed. Google does not use this; it reads the sitemap.
import { readFileSync, readdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
const root = fileURLToPath(new URL('..', import.meta.url)), key = readdirSync(root + 'public').find(f => /^[0-9a-f]{32}\.txt$/.test(f)).slice(0, -4)
const urlList = [...readFileSync(root + 'public/sitemap.xml', 'utf8').matchAll(/<loc>(.*?)<\/loc>/g)].map(m => m[1])
const r = await fetch('https://api.indexnow.org/indexnow', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ host: 'fowah.net', key, keyLocation: `https://fowah.net/${key}.txt`, urlList }) })
console.log('IndexNow:', r.status, `${urlList.length} pages`)
