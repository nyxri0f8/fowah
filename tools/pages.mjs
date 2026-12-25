// Writes services/<slug>/index.html for each entry in src/services.js. Runs by itself on every dev start and build (see vite.config.js).
// The menu and footer are taken from the home page, so they only need editing there.
import { readFileSync, writeFileSync, mkdirSync, statSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { SERVICES } from '../src/services.js'

const root = fileURLToPath(new URL('..', import.meta.url)), home = readFileSync(root + 'index.html', 'utf8')
const part = (a, b) => home.slice(home.indexOf(a), home.indexOf(b))
const away = s => s.replaceAll('href="#top" aria-label="FOWAH, back to top"', 'href="/" aria-label="FOWAH, home"').replace(/href="#(?!top)/g, 'href="/#')
const header = away(part('<header', '<canvas')), footer = away(home.slice(home.indexOf('<footer'), home.indexOf('</footer>') + 9)).replace(' data-beat', '')
const stage = '<canvas id="world" aria-hidden="true"></canvas>\n<div class="veil" id="veil" aria-hidden="true"></div>\n'
const SITE = 'https://fowah.net'
// Facts about the company for search engines (schema.org). Only what the brochure and the site already say.
const ORG = { '@type': 'Organization', '@id': SITE + '/#company', name: 'FOWAH', alternateName: 'Fear of Wasting a Hunch', url: SITE + '/', logo: { '@type': 'ImageObject', url: SITE + '/icon-512.png', width: 512, height: 512 }, image: SITE + '/art/share.jpg', description: 'A technology consultancy, custom software and security team.', slogan: 'Technology built around your business.', email: 'hello@fowah.net', contactPoint: { '@type': 'ContactPoint', contactType: 'sales', email: 'hello@fowah.net' }, knowsAbout: SERVICES.map(s => s.name) }
const ld = (...graph) => `<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@graph': graph })}</script>`
const about = s => { const url = `${SITE}/services/${s.slug}/`; return [ORG,
  { '@type': 'Service', '@id': url + '#service', name: s.name, serviceType: s.name, description: s.b, url, image: `${SITE}/art/share-${s.slug}.jpg`, provider: { '@id': ORG['@id'] } },
  { '@type': 'BreadcrumbList', itemListElement: [{ '@type': 'ListItem', position: 1, name: 'FOWAH', item: SITE + '/' }, { '@type': 'ListItem', position: 2, name: s.name, item: url }] }] }
export const homeLd = ld({ ...ORG, makesOffer: SERVICES.map(s => ({ '@type': 'Offer', itemOffered: { '@type': 'Service', name: s.name, description: s.b, url: `${SITE}/services/${s.slug}/` } })) }, { '@type': 'WebSite', '@id': SITE + '/#site', name: 'FOWAH', alternateName: ['Fear of Wasting a Hunch', 'fowah.net'], url: SITE + '/', publisher: { '@id': ORG['@id'] } })

const HEAD = `<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#050608">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="/src/style.css">
<script type="module" src="/src/service.js"></script>`
const page = (s, i) => `<!doctype html>
<!-- Written by tools/pages.mjs from src/services.js. Edit those, not this file. -->
<html lang="en">
<head>
${HEAD}
<title>${s.title} | FOWAH</title>
<meta name="description" content="${s.desc}">
<meta property="og:title" content="${s.name} | FOWAH">
<meta property="og:site_name" content="FOWAH">
<meta property="og:description" content="${s.b}">
<link rel="canonical" href="${SITE}/services/${s.slug}/">
<meta property="og:url" content="${SITE}/services/${s.slug}/">
<meta property="og:type" content="website">
<meta property="og:image" content="${SITE}/art/share-${s.slug}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${s.name} by FOWAH: ${s.scene}">
<meta name="twitter:card" content="summary_large_image">
${ld(...about(s))}
</head>
<body class="page" data-shape="${i}">
<a class="skip" href="#does">Skip to content</a>

${header}${stage}
<main id="top">
  <section class="hero2"><div class="say">
    <a class="back" href="/#${s.slug}">All services</a>
    <h1>${s.name}</h1>
    <p>${s.b}</p>
    <div class="acts"><a class="go" href="/?pick=${s.slug}#chat">Start with this</a></div>
  </div></section>

  <section class="sheet" id="does" aria-labelledby="h-does">
    <h2 id="h-does">What we’ll do</h2>
    <ol class="steps">
${s.does.map(([h, p]) => `      <li><h3>${h}</h3><p>${p}</p></li>`).join('\n')}
    </ol>
  </section>

  <section class="sheet" aria-labelledby="h-known">
    <h2 id="h-known">Sound familiar?</h2>
    <div class="two">
${s.known.map(([h, p]) => `      <div><h3>${h}</h3><p>${p}</p></div>`).join('\n')}
    </div>
    <div class="acts"><p>Tell us about a task that went wrong or took too long. We’ll help you work out a practical next step.</p><a class="go" href="/?pick=${s.slug}#chat">Tell us about it</a></div>
  </section>

  <section class="sheet" aria-labelledby="h-more">
    <h2 id="h-more">More ways we can help</h2>
    <ul class="next">
${SERVICES.map((o, k) => [o, (k - i + SERVICES.length) % SERVICES.length]).filter(([, d]) => d).sort((a, b) => a[1] - b[1]).map(([o]) => `      <li><a href="/services/${o.slug}/"><b>${o.name}</b><span>${o.b}</span></a></li>`).join('\n')}
    </ul>
  </section>
</main>

${footer}
</body>
</html>
`
const missing = `<!doctype html>
<!-- Written by tools/pages.mjs. Edit that, not this file. -->
<html lang="en">
<head>
${HEAD}
<title>Page not found | FOWAH</title>
<meta name="robots" content="noindex">
</head>
<body class="page" data-shape="0">
<a class="skip" href="#top">Skip to content</a>

${header}${stage}
<main id="top">
  <section class="hero2"><div class="say">
    <h1>This page isn’t here</h1>
    <p>The link may be old or mistyped. The home page has everything we do.</p>
    <div class="acts"><a class="go" href="/">Go to the home page</a></div>
  </div></section>
</main>

${footer}
</body>
</html>
`
const save = (f, html) => { let old = ''; try { old = readFileSync(f, 'utf8') } catch {} if (old !== html) writeFileSync(f, html); return f }
export const files = [save(root + '404.html', missing), ...SERVICES.map((s, i) => { const dir = `${root}services/${s.slug}`; mkdirSync(dir, { recursive: true }); return save(dir + '/index.html', page(s, i)) })]
// lastmod is the day each page's own content last changed
const day = f => statSync(f).mtime.toISOString().slice(0, 10)
const pages = [['/', root + 'index.html', 'share'], ...SERVICES.map((s, i) => [`/services/${s.slug}/`, files[i + 1], 'share-' + s.slug])]
save(root + 'public/sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n${pages.map(([u, f, img]) => `  <url><loc>${SITE}${u}</loc><lastmod>${day(f)}</lastmod><image:image><image:loc>${SITE}/art/${img}.jpg</image:loc></image:image></url>`).join('\n')}\n</urlset>\n`)
