import { $, $$, calm, root, lenis, go, world, loop, soundAt, mark } from './common.js'

/* ---------- where the scroll is in the journey ---------- */
const chat = $('#chat'), chapters = $$('.world').map(el => ({ el, name: el.dataset.world, place: el.dataset.place, beats: $$('[data-beat]', el).map(b => ({ el: b })) }))
const all = chapters.flatMap(c => c.beats.map(b => Object.assign(b, { c })))
let vh = innerHeight, form = 1e9
function measure() { vh = innerHeight; const y = scrollY; form = chat.getBoundingClientRect().top + y; for (const b of all) { const r = b.el.getBoundingClientRect(); b.top = r.top + y; b.h = r.height; b.pin = b.el.classList.contains('beat') } for (const c of chapters) { c.top = c.beats[0].top; c.bottom = c.beats.at(-1).top + c.beats.at(-1).h } }
const beatAt = (c, y) => { const B = c.beats; let i = 0; while (i < B.length - 1 && y >= B[i + 1].top) i++; return i - .5 + (y - B[i].top) / B[i].h }
// how each place turns into the next: 0 through the robot's core, 1 along the contour lines, 2 up through cloud
const JOIN = [0, 0, 0, 0, 2]
const REACH = .42

const place = $('#place'), part = $('#part')
let here = -1
const flags = {}, flag = (k, v) => { if (flags[k] !== v) document.body.classList.toggle(k, flags[k] = v) }
for (const b of all) b.shade = b.el.classList.contains('hero') ? null : (b.el.classList.contains('r') ? 'r' : 'l') + ($('.say ul', b.el) || $$('.say p', b.el).length > 2 ? '+' : '')   // + is a long text
function step(now, dt) {
  const y = scrollY + vh / 2; let i = 0; while (i < chapters.length - 1 && y > chapters[i].bottom) i++
  const c = chapters[i], reach = vh * REACH, out = y - (c.bottom - reach), into = c.top + reach - y; let a = c, b = null, mix = 0, kind = 0
  if (i < chapters.length - 1 && out > 0) { b = chapters[i + 1]; mix = out / (reach * 2); kind = JOIN[i] } else if (i > 0 && into > 0) { a = chapters[i - 1]; b = c; mix = 1 - into / (reach * 2); kind = JOIN[i - 1] }
  const top = scrollY
  let want = null; for (const q of all) { if (!q.pin) continue; const on = top > q.top - vh * .3 && top < q.top + q.h - vh * .74; if (on !== q.on) { q.on = on; q.el.classList.toggle('on', on) } if (on && q.shade) want = q.shade }
  if (i !== here) { here = i; place.textContent = c.place; part.textContent = `${i + 1} of ${chapters.length}`; soundAt(c.name); mark(i) }
  flag('first', top < vh * .35); flag('solid', top > form - vh * .3); flag('low', top > form - vh * .5)
  if (engine) wanted(i)
  if (b && engine && !engine.ready(b.name)) { b = null; mix = 0; if (a !== c && engine.ready(c.name)) a = c }
  return { a: a.name, ab: beatAt(a, y), b: b?.name, bb: b && beatAt(b, y), mix, kind, dark: want }
}
let engine, asked = -1
const wanted = i => {   // this place first, then its neighbours, then quietly the rest
  if (i === asked) return; asked = i; const L = [i, i + 1, i - 1].filter(k => chapters[k]).map(k => chapters[k].name); (async () => { await engine.near(L); for (const n of L) { if (n !== L[0]) await still(); await engine.load(n).wait } })().then(rest, () => setTimeout(() => { asked = -1 }, 3000))   // a dropped connection: try again
}
let going = false
const still = async () => { for (let i = 0; i < 24 && lenis && Math.abs(lenis.velocity) > .4; i++) await new Promise(r => setTimeout(r, 120)) }   // heavy work waits for a pause in the scroll
async function rest() { if (going) return; going = true; for (const c of chapters) { if (engine.worlds[c.name]?.scene) continue; await still(); try { await engine.load(c.name).wait } catch { going = false; return } await new Promise(r => setTimeout(r, 200)) } }

