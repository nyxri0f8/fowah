import { fileURLToPath } from 'node:url'
import { cloudflare } from '@cloudflare/vite-plugin'
import { files, homeLd } from './tools/pages.mjs'   // writes the service pages first

export default {
  appType: 'mpa',
  plugins: [cloudflare(), { name: 'home-facts', transformIndexHtml: (html, { path }) => path === '/index.html' ? html.replace('</head>', homeLd + '\n</head>') : html }],
  environments: { client: { build: { rollupOptions: { input: [fileURLToPath(new URL('index.html', import.meta.url)), ...files] } } } },   // pages only; worker/ builds separately
}
