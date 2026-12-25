// Stores the Resend key in Cloudflare and publishes the site. Run: npm run set-key
// The key is typed hidden, checked with Resend, passed on in a temporary file and never saved in the project.
import { spawnSync } from 'node:child_process'
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

const ask = text => new Promise((done, stop) => {
  const i = process.stdin; let s = ''
  if (!i.isTTY) return stop(new Error('Run this in a terminal window.'))
  process.stdout.write(text); i.setRawMode(true); i.setEncoding('utf8'); i.resume()
  i.on('data', function on(chunk) {
    for (const c of chunk.replace(/\x1b\[20[01]~/g, '')) {
      if (c === '\r' || c === '\n') { i.setRawMode(false); i.pause(); i.off('data', on); process.stdout.write('\n'); return done(s.trim()) }
      if (c === '\x03') { i.setRawMode(false); console.log('\nStopped. Nothing changed.'); process.exit(1) }
      if (c === '\x7f' || c === '\b') { if (s) { s = s.slice(0, -1); process.stdout.write('\b \b') } } else if (c >= ' ') { s += c; process.stdout.write('*') }
    }
  })
})
const fail = m => { console.error(m); process.exit(1) }

const key = await ask('Paste the Resend key, then press Enter: ').catch(e => fail(e.message))
if (!/^re_\w{16,}$/.test(key)) fail('That is not a Resend key. It starts with re_. Nothing changed.')
const r = await fetch('https://api.resend.com/domains', { headers: { Authorization: `Bearer ${key}` } }).catch(() => fail('Could not reach Resend. Nothing changed.'))
const said = await r.json().catch(() => ({}))
if (!r.ok && said.name !== 'restricted_api_key') fail(`Resend did not accept this key (${r.status}). Nothing changed.`)   // a sending-only key is "restricted", which is what we want
console.log('Resend accepts the key. Publishing the site with it.')

const dir = mkdtempSync(join(tmpdir(), 'fowah-')), file = join(dir, 'key.json')
let code = 1
try {
  writeFileSync(file, JSON.stringify({ RESEND_API_KEY: key }), { mode: 0o600 })
  const root = fileURLToPath(new URL('..', import.meta.url))
  code = spawnSync(process.execPath, [join(root, 'node_modules/cf/bin/cf'), 'deploy', '--secrets-file', file], { cwd: root, stdio: 'inherit' }).status ?? 1
} finally { rmSync(dir, { recursive: true, force: true }) }
console.log(code ? 'Publishing failed. Send Claude the message above.' : 'Done. The key is stored and the site is published.')
process.exit(code)
