// The FOWAH robot: rigid armour on 19 joints, a live core in its chest (the hunch) and a hologram it can throw from its hand.
import * as THREE from 'three'
import { mat, V3, C, rand, small, calm } from './base.js'
import { SHAPES } from './shapes.js'

const files = {}
export const model = name => files[name] ??= Promise.all([fetch(`/w/${name}.json`).then(r => r.json()), fetch(`/w/${name}.bin`).then(r => r.arrayBuffer())]).then(([j, b]) => {
  const g = new THREE.BufferGeometry(), n = j.verts
  g.setAttribute('position', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Int16Array(b, j.at[0], n * 4), 4), 3, 0, true)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Int8Array(b, j.at[1], n * 4), 4), 3, 0, true))
  g.setAttribute('info', new THREE.BufferAttribute(new Uint8Array(b, j.at[2], n * 4), 4)); g.setIndex(new THREE.BufferAttribute(j.wide ? new Uint32Array(b, j.at[3], j.index) : new Uint16Array(b, j.at[3], j.index), 1)); g.scale = j.scale; g.info = j; return g
})
/* reflections for painted metal */
export const SHINE = /* glsl */`vec3 env(vec3 d){ return envL(d,.8); }`
let decal
const words = () => { if (decal) return decal; const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = "900 118px 'Archivo Variable', Arial, sans-serif"; x.fillText('FOWAH', 256, 68, 480); x.font = "900 128px 'Archivo Variable', Arial, sans-serif"; x.fillText('01', 256, 196); decal = new THREE.CanvasTexture(c); decal.anisotropy = 8; return decal }

const UP = [-1, 0, 1, 1, 3, 4, 5, 6, 1, 8, 9, 10, 11, 0, 13, 14, 0, 16, 17]
export const J = { hip: 0, chest: 1, head: 2, armL: 3, foreL: 4, handL: 5, finL: 6, tipL: 7, armR: 8, foreR: 9, handR: 10, finR: 11, tipR: 12, legL: 13, shinL: 14, footL: 15, legR: 16, shinR: 17, footR: 18 }
const D = Math.PI / 180
/* a pose is { joint: [x, y, z] } in degrees. "both" copies the left side to the right */
const pose = (o, both = {}) => { const q = Array.from({ length: 19 }, () => new THREE.Quaternion()), e = new THREE.Euler(), set = (k, [x, y, z]) => q[J[k]].setFromEuler(e.set(x * D, y * D, z * D, 'YXZ')); for (const [k, v] of Object.entries(both)) { set(k + 'L', v); set(k + 'R', [v[0], -v[1], -v[2]]) } for (const [k, v] of Object.entries(o)) set(k, v); return q }
export const POSES = {
  stand: pose({ chest: [2, 0, 0], head: [-2, 0, 0] }, { arm: [4, 0, 9], fore: [-16, 0, -2], hand: [0, 0, -4], fin: [-6, 0, -16], tip: [0, 0, -22], leg: [-2, 6, 5], shin: [5, 0, -2], foot: [-3, 0, -3] }),
  proud: pose({ hip: [0, 0, 0], chest: [-4, 0, 0], head: [3, 0, 0] }, { arm: [10, 0, 17], fore: [-26, 0, -6], hand: [0, 0, 0], fin: [0, 0, -72], tip: [0, 0, -84], leg: [-1, 10, 9], shin: [4, 0, -2], foot: [-3, 0, -7] }),
  fly: pose({ hip: [68, 0, 0], chest: [-9, 0, 0], head: [-46, 0, 0], legL: [10, 0, 3], shinL: [14, 0, 0], legR: [2, 0, -3], shinR: [7, 0, 0] }, { arm: [26, 0, 15], fore: [-10, 0, -4], hand: [4, 0, 0], fin: [0, 0, -64], tip: [0, 0, -80], foot: [48, 0, 0] }),
  rise: pose({ hip: [16, 0, 0], chest: [-8, 0, 0], head: [-14, 0, 0], legL: [-20, 0, 4], shinL: [42, 0, 0], legR: [6, 0, -4], shinR: [16, 0, 0] }, { arm: [14, 0, 24], fore: [-22, 0, -8], hand: [0, 0, 14], fin: [0, 0, -12], tip: [0, 0, -14], foot: [34, 0, 0] }),
  show: pose({ chest: [2, -4, 0], head: [12, -10, 2], armR: [-24, 4, -11], foreR: [-78, -20, 0], handR: [-10, -82, 0], finR: [0, 0, 4], tipR: [0, 0, 8], armL: [6, 0, 12], foreL: [-20, 0, -4], finL: [0, 0, -24], tipL: [0, 0, -30] }, { leg: [-2, 6, 5], shin: [5, 0, -2], foot: [-3, 0, -3] }),
  look: pose({ chest: [-5, 10, 0], head: [-20, 14, 0], armL: [2, 0, 12], foreL: [-28, 0, -4], armR: [4, 0, -10], foreR: [-16, 0, 2] }, { fin: [0, 0, -20], tip: [0, 0, -28], leg: [-2, 6, 5], shin: [5, 0, -2], foot: [-3, 0, -3] }),
  point: pose({ chest: [-4, -12, 0], head: [-14, -14, 0], armR: [-104, -10, -14], foreR: [-14, 0, 0], handR: [0, 30, 0], finR: [0, 0, 6], tipR: [0, 0, 8], armL: [6, 0, 14], foreL: [-24, 0, -4], finL: [0, 0, -30], tipL: [0, 0, -40] }, { leg: [-2, 7, 6], shin: [5, 0, -2], foot: [-3, 0, -4] })
}
export const CORE = V3(0, 1.336, .118), HEAD = V3(0, 1.665, 0)