measure(); new ResizeObserver(measure).observe(document.body); addEventListener('resize', measure)
if (location.hash.length > 1) { const t = document.getElementById(location.hash.slice(1)); if (t) requestAnimationFrame(() => go(t, true)) }
world($('#world'), chapters[0].name, undefined, chapters[1].name).then(e => { engine = e; window.fowah = e; measure(); loop(e, step); setTimeout(() => root.classList.add('ready'), 60) })

/* ---------- the form ---------- */
const picks = new Set, NAMES = ['Technology consulting', 'Custom software', 'Web and mobile apps', 'Process automation', 'System integration', 'Security and encryption', 'Maintenance and support'], slug = s => s.toLowerCase().replaceAll(' ', '-')
function showPicks() { const p = $('#picked'); p.hidden = !picks.size; p.replaceChildren(...[...picks].map(n => { const b = document.createElement('button'); b.type = 'button'; b.textContent = n + ' ×'; b.setAttribute('aria-label', `Remove ${n}`); b.onclick = () => { picks.delete(n); showPicks() }; return b })) }
const want = NAMES.find(n => slug(n) === new URLSearchParams(location.search).get('pick')); if (want) { picks.add(want); showPicks() }
const HINT = 'We’ll email you our brochure and reply to the same address.', MAIL = 'hello@fowah.net', val = id => $(id).value.trim()
const message = () => [picks.size && 'I’d like help with: ' + [...picks].join(', '), val('#f1') && 'The problem: ' + val('#f1'), val('#f2') && 'The people: ' + val('#f2'), val('#f3') && 'The goal: ' + val('#f3')].filter(Boolean).join('\n\n')
const say = t => { $('#hint').textContent = t }
const wrong = (n, t) => { $('#e' + n).textContent = t; const f = $('#f' + n); f.setAttribute('aria-invalid', 'true'); f.focus() }
const mailto = () => { const a = document.createElement('a'); a.href = `mailto:${MAIL}?subject=${encodeURIComponent('A first chat with FOWAH')}&body=${encodeURIComponent(message())}`; a.textContent = `email it to ${MAIL}`; return a }
$('#form').addEventListener('input', e => { e.target.removeAttribute('aria-invalid'); const n = $('#e' + e.target.id.slice(1)); if (n) n.textContent = ''; if (/^f[123]$/.test(e.target.id)) { $('#f1').removeAttribute('aria-invalid'); $('#e1').textContent = '' } })
$('#form').addEventListener('submit', async e => {
  e.preventDefault(); const btn = $('#send'), name = val('#f4'), email = val('#f5'); if (btn.disabled) return
  for (const n of [1, 4, 5]) { $('#e' + n).textContent = ''; $('#f' + n).removeAttribute('aria-invalid') }
  if (!message()) return wrong(1, 'Write a line in any box first, even a rough one.')
  if (!name) return wrong(4, 'Add your name so we know who to reply to.')
  if (!email || !$('#f5').checkValidity() || !/\.[^.]{2,}$/.test(email)) return wrong(5, 'Enter a full email address, like name@company.com.')
  btn.disabled = true; btn.textContent = 'Sending'; say('Sending your message.'); let out = {}
  try { const r = await fetch('/api/enquiry', { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(30000), body: JSON.stringify({ name, email, services: [...picks], problem: $('#f1').value, people: $('#f2').value, goal: $('#f3').value, website: $('#f6').value }) }); out = await r.json() } catch {}
  btn.disabled = false; btn.textContent = 'Send message'
  if (!out.ok) { say(HINT); if (out.error === 'slow') return say('That was a lot of messages at once. Wait a minute, then send again.'); if (out.error === 'email') return wrong(5, 'Enter a full email address, like name@company.com.'); say('Your message didn’t go through. Try again, or '); $('#hint').append(mailto(), '.'); return }
  $('#doneText').textContent = `Our sales team will be in touch with you shortly.${out.welcomed ? ` We’ve also sent a welcome email with our brochure to ${email}. If you can’t see it, check your spam folder.` : ''}`
  $('.form__in').hidden = true; $('#done').hidden = false; $('#done').focus({ preventScroll: true }); $('#done').scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' }); $('#form').reset(); picks.clear(); showPicks(); say(HINT)
})
$('#sendAgain').addEventListener('click', () => { $('#done').hidden = true; $('.form__in').hidden = false; $('#f1').focus() })
