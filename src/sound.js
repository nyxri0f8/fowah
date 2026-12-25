// Air and a low chord for each place, made in the browser. Off until the visitor turns it on.
const PLACE = { port: [420, .5, [146.8, 220, 293.7]], skyway: [900, 1, [110, 164.8, 220]], studio: [180, .25, [130.8, 196, 311.1]], yard: [520, .6, [123.5, 185, 277.2]], mars: [330, .55, [98, 146.8, 246.9]], orbit: [600, .6, [146.8, 220, 370]] }
let x, out, band, windGain, osc, on = false, at = 'port'
function build() {
  x = new AudioContext(); out = x.createGain(); out.gain.value = 0; out.connect(x.destination)
  const n = x.sampleRate * 6, b = x.createBuffer(2, n, x.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let l = 0; for (let i = 0; i < n; i++) { l = l * .97 + (Math.random() * 2 - 1) * .03; d[i] = l * 6 } for (let i = 0; i < 9000; i++) { const k = i / 9000; d[i] = d[i] * k + d[n - 9000 + i] * (1 - k) } }
  const s = x.createBufferSource(); s.buffer = b; s.loop = true; s.loopEnd = 6 - 9000 / x.sampleRate; band = x.createBiquadFilter(); band.type = 'bandpass'; band.Q.value = .7; windGain = x.createGain(); s.connect(band).connect(windGain).connect(out); s.start()
  const lfo = x.createOscillator(), lg = x.createGain(); lfo.frequency.value = .13; lg.gain.value = 140; lfo.connect(lg).connect(band.frequency); lfo.start()
  const low = x.createBiquadFilter(); low.type = 'lowpass'; low.frequency.value = 520; low.connect(out)
  osc = [0, 1, 2].map(i => { const o = x.createOscillator(), g = x.createGain(), t = x.createOscillator(), tg = x.createGain(); o.type = 'triangle'; g.gain.value = .045; t.frequency.value = .07 + i * .043; tg.gain.value = .025; t.connect(tg).connect(g.gain); t.start(); o.connect(g).connect(low); o.start(); return o }); tune(at, 0)
}
function tune(p, s = 3) { const [f, g, n] = PLACE[p], t = x.currentTime; band.frequency.setTargetAtTime(f, t, s / 3 + .01); windGain.gain.setTargetAtTime(g * .5, t, s / 3 + .01); osc.forEach((o, i) => o.frequency.setTargetAtTime(n[i], t, s / 3 + .01)) }
export const place = p => { if (p === at) return; at = p; if (x) tune(p) }
export function toggle() { on = !on; if (on && !x) build(); if (on) x.resume(); out.gain.setTargetAtTime(on ? .5 : 0, x.currentTime, .5); return on }
document.addEventListener('visibilitychange', () => { if (x && on) document.hidden ? x.suspend() : x.resume() })
