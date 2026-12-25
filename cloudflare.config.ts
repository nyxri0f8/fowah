// Hosting on Cloudflare. `npm run deploy` builds the site and publishes it with the form handler in worker/.
import { bindings, defineConfig } from 'cf/config'

export default defineConfig({
  worker: {
    name: 'fowah',
    entrypoint: './worker/index.js',
    compatibilityDate: '2026-12-01',
    assets: { htmlHandling: 'auto-trailing-slash', notFoundHandling: '404-page', runWorkerFirst: ['/api/*'] },
    env: {
      RESEND_API_KEY: bindings.secret(),   // sends the form's emails; value is stored in Cloudflare, never here
      PER_VISITOR: bindings.rateLimit({ namespace: '7101', simple: { limit: 4, period: 60 } }),
      PER_ADDRESS: bindings.rateLimit({ namespace: '7102', simple: { limit: 2, period: 60 } }),
    },
    domains: ['fowah.net', 'www.fowah.net'],
    workersDev: false,   // only on our own domain
    previewUrls: false,
  },
})
