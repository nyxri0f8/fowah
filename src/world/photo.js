// The real surroundings. bake/ traced them with real light and saved what a camera sees in six directions; here those photos are laid back over simple shapes, so near things still move against far ones.
import * as THREE from 'three'
import { small, setEnv } from './base.js'
const FACES = ['px', 'nx', 'py', 'ny', 'pz', 'nz'], get = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r })
const bitmap = u => get(u).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))
export const LIGHT = /* glsl */`vec3 lit(vec3 e){ return (exp2(e*8.9098935)-1.)/40.; }`   // undoes the packing in bake/pack.py
const VERT = /* glsl */`varying vec3 vP; uniform vec3 uShift;
#ifdef FAR
 void main(){ vP=position*2000.+cameraPosition; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }
#else
 void main(){ vec4 w=vec4(position,1.);
 #ifdef USE_INSTANCING
  w=instanceMatrix*w;
 #endif
  vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*vec4(w.xyz+uShift,1.); }
#endif`
const FRAG = /* glsl */`precision highp sampler2DArray; varying vec3 vP; uniform sampler2DArray tPhoto; uniform sampler2D tDepth; uniform vec3 uShift,uA[NUM]; uniform float uW[NUM],uDim,uClip,uTime,uLive; uniform vec4 uRect[6]; uniform float uWide; uniform sampler2D uNoise; ${LIGHT}
void side(vec3 d,out float f,out vec2 p){ vec3 a=abs(d); if(a.x>=a.y&&a.x>=a.z){ f=d.x>0.?0.:1.; p=vec2(d.x>0.?d.z:-d.z,d.y)/a.x; } else if(a.y>=a.z){ f=d.y>0.?2.:3.; p=vec2(-d.x,d.y>0.?-d.z:d.z)/a.y; } else { f=d.z>0.?4.:5.; p=vec2(d.z>0.?-d.x:d.x,d.y)/a.z; } }
vec3 see(int i,vec3 d){ float f; vec2 p; side(d,f,p); vec4 r=uRect[int(f)]; vec2 u=clamp(p/uWide*.5+.5,.0008,.9992); return texture(tPhoto,vec3(r.xy+vec2(u.x,1.-u.y)*r.z,float(i)*LAYERS+r.w)).rgb; }
void main(){
#ifndef FAR
 if(vP.y+uShift.y<uClip) discard;
#endif
 vec3 c=vec3(0.);
#if NUM==1
 #ifdef FAR
  vec3 d=normalize(vP-cameraPosition);
  c=lit(see(0,d)); if(uLive>0.&&d.y>.02){ float an=atan(d.x,-d.z), up=smoothstep(.02,.25,d.y), g=clamp((c.g-c.r*1.3)*7.,0.,1.)*up; c*=1.+g*uLive*((texture2D(uNoise,vec2(an*.9+uTime*.012,d.y*.06)).b-.42)*2.4+(texture2D(uNoise,vec2(an*3.1-uTime*.03,d.y*.1+uTime*.004)).r-.5)*1.1); }
 #else
  c=lit(see(0,vP-uA[0]));
 #endif
#else
 float s=0.; vec3 back=vec3(0.); float bs=0.;
 for(int i=0;i<NUM;i++){ if(uW[i]<.002) continue;
 #ifdef FAR
  vec3 d=normalize(vP-cameraPosition); float v=1.;
 #else
  vec3 d=vP-uA[i]; vec3 h=normalize(vec3(d.x,0.,d.z)); float f; vec2 p; side(d,f,p); vec2 tile=vec2(mod(f,3.),floor(f/3.)); float far=texture2D(tDepth,(tile+clamp(p*.5+.5,.004,.996))/vec2(3.,2.*float(NUM))+vec2(0.,float(i)/float(NUM))).r; float v=smoothstep(3.2,.8,length(d)-far*1.004)+.0004;
 #endif
  float w=uW[i]*v; c+=lit(see(i,d))*w; s+=w; }
 c/=max(s,1e-5);
#endif
 gl_FragColor=vec4(c*uDim,1.); }`
const box = new THREE.BoxGeometry(1, 1, 1)

