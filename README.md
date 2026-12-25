# FOWAH

The website of [FOWAH](https://fowah.net), a technology consultancy and custom software team. One scroll through six 3D places, led by the FOWAH robot: landing pad, skyway, workshop, launch site, red planet, orbit. FOWAH writes itself in letters while the site loads, then the robot builds up behind it. The hunch, a small light, circles the robot and takes the shape of each service. The city appears as you scroll.

**How the surroundings look real:** each place was modelled and lit in Blender with real light paths, and saved as photos in six directions. The site lays those photos back over simple shapes, so near things still move against far ones. The robot, cars, ship, water, hologram and sparks are live, and are lit by the same photos.

- Install: `npm install`
- See it: `npm run dev`, then http://localhost:5191
- Build: `npm run build`
- Publish to fowah.net: `npm run deploy` (needs access to the Cloudflare account). The form's email key is a Cloudflare secret and is never in this repository; `npm run set-key` sets it

| Where | What |
|---|---|
| `index.html` | All home page words. Each `data-beat` block is one stop of the camera |
| `src/services.js`, `tools/pages.mjs` | Words and template for the seven service pages and the 404 page (rewritten on each start and build) |
| `src/world/worlds.js` | The six places. `keys` are the camera stops: `b` stop number, `p` position, `l` look at, `f` lens, `s` / `ps` shift on wide / phone screens |
| `src/world/robot.js`, `shapes.js` | The robot, its poses and the hologram shapes |
| `src/world/parts.js` | Flying cars, far lights, ship, launch smoke |
| `src/world/photo.js` | Loads the photos and lays them over the shapes. Only the current place and its neighbours stay in memory |
| `src/world/engine.js` | Drawing, transitions between places, the dark behind the words, automatic sharpness (one picture size for scrolling, a sharper one for standing still) |
| `src/loader.js` | The loading screen. It ends exactly on the hero word |
| `bake/` | Scripts that made the files in `public/w`. Places: `port.py`, `avenue.py`, `studio.py`, `yard.py`, `mars.py`, `orbit.py` (shared tools in `kit.py`, `parts.py`; skies in `sky.py`). Live things: `robot.py`, `things.py`, `sdf.py` |
| `tools/brochure/` | The brochure, `public/FOWAH-Brochure.pdf`. `art.py` models the pictures in Blender, `engrave.py` turns them into prints, `brochure.html` holds the words, `make.mjs` makes the PDF and checks that nothing overlaps |
| `worker/` | Sends the form by email |

Change a place: run `python bake/sky.py <place>` once, then Blender on `bake/<place>.py` with `-- view` for a quick look or `-- shoot` for the real photos, then `python bake/pack.py <place>`. `bash bake/all.sh skies` redoes everything (about two hours on this laptop, without the NVIDIA card).

Built with three.js, Lenis, Vite, Blender and Cloudflare Workers.

© FOWAH. All rights reserved. The code is public to read; it is not licensed for reuse.
