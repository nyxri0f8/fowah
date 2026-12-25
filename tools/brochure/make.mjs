// node tools/brochure/make.mjs <art dir> <out.pdf> [pages.jpg dir]   puts words and pictures together into the PDF
// Needs playwright (set PLAYWRIGHT to a package.json next to it) and python with qrcode for the QR code.
import { createRequire } from 'node:module'
import { readFileSync, writeFileSync, copyFileSync, mkdirSync, rmSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { fileURLToPath, pathToFileURL } from 'node:url'
const [art, out, shots] = process.argv.slice(2), here = fileURLToPath(new URL('.', import.meta.url))
const { chromium } = createRequire(process.env.PLAYWRIGHT || import.meta.url)('playwright')
const qr = execFileSync('python', ['-c', "import qrcode; q=qrcode.QRCode(border=0,error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data('https://fowah.net/'); q.make(fit=True); m=q.get_matrix(); print('<svg viewBox=\"0 0 %d %d\" shape-rendering=\"crispEdges\"><path fill=\"#140804\" d=\"%s\"/></svg>'%(len(m),len(m),''.join('M%d %dh1v1h-1z'%(x,y) for y,r in enumerate(m) for x,v in enumerate(r) if v)))"]).toString()
const page = here + '_print.html'
writeFileSync(page, readFileSync(here + 'brochure.html', 'utf8').replaceAll('src="art/', `src="${pathToFileURL(art).href}/`).replace('<!--QR-->', qr))
const b = await chromium.launch({ channel: 'msedge' }), p = await (await b.newContext({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: shots ? 1.5 : 1 })).newPage()
await p.goto(pathToFileURL(page).href, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready)
// the cover word fills the width exactly
await p.evaluate(() => { const h = document.querySelector('#cover'), r = document.createRange(); r.selectNodeContents(h); const w = r.getBoundingClientRect().width, s = parseFloat(getComputedStyle(h).fontSize); h.style.fontSize = s * h.clientWidth / (w - s * .045) * 1.0 + 'px' })
// other one-line titles shrink until they fit
await p.evaluate(() => document.querySelectorAll('.fit').forEach(h => { const r = document.createRange(); r.selectNodeContents(h); const w = r.getBoundingClientRect().width, W = 182 / 25.4 * 96; if (w > W) h.style.fontSize = parseFloat(getComputedStyle(h).fontSize) * W / w + 'px' }))
// nothing may stick out of a page or run into something else
const bad = await p.evaluate(() => [...document.querySelectorAll('.pg')].flatMap((g, i) => { const G = g.getBoundingClientRect(), E = [...g.querySelectorAll('h1,h2,h3,p,a')].filter(e => e.offsetWidth && !e.querySelector('h1,h2,h3,p')), B = E.map(e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect() }), o = []; B.forEach((r, k) => { if (r.left < G.left + 20 || r.right > G.right - 20 || r.top < G.top + 20 || r.bottom > G.bottom - 14) o.push(`page ${i + 1} edge: ${E[k].textContent.slice(0, 40)}`); B.slice(k + 1).forEach((q, j) => { if (r.left < q.right - 1 && q.left < r.right - 1 && r.top < q.bottom + 2 && q.top < r.bottom + 2 && !E[k].contains(E[k + 1 + j])) o.push(`page ${i + 1} overlap: ${E[k].textContent.slice(0, 30)} / ${E[k + 1 + j].textContent.slice(0, 30)}`) }) }); return o }))
console.log(bad.length ? bad.join('\n') : 'layout ok')
await p.pdf({ path: out, preferCSSPageSize: true, printBackground: true, tagged: true, outline: false })
if (shots) { mkdirSync(shots, { recursive: true }); const G = await p.$$('.pg'); for (let i = 0; i < G.length; i++) await G[i].screenshot({ path: `${shots}/page-${i + 1}.jpg`, type: 'jpeg', quality: 88 }) }
await b.close(); rmSync(page)