export async function photo(A, name, r3, { live = 0, meshes = [] } = {}) {
  const j = await get(`/w/${name}.json`).then(r => r.json()), n = j.anchors.length, S = j.size.nz / (small ? 2 : 1), g = new THREE.Group()
  // four sides fill a layer each; up and down share the fifth
  const rect = [0, 1, 4, 4, 2, 3].map((l, i) => new THREE.Vector4(i === 3 ? .5 : 0, 0, j.size[FACES[i]] / j.size.nz, l)), LAYERS = 5
  const tex = new THREE.DataArrayTexture(null, S, S, n * LAYERS); tex.format = THREE.RGBAFormat; tex.type = THREE.UnsignedByteType; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.generateMipmaps = false; tex.source.dataReady = false; tex.needsUpdate = true
  const dep = n > 1 && new THREE.WebGLRenderTarget(3 * 256, 2 * 256 * n, { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })
  const u = { tPhoto: { value: tex }, tDepth: { value: dep ? dep.texture : null }, uShift: { value: new THREE.Vector3() }, uA: { value: j.anchors.map(a => new THREE.Vector3(...a)) }, uW: { value: j.anchors.map((_, i) => i ? 0 : 1) }, uDim: { value: 1 }, uRect: { value: rect }, uWide: { value: j.wide }, uLive: { value: live }, uClip: A.uClip, uTime: A.uTime, uNoise: A.uNoise }
  const m = (far, side = THREE.FrontSide) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERT, fragmentShader: FRAG, defines: { NUM: n, LAYERS: '5.', ...(far ? { FAR: 1 } : {}) }, side, depthWrite: !far })
  const near = m(false), flat = m(false), cubes = new THREE.InstancedMesh(box, near, j.boxes.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0); j.boxes.forEach(([x, y, z, w, h, d, t = 0], i) => cubes.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(Y, t), new THREE.Vector3(w, h, d)))); cubes.frustumCulled = false; if (j.boxes.length) g.add(cubes)
  for (const [x, y, z, w, d] of j.planes) { const f = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2).translate(x, y, z), flat); f.frustumCulled = false; g.add(f) }
  for (const x of meshes) { const f = new THREE.Mesh(x, near); f.frustumCulled = false; g.add(f) }
  const back = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), m(true, THREE.BackSide)); back.renderOrder = -5.5; back.frustumCulled = false; flat.depthWrite = false; g.add(back); for (const o of g.children) if (o !== back) o.renderOrder = o.material === flat ? -5 : -6
  if (dep) {   // how far each camera point could see, so nothing hidden from it gets the wrong picture
    const dm = new THREE.ShaderMaterial({ uniforms: { uC: { value: new THREE.Vector3() } }, vertexShader: `varying vec3 vP; void main(){ vec4 w=vec4(position,1.);\n#ifdef USE_INSTANCING\n w=instanceMatrix*w;\n#endif\n vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: `varying vec3 vP; uniform vec3 uC; void main(){ gl_FragColor=vec4(distance(vP,uC),0.,0.,1.); }` }), sc = new THREE.Scene(), c = new THREE.PerspectiveCamera(90, 1, .3, 3000), D = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], keep = r3.getRenderTarget(), cc = r3.getClearColor(new THREE.Color()), ca = r3.getClearAlpha(), auto = r3.autoClear
    const cb = cubes.clone(); cb.material = dm; sc.add(cb); for (const [x, y, z, w, d] of j.planes) sc.add(new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2).translate(x, y, z), dm)); sc.traverse(o => { o.frustumCulled = false }); r3.autoClear = false; r3.setClearColor(new THREE.Color(3000, 0, 0), 1); r3.setRenderTarget(dep); r3.clear()
    j.anchors.forEach((a, i) => D.forEach((d, f) => { c.position.set(...a); c.up.set(0, f === 2 ? 0 : f === 3 ? 0 : 1, f === 2 ? -1 : f === 3 ? 1 : 0); c.lookAt(a[0] + d[0], a[1] + d[1], a[2] + d[2]); c.updateMatrixWorld(); dm.uniforms.uC.value.set(...a); dep.viewport.set(f % 3 * 256, (i * 2 + (f / 3 | 0)) * 256, 256, 256); r3.setRenderTarget(dep); r3.render(sc, c) })); r3.setRenderTarget(keep); r3.setClearColor(cc, ca); r3.autoClear = auto; dm.dispose()
  }
  const env = await new THREE.TextureLoader().loadAsync(`/w/${name}-env.avif`); env.colorSpace = THREE.NoColorSpace; env.generateMipmaps = false; env.minFilter = env.magFilter = THREE.LinearFilter; env.wrapS = THREE.RepeatWrapping; env.flipY = false; setEnv(A, env)
  // pictures go to the graphics card one strip per frame, so scrolling never waits for them
  const files = n === 1 ? FACES.map(f => [`${name}-${f}`, f, 0]) : j.anchors.flatMap((_, i) => FACES.map(f => [`${name}${i}-${f}`, f, i])), end = small ? '-s.avif' : '.avif'; let todo = [], state = 0, job = null, turn = 0   // 0 away, 1 on its way, 2 here
  const want = on => {   // bring the pictures in, or let go of them when the scroll is far away
    if (on && !state) { state = 1; const me = ++turn; job = Promise.all(files.map(async ([file, f, i]) => { const b = await bitmap(`/w/${file}${end}`), r = rect[FACES.indexOf(f)]; return { b, x: r.x * S | 0, y: 0, z: i * LAYERS + r.w } })).then(l => { if (me !== turn) return l.forEach(p => p.b.close()); todo = l; state = 2 }).catch(e => { if (me === turn) state = 0; throw e }) }
    else if (!on && state) { turn++; state = 0; job = null; todo.forEach(p => p.b.close()); todo = []; tex.dispose() }
    return job
  }
  const gl = r3.getContext(), STRIP = 512
  const feed = (all = false) => { if (!todo.length) return false; r3.initTexture(tex); const t = r3.properties.get(tex).__webglTexture; r3.state.activeTexture(gl.TEXTURE0); r3.state.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE)
    do { const p = todo[0], row = p.row ?? 0, h = Math.min(all ? 1e5 : STRIP, p.b.height - row); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, row); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, p.x, p.y + row, p.z, p.b.width, h, 1, gl.RGBA, gl.UNSIGNED_BYTE, p.b); p.row = row + h; if (p.row >= p.b.height) { p.b.close(); todo.shift() } } while (all && todo.length); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); r3.state.unbindTexture(); return true }
  g.userData = {}; return Object.assign(g, { u, info: j, want, here: () => state === 2, feed, env, dim: v => { u.uDim.value = v }, anchors: j.anchors })
}