export async function robot(A, { rim = '#ffffff', rimI = .6, spark = '#ff6a22', points = small ? 1100 : 2200, lamp = '#ffb27a', lampI = 0, holo = 0, eye = 1, wet = 0, shade = null } = {}) {
  if (small) wet = 0   // on phones the words sit where the reflection would be
  const g = await model('robot'), P = g.info.pivots.map(p => V3(...p)), o = new THREE.Group(), bones = Array.from({ length: 19 }, () => new THREE.Matrix4()), uB = { value: bones }
  const u = { uB, uRim: { value: C(rim).multiplyScalar(rimI) }, uLamp: { value: V3(0, 9, 0) }, uLampC: { value: C(lamp).multiplyScalar(lampI) }, uEye: { value: eye }, tW: { value: words() }, uHot: { value: C(spark) }, uOn: { value: 1 }, uFloor: { value: 0 }, uWet: { value: wet } }
  const VERT = /* glsl */`attribute vec4 info; uniform float uFloor; uniform mat4 uB[19]; varying vec3 vW,vN,vO; varying float vA,vM,vJ;
    void main(){ vec3 p=position*${g.scale.toFixed(3)}; vO=p; vA=info.x/255.; vM=info.y; vJ=info.z; mat4 m=modelMatrix*uB[int(info.z+.5)]; vec4 w=m*vec4(p,1.); vW=w.xyz; vN=mat3(m)*normal;
#ifdef MIRROR
      w.y=2.*uFloor-w.y;
#endif
      gl_Position=projectionMatrix*viewMatrix*w; }`
  const FRAG = /* glsl */`varying vec3 vW,vN,vO; varying float vA,vM,vJ; uniform float uFloor,uWet; uniform vec3 uRim,uLamp,uLampC,uHot; uniform float uEye,uOn; uniform sampler2D tW; ${SHINE}
    void main(){ if(vW.y<uClip) discard; vec3 cam=cameraPosition;
#ifdef MIRROR
      cam.y=2.*uFloor-cam.y;
#endif
      vec3 N=normalize(vN), V=normalize(cam-vW); float m=floor(vM+.5), jn=floor(vJ+.5), ao=vA*vA*.85+.15*vA; vec3 q=vO*vec3(1.,1.,1.);
      vec4 g1=nz(q.xy*3.1+q.z*2.), g2=nz(q.zy*13.+q.x*9.); vec3 alb=vec3(.56,.575,.60), F0=vec3(.045), glow=vec3(0.); float coat=1., gl=60.;
      if(m<.5){ float ax=abs(vO.x), y=vO.y, z=vO.z, l=9., hot=0., t=0.; vec3 a=vec3(jn);
        if(jn<.5){ l=min(l,abs(z)); }
        else if(jn<1.5){ hot=1.; if(z<-.105){ l=min(abs(y-1.40),abs(ax-.032)); hot=0.; } else { l=min(min(abs(z+.022-.25*(y-1.35)),abs(y-1.418-.32*ax)),ax); if(z>0.) l=min(l,abs(ax-.108-.35*(y-1.33))); } }
        else if(jn<2.5){ l=min(abs(y-1.612+.35*(z-.03)),abs(z+.028+.25*(y-1.68))); if(y<1.625&&z>0.) l=min(l,abs(ax-.034-.3*max(1.60-y,0.))); hot=step(0.,-(y-1.612+.35*(z-.03)))*0.+step(z+.028+.25*(y-1.68),0.)*step(0.,y-1.612+.35*(z-.03)); }
        else if(jn<3.5||(jn>7.5&&jn<8.5)){ if(y>1.345){ hot=1.; l=abs(y-1.452+.3*(ax-.243)); if(y>1.45) l=min(l,abs(z+.005)); } else l=abs(ax-.256); }
        else if(jn<4.5||(jn>8.5&&jn<9.5)){ hot=step(z+.012,0.)*0.+1.; l=min(abs(y-.965-.25*z),abs(z+.012)); }
        else if(jn>12.5&&(jn<13.5||(jn>15.5&&jn<16.5))){ l=min(abs(y-.70-.3*z),abs(z+.012)); if(z>0.) l=min(l,abs(ax-.108-.1*(y-.7))); }
        else if(jn>13.5&&(jn<14.5||(jn>16.5&&jn<17.5))){ hot=1.; l=min(abs(z+.010-.06*(y-.3)),abs(y-.235-.35*z)); if(z>.02) l=min(l,abs(abs(ax-.11)-.026-.02*(y-.3))); }
        else if(jn>14.5){ l=min(abs(z-.085-.3*(y-.05)),abs(z-.012+.2*(y-.05))); }
        vec3 ti=vec3(.23,.245,.27)*(.86+.24*g1.r), pa=vec3(.60,.062,.006)*(.88+.2*g1.g); alb=mix(ti,pa,hot); F0=mix(vec3(.34,.36,.39),vec3(.40,.115,.035),hot)*(.82+.3*g2.r); coat=1.05; gl=46.;
        float aa=fwidth(l)+1e-5, ln=(1.-smoothstep(.0011,.0011+aa*1.3,l))*clamp(.0035/aa,0.,1.); float hi=(1.-smoothstep(.0011,.0011+aa*1.3,abs(l-.0032)))*clamp(.0026/aa,0.,1.); alb*=1.-.93*ln; F0*=1.-.93*ln; F0+=.18*hi; if(jn>2.5&&jn<3.5&&vO.x>.29){ t=texture2D(tW,vec2(.5-vO.z*4.6,.25+(vO.y-1.452)*7.5)).a*step(abs(vO.z),.1)*step(abs(vO.y-1.452),.03); } if(jn>.5&&jn<1.5&&vO.z<-.165&&abs(vO.y-1.428)<.016&&abs(vO.x)<.07){ t=texture2D(tW,vec2(.5-vO.x*6.6,.75+(vO.y-1.428)*13.)).a; } alb=mix(alb,vec3(.80,.82,.85)*(jn>2.5&&jn<8.5?1.:.05),t); }
      else if(m<1.5){ alb=vec3(.022,.024,.029)*(.8+.5*g2.r); coat=.55; gl=22.; }
      else if(m<2.5){ float inv=step(.5,jn)*step(jn,1.5)+step(2.5,jn)*step(jn,3.5)+step(7.5,jn)*step(jn,8.5)+step(13.5,jn)*step(jn,14.5)+step(16.5,jn)*step(jn,17.5); if(inv>.5){ alb=vec3(.42,.44,.47); F0=vec3(.42,.44,.47); } else { alb=vec3(.80,.105,.010); F0=vec3(.34,.10,.03); } }
      else if(m<3.5){ float eyes=step(1.5,jn)*step(jn,2.5)*step(.03,vO.z); glow=mix(uHot*1.7,mix(vec3(1.,.86,.70),uHot,.18)*3.1*uEye,eyes)*uOn; alb=vec3(.02); }
      else if(m<4.5){ alb=vec3(.004,.005,.007); F0=vec3(.07); gl=500.; coat=1.5; }
      else { alb=vec3(.07); F0=vec3(.42,.42,.44)*(.8+.35*g2.g); coat=.9; gl=30.; }
      vec4 g3=nz(q.yx*31.+q.z*17.); N=normalize(N+(vec3(g2.r,g3.g,g2.b)-.5)*(m>.5&&m<1.5?.16:m>4.5?.10:.030)); float worn=smoothstep(.52,.74,g1.b*.6+g2.a*.4), rough=m<.5?.30+.16*worn:m<1.5?.68:m<2.5?.34:m<3.5?.4:m<4.5?.04:.36, coatR=m<.5?.05+.10*worn:.2, coatF=m<.5?1.:m<2.5&&m>1.5?.5:0.;
      float nv=max(dot(N,V),0.), nl=dot(N,uSun), fr=pow(1.-nv,5.); vec3 F=F0+(max(vec3(1.-rough),F0)-F0)*fr; vec3 H=normalize(V+uSun); vec3 R=reflect(-V,N); float occ=clamp(pow(nv+ao,exp2(-16.*rough-1.))-1.+ao,0.,1.);
      vec3 ll=uLamp-vW; float d2=dot(ll,ll); ll/=sqrt(d2); vec3 lampL=uLampC/(1.+d2*2.2); vec3 H2=normalize(V+ll); bool metal=m>4.5||(m<.5)||(m>1.5&&m<2.5&&F0.r>.4); vec3 dif=metal&&m>4.5?alb*.2:alb*(metal?.62:1.);
      vec3 all=envL(N,5.); vec3 c=dif*(all*1.35*ao+uSunC*(max(nl,0.)*2.1+max(nl+.35,0.)*.08)*mix(ao,1.,.35)+lampL*max(dot(N,ll),0.)*2.);
      c+=envL(R,5.*pow(rough,.75))*F*occ*1.5; float fc=(.04+.96*fr)*coatF; c=c*(1.-fc)+envL(R,5.*pow(coatR,.75))*fc*occ*1.35;
      float a2=rough*rough; a2*=a2; float nh=max(dot(N,H),0.), dd=nh*nh*(a2-1.)+1.; c+=uSunC*min(a2/(dd*dd),60.)*.26*F0*max(nl,0.)*ao*2.; float cc=pow(nh,900.)*coatF*26.; c+=uSunC*cc*.05*step(0.,nl)*ao*10.*fc+uSunC*pow(nh,420.)*coatF*1.4*step(0.,nl)*ao; c+=lampL*pow(max(dot(N,H2),0.),36.)*F0*9.;
      c+=uRim*pow(1.-nv,3.2)*smoothstep(-.3,.6,N.y*.6+.4*abs(N.x))*ao*(m>.5&&m<1.5?.3:.55)+glow;
#ifdef MIRROR
      float t=(uFloor-cameraPosition.y)/(2.*uFloor-vW.y-cameraPosition.y); vec2 hit=mix(cameraPosition.xz,vW.xz,t); vec3 vv=normalize(vW-cameraPosition); float wet=smoothstep(.38,.62,nz(hit*.085).r*.7+nz(hit*.31).g*.3); float k=(.05+.95*pow(1.-abs(vv.y),4.))*uWet*mix(.35,1.,wet)*exp(-max(vW.y-uFloor,0.)*.55); gl_FragColor=vec4(c,clamp(k,0.,1.)); if(vW.y<uFloor-.03) discard; return;
#endif
      gl_FragColor=vec4(min(haze(c,vW),vec3(5.)),1.); }`
  const body = new THREE.Mesh(g, mat(A, VERT, FRAG, u))
  body.frustumCulled = false; o.add(body)
  if (wet) { const mm = mat(A, VERT, FRAG, u, { transparent: true, side: THREE.BackSide, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor }); mm.defines = { MIRROR: 1 }; const image = o.image = new THREE.Mesh(g, mm); image.frustumCulled = false; image.renderOrder = -4; o.add(image) }   // its reflection in the wet floor

  if (shade) {   // a hard shadow on the floor, for places with a real sun
    const L = V3(...shade).normalize(), sm = new THREE.ShaderMaterial({ uniforms: { uB }, vertexShader: `attribute vec4 info; uniform mat4 uB[19]; varying vec3 vW; void main(){ vec4 w=modelMatrix*uB[int(info.z+.5)]*vec4(position*${g.scale.toFixed(3)},1.); vec3 L=vec3(${L.x.toFixed(4)},${L.y.toFixed(4)},${L.z.toFixed(4)}); w.xyz-=L*(w.y/L.y); w.y=.004; vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: 'varying vec3 vW; void main(){ if(abs(vW.x)>3.5||vW.z>6.5) discard; gl_FragColor=vec4(.0045,.0055,.009,1.); }', transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.MinEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor }), sh = new THREE.Mesh(g, sm); sh.frustumCulled = false; sh.renderOrder = -3; o.add(sh)
  }

  // the hunch: points that swirl in the core, or gather into a shape above the hand
  const uShape = { value: 0 }, uGather = { value: holo ? 1 : 0 }, uSpin = { value: 0 }, uSparkC = { value: C(spark) }, uBoost = { value: 1 }, uSize = { value: holo ? .17 : .034 }
  const pg = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); pg.index = q.index; pg.setAttribute('position', q.attributes.position); pg.setAttribute('uv', q.attributes.uv); const n = holo ? points : 240
  const r = rand(11); pg.setAttribute('seed', new THREE.InstancedBufferAttribute(Float32Array.from({ length: n * 4 }, r), 4)); pg.setAttribute('sA', new THREE.InstancedBufferAttribute(SHAPES[0].slice(0, n * 3), 3)); pg.setAttribute('sB', new THREE.InstancedBufferAttribute(SHAPES[1].slice(0, n * 3), 3)); pg.instanceCount = n
  const dots = new THREE.Mesh(pg, mat(A, /* glsl */`attribute vec4 seed; attribute vec3 sA,sB; uniform float uTime,uShape,uGather,uSpin,uSize; varying vec2 vUv; varying float vK;
    void main(){ vUv=uv; float t=uTime*(.35+seed.w*.5), a=seed.x*6.2832+t, b=(seed.y-.5)*3.1416; float R=(.25+.7*pow(seed.z,2.2)+.10*sin(uTime*1.7+seed.x*30.)); vec3 orb=vec3(cos(a)*cos(b),sin(b)*.9+.12*sin(a*2.+uTime),sin(a)*cos(b))*R;
      float m=smoothstep(seed.w*.35,.65+seed.w*.35,uShape); vec3 s=mix(sA,sB,m); s+=normalize(seed.xyz-.5)*sin(m*3.1416)*.45; float cs=cos(uSpin),sn=sin(uSpin); s.xz=mat2(cs,-sn,sn,cs)*s.xz; s+=.012*sin(uTime*2.+seed.xyz*40.);
      float ga=smoothstep(seed.z*.4,.6+seed.z*.4,uGather); vec3 p=mix(orb,s,ga)*uSize; vec4 v=viewMatrix*modelMatrix*vec4(p,1.); vK=mix(.35+.65*seed.w,.75+.25*sin(uTime*9.+seed.x*60.),ga); float size=uSize*mix(.05,.021,ga)*(.6+.8*seed.w); v.xy+=position.xy*size*2.2; gl_Position=projectionMatrix*v; }`,
    /* glsl */`varying vec2 vUv; varying float vK; uniform vec3 uSparkC; uniform float uBoost,uGather; void main(){ vec2 p=vUv*2.-1.; float d=dot(p,p); float a=exp(-d*5.)+smoothstep(.2,.05,d)*.6; if(a<.02) discard; gl_FragColor=vec4(mix(uSparkC,vec3(1.,.93,.82),smoothstep(.10,.0,d)*mix(.7,.5,uGather))*a*vK*uBoost,1.); }`,
    { uShape, uGather, uSpin, uSparkC, uBoost, uSize }, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }))
  dots.renderOrder = 10; dots.frustumCulled = false; o.add(dots)

  // engine flames: two on the back, one under each foot
  const fg = new THREE.CylinderGeometry(1, .12, 1, 20, 8, true).translate(0, -.5, 0), jets = [[1, .06, 1.232, -.14, .028, 1], [1, -.06, 1.232, -.14, .028, 1], [15, .11, 0, -.012, .025, .8], [18, -.11, 0, -.012, .025, .8]], fl = new THREE.InstancedBufferGeometry(); fl.index = fg.index; fl.setAttribute('position', fg.attributes.position); fl.setAttribute('uv', fg.attributes.uv)
  fl.setAttribute('at', new THREE.InstancedBufferAttribute(new Float32Array(jets.flatMap(j => j.slice(1, 4))), 3)); fl.setAttribute('jet', new THREE.InstancedBufferAttribute(new Float32Array(jets.flatMap(j => [j[0], j[4], j[5]])), 3)); fl.instanceCount = 4
  const uThrust = { value: 0 }, flame = new THREE.Mesh(fl, mat(A, /* glsl */`attribute vec3 at,jet; uniform mat4 uB[19]; uniform float uThrust,uTime; varying vec3 vW,vN; varying float vT; void main(){ vT=-position.y; float len=(.22+.50*uThrust)*jet.z*(jet.x<2.?.6:1.)*(1.+.10*sin(uTime*47.+jet.x*3.+at.x*90.)+.06*sin(uTime*83.)); vec3 p=vec3(position.x*jet.y*(1.+vT*.5),position.y*len,position.z*jet.y*(1.+vT*.5))+at; mat4 m=modelMatrix*uB[int(jet.x+.5)]; vec4 w=m*vec4(p,1.); vW=w.xyz; vN=mat3(m)*vec3(position.x,0.,position.z); gl_Position=projectionMatrix*viewMatrix*w; }`,
    /* glsl */`varying vec3 vW,vN; varying float vT; uniform float uThrust; uniform vec3 uHot; void main(){ if(vW.y<uClip) discard; float nv=abs(dot(normalize(vN),normalize(cameraPosition-vW))); float a=pow(clamp(nv,0.,1.),1.8)*pow(max(1.-vT,0.),1.7)*smoothstep(0.,.05,uThrust); float dia=.75+.25*sin(vT*34.-uTime*30.); vec3 c=mix(vec3(1.,.86,.70),uHot,smoothstep(.0,.42,vT)); gl_FragColor=vec4(c*a*2.4*dia,1.); }`, { uB, uThrust, uHot: u.uHot }, { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }))
  flame.frustumCulled = false; flame.renderOrder = 6; o.add(flame)

  const now = Array.from({ length: 19 }, () => new THREE.Quaternion()), tq = new THREE.Quaternion(), M = new THREE.Matrix4(), t = V3(), one = V3(1, 1, 1), e = new THREE.Euler(); let from = 0
  Object.assign(o, { body, u, uThrust, focus: V3(), portal: V3(), hand: V3(), portalAt: CORE, dotsAt: CORE,
    hunch: { gather: uGather, spin: uSpin, boost: uBoost, size: uSize, show(k) { const i = Math.max(0, Math.min(SHAPES.length - 1.0001, k)), a = Math.floor(i); if (a !== from) { from = a; pg.attributes.sA.array.set(SHAPES[a].subarray(0, n * 3)); pg.attributes.sB.array.set(SHAPES[a + 1].subarray(0, n * 3)); pg.attributes.sA.needsUpdate = pg.attributes.sB.needsUpdate = true } uShape.value = i - a } },
    point(joint, v, out) { return o.localToWorld(out.copy(v).applyMatrix4(bones[joint])) },
    /* mix two poses; `more` adds a turn to single joints, in degrees */
    pose(a, b = a, k = 0, more = {}, time = 0) {
      for (let i = 0; i < 19; i++) now[i].slerpQuaternions(POSES[a][i], POSES[b][i], k)
      if (!calm) { const s = Math.sin(time * 1.1); now[1].multiply(tq.setFromEuler(e.set(s * .008, 0, 0))); for (const j of [3, 8]) now[j].multiply(tq.setFromEuler(e.set(0, 0, s * .012 * (j > 5 ? -1 : 1)))) }
      for (const [j, [x, y, z]] of Object.entries(more)) now[J[j]].multiply(tq.setFromEuler(e.set(x * D, y * D, z * D, 'YXZ')))
      for (let i = 0; i < 19; i++) { const p = P[i]; bones[i].compose(p, now[i], one).multiply(M.makeTranslation(-p.x, -p.y, -p.z)); if (UP[i] >= 0) bones[i].premultiply(bones[UP[i]]) }
      o.updateMatrixWorld(); o.point(J.head, HEAD, o.focus); if (o.free) o.portal.copy(o.free); else { o.point(J.chest, CORE, o.portal); dots.position.copy(CORE).applyMatrix4(bones[1]) }
      return o
    }, dots, bones })
  o.pose('stand'); return o
}
