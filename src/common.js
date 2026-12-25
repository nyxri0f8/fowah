// Shared by every page: smooth scrolling, the menu, the sound button and the drawing loop.
import './style.css'
import Lenis from 'lenis'
import { loader } from './loader.js'
export const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)]
export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, root = document.documentElement
export const lenis = calm ? null : new Lenis({ lerp: .075, wheelMultiplier: .9, anchors: true })
export const go = (el, now) => { const y = typeof el === 'number' ? el : el.getBoundingClientRect().top + scrollY + 1; lenis ? lenis.scrollTo(y, { immediate: now, duration: 2.2, force: true }) : scrollTo(0, y) }

const menu = $('#menu')
$('#open').addEventListener('click', () => { menu.showModal(); lenis?.stop() })
menu.addEventListener('close', () => lenis?.start())
menu.addEventListener('click', e => { const a = e.target.closest('a'); if (a) menu.close() })

// the marker on the top bar: under the part you are in, or the one you point at
const bar = $('.bar'), tag = $('.bar__mark'), parts = $$('.dots a'); let now = -1
const under = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el), l = parseFloat(s.paddingLeft), w = r.width - l - parseFloat(s.paddingRight); tag.style.width = w + 'px'; tag.style.translate = r.left + l + 'px 0' }
export const mark = (i = now) => {
  now = i; parts.forEach((d, k) => k === i ? d.setAttribute('aria-current', 'true') : d.removeAttribute('aria-current')); $('.bar__chat', bar).toggleAttribute('data-here', i === parts.length - 1 && !!parts[1].offsetWidth); if (i < 0) return
  if (!parts[1].offsetWidth) { const w = innerWidth / parts.length; tag.style.width = w * (i + 1) + 'px'; tag.style.translate = '0 0' } else under(i === 0 ? $('.logo', bar) : i === parts.length - 1 ? $('.bar__chat', bar) : parts[i])
}
for (const el of [$('.logo', bar), ...parts, $('.bar__chat', bar)]) { el.addEventListener('pointerenter', e => e.pointerType === 'mouse' && under(el)); el.addEventListener('pointerleave', () => mark()) }
addEventListener('resize', () => mark()); document.fonts.ready.then(() => mark())

const btn = $('#sound')
let snd
btn?.addEventListener('click', async () => { snd ??= await import('./sound.js'); const on = snd.toggle(); btn.setAttribute('aria-pressed', on); $('span', btn).textContent = on ? 'Sound on' : 'Sound off' })
export const soundAt = p => snd?.place(p)

const write = loader(calm)
export async function world(canvas, first, arg, second) {   // null when the browser can't draw it; the words then stand on their own
  const plain = () => { root.classList.add('nogl', 'ready'); return null }
  try {
    const { Engine } = await import('./world/engine.js'), e = new Engine(canvas); let k = 0; const t = setInterval(() => { k += (92 - k) * .07; write.set(k / 100) }, 80)
    const late = setTimeout(() => root.classList.add('ready'), 9000)   // never hold the words back for long
    if (second) e.keep = [first, second]
    try { await e.load(first, arg).wait; e.tune(first); if (second) await Promise.race([e.load(second).wait.then(() => { e.worlds[second].photo.feed(true); e.rehearse(first, second) }).catch(() => {}), new Promise(r => setTimeout(r, 4000))])
      if (second) { const T = performance.now(); for (const n of ['studio', 'yard', 'moon', 'orbit']) if (performance.now() - T < 1300) await Promise.race([e.load(n).wait?.catch(() => {}), new Promise(r => setTimeout(r, 1500))]) }   // the shapes of the other places; their photos come later
    } finally { clearInterval(t); clearTimeout(late) }
    await write.done(); return e
  } catch (err) { console.error(err); return plain() }
}
export function loop(e, step) {
  let last = performance.now(), size = 0
  const size2 = () => { clearTimeout(size); size = setTimeout(() => e.size(), 120) }; addEventListener('resize', size2)
  const f = now => { requestAnimationFrame(f); lenis?.raf(now); const dt = Math.min(.25, (now - last) / 1000); last = now; const s = step(now / 1000, dt); if (e && s && !document.hidden) e.frame(s, now / 1000, dt) }
  requestAnimationFrame(f)
}
