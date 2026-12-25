// The loading screen: FOWAH writes itself in letters, bottom to top, turns solid and stays where it is as the hero word.
const CHARS = 'FOWAH01#FOWAH01/', small = innerWidth < 700
export function loader(calm) {
  const veil = document.getElementById('veil'); if (!veil) return { set() {}, done: async () => {} }
  const cv = document.createElement('canvas'), sheet = document.createElement('div'), g = cv.getContext('2d'); veil.append(cv, sheet)   // the sheet is black with the word in white; multiplied over the letters it cuts them to the word's exact shape
  const hero = document.querySelector('.hero .word'); let word, cols = 0, rows = 0, cw, ch, D, state, need, tiles, seen = 0, p = 0, solid = 0, to = 0, end = 0, over = false
  const paint = color => { const t = document.createElement('canvas'); t.width = cw * CHARS.length; t.height = ch; const c = t.getContext('2d'); c.fillStyle = color; c.font = `700 ${ch * .74}px 'Martian Mono Variable', monospace`; c.textAlign = 'center'; c.textBaseline = 'middle';[...CHARS].forEach((s, i) => c.fillText(s, (i + .5) * cw, ch * .54)); return t }
  function layout() {
    word?.remove(); word = document.createElement('p'); word.className = 'word'; word.innerHTML = '<i>F</i><i>O</i><i>W</i><i>A</i><i>H</i>'; sheet.append(word)
    const inPlace = hero && scrollY < 40 && location.hash.length < 2, r = inPlace && hero.getBoundingClientRect()
    if (r) { word.style.left = r.left + 'px'; word.style.top = r.top + 'px' } else word.classList.add('word--mid')
    const w = word.getBoundingClientRect(), pad = w.height * .08; D = Math.min(devicePixelRatio, 2); const size = small ? 5 : Math.max(6, Math.min(9, innerWidth / 240)); cw = Math.round(size * D); ch = Math.round(size * 1.7 * D)
    cols = Math.ceil((w.width + pad * 2) * D / cw); rows = Math.ceil((w.height + pad * 2) * D / ch); cv.width = cols * cw; cv.height = rows * ch; cv.style.cssText = `left:${w.left - pad}px;top:${w.top - pad}px;width:${cv.width / D}px;height:${cv.height / D}px`
    state = new Uint8Array(cols * rows).fill(9); need = Float32Array.from(state, (_, i) => (1 - (i / cols | 0) / rows) + Math.random() * .22); tiles = [paint('rgb(255 92 26 / .2)'), paint('#ffd9c2'), paint('#ff5c1a')]
  }
  // 0 waiting, 1 just written, 2 written, 3 solid
  function draw() {
    for (let i = 0; i < state.length; i++) {
      const n = need[i], s = solid > n ? 3 : p < n ? 0 : p - n < .07 ? 1 : 2; if (s === state[i] && (s === 3 || Math.random() > (s === 0 ? .004 : .02))) continue
      state[i] = s; const x = i % cols * cw, y = (i / cols | 0) * ch; if (s === 3) { g.fillStyle = '#ff5c1a'; g.fillRect(x, y, cw, ch) } else { g.clearRect(x, y, cw, ch); g.drawImage(tiles[s], (Math.random() * CHARS.length | 0) * cw, 0, cw, ch, x, y, cw, ch) }
    }
  }
  let last = performance.now(), finish
  function tick(now) {
    if (over) return; requestAnimationFrame(tick); const dt = Math.min(.1, (now - last) / 1000); if (now - seen < 30) return; seen = now; last = now
    if (end) { p = Math.min(1.24, p + dt * 2.6); if (p > .75) solid = Math.min(1.24, solid + dt * 2.6) } else p += (to - p) * (1 - Math.exp(-dt * 5))
    draw(); if (solid >= 1.24) { over = true; finish() }
  }
  // start once the real lettering is here, so the word never changes shape
  let on = false; const begin = () => { if (on) return; on = true; layout(); last = performance.now(); if (calm) { p = solid = 1.24; draw() } else requestAnimationFrame(tick) }
  Promise.all([document.fonts.load("800 100px 'Archivo Variable'", 'FOWAH'), document.fonts.load("700 12px 'Martian Mono Variable'", 'FOWAH01#/')]).then(begin, begin); setTimeout(begin, 1500); addEventListener('resize', () => on && !over && layout()); document.fonts.ready.then(() => on && !over && layout())
  return { set(k) { to = k * 1.1 }, done: () => calm ? Promise.resolve() : new Promise(r => { finish = r; end = 1; setTimeout(r, 2500) }) }
}
