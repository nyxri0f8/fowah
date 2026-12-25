// The hunch, already in the shape of this page's service.
import { $, root, world, loop, mark } from './common.js'
mark(2)
const canvas = $('#world'), k = +document.body.dataset.shape
world(canvas, 'studio', k).then(e => { loop(e, () => (document.body.classList.toggle('low', scrollY > innerHeight * .5), document.body.classList.toggle('solid', scrollY > 60), { a: 'studio', ab: Math.min(1, scrollY / innerHeight), mix: 0, kind: 0 })); requestAnimationFrame(() => root.classList.add('ready')) })
