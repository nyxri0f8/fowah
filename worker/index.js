// Receives the "Where do we begin?" form. Sends the enquiry to our inbox, then a welcome email to the person who wrote.
import { welcome } from './welcome.js'

const TO = 'hello@fowah.net'
const SITE = 'FOWAH website <website@fowah.net>'   // enquiries come from here; replying goes to the visitor
const HELLO = 'FOWAH <hello@fowah.net>'            // welcome emails come from here
export const SERVICES = ['Technology consulting', 'Custom software', 'Web and mobile apps', 'Process automation', 'System integration', 'Security and encryption', 'Maintenance and support']

const json = (body, status = 200) => Response.json(body, { status, headers: { 'Cache-Control': 'no-store' } })
const line = (v, max) => (typeof v === 'string' ? v : '').replace(/[\p{Cc}\p{Cf}\u2028\u2029]+/gu, ' ').trim().slice(0, max)
const block = (v, max) => (typeof v === 'string' ? v : '').replace(/\r\n?/g, '\n').replace(/[^\P{Cc}\n\t]/gu, '').trim().slice(0, max)
const isEmail = v => /^[^\s@<>"(),;:\\[\]]+@[^\s@<>"(),;:\\[\]]+\.[^\s@<>"(),;:\\[\].]{2,}$/.test(v)
// The welcome email can go to any address typed in the form, so it never repeats free text. A name that isn't plainly a name is left out.
export const greeting = name => /^[\p{L}\p{M}][\p{L}\p{M} .'’-]{0,39}$/u.test(name) && !/\.\S/.test(name.replace(/\b\p{L}\./gu, '')) ? name : ''

async function send(env, mail, key) {
  if (env.RESEND_API_KEY === 'local') { console.log('[not sent, local test]', JSON.stringify(mail)); return true }
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST', body: JSON.stringify(mail), signal: AbortSignal.timeout(12000),
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json', 'Idempotency-Key': key },
  })
  if (!r.ok) console.error('Resend refused', r.status, (await r.text()).slice(0, 300))
  return r.ok
}
const trySend = (...a) => send(...a).catch(e => { console.error('Send failed', e.message); return false })

export async function enquiry(request, env) {
  if (request.method !== 'POST') return json({ error: 'method' }, 405)
  if (request.headers.get('Origin') !== new URL(request.url).origin) return json({ error: 'origin' }, 403)
  if (+request.headers.get('Content-Length') > 20000) return json({ error: 'size' }, 413)
  const d = await request.json().catch(() => null)
  if (!d || typeof d !== 'object') return json({ error: 'body' }, 400)
  if (d.website) return json({ ok: true, welcomed: true })   // hidden field: only bots fill it in

  const name = line(d.name, 80), email = line(d.email, 200).toLowerCase()
  const picks = Array.isArray(d.services) ? SERVICES.filter(s => d.services.includes(s)) : []
  const parts = [['The problem', block(d.problem, 3000)], ['The people', block(d.people, 3000)], ['The goal', block(d.goal, 3000)]].filter(p => p[1])
  if (!name) return json({ error: 'name' }, 400)
  if (!isEmail(email)) return json({ error: 'email' }, 400)
  if (!parts.length && !picks.length) return json({ error: 'message' }, 400)

  const ip = request.headers.get('CF-Connecting-IP') || 'local'
  const [a, b] = await Promise.all([env.PER_VISITOR.limit({ key: ip }), env.PER_ADDRESS.limit({ key: email })])
  if (!a.success || !b.success) return json({ error: 'slow' }, 429)

  const id = crypto.randomUUID()
  const ok = await trySend(env, {
    from: SITE, to: [TO], reply_to: `${email}`, subject: `New enquiry from ${name}${picks.length ? ': ' + picks.join(', ') : ''}`,
    text: [`Name: ${name}\nEmail: ${email}${picks.length ? '\nInterested in: ' + picks.join(', ') : ''}`, ...parts.map(([h, t]) => `${h}\n${t}`), 'Sent from the form on fowah.net. Press reply to answer them directly.'].join('\n\n'),
  }, id + '-in')
  if (!ok) return json({ error: 'send' }, 502)   // the page then offers their own email app instead
  const welcomed = await trySend(env, { from: HELLO, to: [email], reply_to: TO, ...welcome(greeting(name), picks) }, id + '-out')
  return json({ ok: true, welcomed })
}

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname === '/api/enquiry') return enquiry(request, env)
    return json({ error: 'not found' }, 404)
  },
}
