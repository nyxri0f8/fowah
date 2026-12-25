# blender -b -P model.py -- <outdir> name name ...   models each object and renders shade / id / normal passes
import bpy,sys,math,os
from mathutils import Vector as V, Matrix
from math import pi,sin,cos
out,*names=sys.argv[sys.argv.index('--')+1:]
IDS={'cream':.1,'orange':.25,'pink':.4,'green':.55,'gold':.7,'dark':.85}
S=bpy.context.scene; C=bpy.context
def put(o,m,bev=0,seg=3,smooth=True):
    o['m']=m
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=.6
    if smooth and o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
        if bev==0: 
            e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=.7
        else: o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def mesh(v,f,m,bev=0,loc=(0,0,0),rot=(0,0,0)):
    d=bpy.data.meshes.new('m');d.from_pydata(v,[],f);d.validate();d.update();o=bpy.data.objects.new('o',d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    import bmesh;b=bmesh.new();b.from_mesh(d);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(d);b.free();return put(o,m,bev)
def box(sz,loc,m,bev=.03,rot=(0,0,0)):
    x,y,z=[s/2 for s in sz];v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    return mesh(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bev,loc,rot)
def prism(p,h,m,bev=.02,loc=(0,0,0),rot=(0,0,0)):
    n=len(p);v=[(x,y,-h/2) for x,y in p]+[(x,y,h/2) for x,y in p]
    return mesh(v,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,bev,loc,rot)
def cyl(r,h,loc,m,rot=(0,0,0),bev=.03,n=72): return prism([(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n)],h,m,bev,loc,rot)
def tor(R,r,loc,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=80,minor_segments=20,location=loc,rotation=rot);return put(C.object,m)
def ball(r,loc,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=64,ring_count=32,location=loc);o=C.object;o.scale=sc;return put(o,m)
def lathe(p,m,loc=(0,0,0),rot=(0,0,0),n=72):
    v=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for r,z in p for i in range(n)];f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(p)-1) for i in range(n)]
    return mesh(v,f,m,0,loc,rot)
def tube(pts,r,m,cyc=False):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True;s=c.splines.new('NURBS');s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts):q.co=(*p,1)
    s.use_endpoint_u=True;s.order_u=4;s.resolution_u=10;s.use_cyclic_u=cyc;o=bpy.data.objects.new('t',c);S.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.convert(target='MESH');return put(C.object,m)
def rod(a,b,r,m,bev=.02):
    a,b=V(a),V(b);o=cyl(r,(b-a).length,(a+b)/2,m,bev=bev);o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y');return o
def beam(a,b,w,d,m,bev=.05):
    a,b=V(a),V(b);o=box((w,d,(b-a).length),(a+b)/2,m,bev);o.rotation_euler=(0,math.atan2(b.x-a.x,b.z-a.z),0);return o
def cut(o,*cs):
    for c in cs:
        b=o.modifiers.new('x','BOOLEAN');b.object=c;b.operation='DIFFERENCE';b.solver='EXACT';o.modifiers.move(len(o.modifiers)-1,0);c['m']='';c.hide_render=True
    return o
F=(pi/2,0,0)
def compass():
    cyl(1.12,.34,(0,0,0),'orange',bev=.1);tor(1.0,.09,(0,0,.19),'gold');cyl(.92,.06,(0,0,.17),'cream',bev=.01)
    for i in range(24):
        a=i*pi/12;L=.17 if i%6==0 else .08;box((.055 if i%6==0 else .025,L,.03),((.85-L/2)*sin(a),(.85-L/2)*cos(a),.21),'dark',0,(0,0,-a))
    tor(.55,.012,(0,0,.205),'dark')
    a=-.6;prism([(-.13,0),(.13,0),(0,.68)],.05,'orange',.01,(0,0,.27),(0,0,a));prism([(-.13,0),(0,-.68),(.13,0)],.05,'green',.01,(0,0,.27),(0,0,a));cyl(.09,.1,(0,0,.3),'gold')
    box((.3,.26,.24),(0,1.2,0),'gold',.05);tor(.27,.065,(0,1.52,0),'cream');return(.35,-.75,1.25)
def floppy():
    def one(m,x,y,r,z):
        g=[prism([(-1,-1),(1,-1),(1,.84),(.84,1),(-1,1)],.13,m,.03),box((1.1,.68,.15),(-.05,.68,.01),'cream',.02),box((.26,.46,.17),(.22,.69,.015),'dark',.01),box((1.56,1.02,.15),(0,-.44,.005),'cream',.02)]
        g+=[box((1.2-.35*(i==2),.045,.02),(-.175*(i==2),-.2-.24*i,.09),'dark',0) for i in range(3)]+[box((1.56,.13,.156),(0,.0,.008),'orange' if m!='orange' else 'pink',.01)]
        M=Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')
        for o in g:C.view_layer.update();o.matrix_world=M@o.matrix_world
    one('pink',.42,.35,-.32,-.35);one('orange',-.12,-.1,.12,0);return(-.45,-.7,1.5)
def mobile():
    box((1.06,.5,2.3),(0,0,0),'orange',.13);box((.88,.06,.62),(0,-.25,.56),'dark',.03);box((.72,.08,.44),(0,-.25,.56),'green',.02)
    for i in range(3):box((.4-.12*i,.03,.045),(-.13-.06*i,-.3,.68-.12*i),'cream',0)
    for r in range(4):
        for c in range(3):box((.2,.14,.15),(-.29+.29*c,-.25,.0-.235*r),'cream' if r else ['pink','gold','cream'][c],.045)
    for i in range(3):box((.34,.04,.035),(0,-.25,1.03-.07*i),'dark',.01)
    cyl(.13,.24,(.36,.06,1.22),'dark',bev=.03);cyl(.085,.95,(.36,.06,1.75),'cream',bev=.03);ball(.12,(.36,.06,2.24),'orange')
    box((.05,.18,.4),(-.55,0,.5),'cream',.02);return(-.75,-1.5,.4)
def arm():
    cyl(.95,.22,(0,0,.11),'dark',bev=.05);cyl(.72,.42,(0,0,.4),'orange',bev=.07)
    for i in range(8):a=i*pi/4+.2;cyl(.06,.1,(.83*cos(a),.83*sin(a),.24),'cream',bev=.01,n=6)
    s,e,w=(0,0,.95),(-.75,0,2.35),(1.0,0,3.0)
    box((.5,.7,.6),(0,0,.75),'orange',.08);beam(s,e,.42,.4,'cream');beam(e,w,.34,.34,'orange')
    for p,r in((s,.42),(e,.36),(w,.25)):cyl(r,.72,p,'gold',F,.05);cyl(r*.5,.84,p,'dark',F,.03);cyl(r*.2,.9,p,'cream',F,.01,6)
    tube([(.2,-.42,.7),(-.5,-.55,1.2),(-1.15,-.5,2.0),(-.9,-.45,2.75),(-.1,-.38,2.9),(.45,-.3,2.9)],.055,'pink')
    rod((1.0,0,2.95),(1.0,0,2.45),.15,'dark');box((.78,.36,.16),(1.0,0,2.38),'cream',.04)
    for k in(-1,1):box((.13,.3,.5),(1+.3*k,0,2.1),'orange',.03);box((.12,.3,.16),(1+.24*k,0,1.86),'dark',.02)
    box((.42,.42,.42),(1.0,0,1.72),'pink',.05,(0,0,.0));return(-.35,-1.6,.42)
def plug():
    R=(0,pi/2,0)
    lathe([(0,-.9),(.2,-.9),(.24,-.85),(.26,-.5),(.5,-.3),(.58,-.2),(.58,.3),(.54,.36),(0,.36)],'orange',(-.75,0,0),R);cyl(.62,.12,(-.42,0,0),'cream',R)
    for k in(-1,1):box((.5,.09,.17),(-.08,0,.24*k),'gold',.03)
    for i in range(4):tor(.25,.035,(-1.55+.09*i,0,0),'dark',R)
    lathe([(0,-.4),(.56,-.4),(.62,-.34),(.62,.2),(.5,.34),(.26,.5),(.24,.85),(.2,.9),(0,.9)],'pink',(1.25,0,0),R);cyl(.66,.12,(.88,0,0),'cream',R);cyl(.5,.05,(.81,0,0),'dark',R,.0)
    for i in range(4):tor(.25,.035,(1.8+.09*i,0,0),'dark',R)
    tube([(-1.6,0,0),(-2.1,0,0),(-2.6,0,.15),(-2.7,0,.95),(-1.9,0,1.25),(-1.3,0,1.0),(-1.2,.2,.75),(-1.8,.35,.7),(-2.2,.35,1.3),(-1.7,.3,1.9),(-.6,.2,1.75)],.13,'cream')
    tube([(2.1,0,0),(2.6,0,0),(3.1,0,-.15),(3.2,0,-.95),(2.4,0,-1.25),(1.8,0,-1.0),(1.7,.2,-.75),(2.3,.35,-.7),(2.7,.35,-1.3),(2.2,.3,-1.9),(1.1,.2,-1.75)],.13,'cream')
    return(-.8,-1.5,.65)
def wrench():
    def tilt(os,a,z):
        C.view_layer.update();M=Matrix.Translation((0,0,z))@Matrix.Rotation(a,4,'Z')
        for o in os:o.matrix_world=M@o.matrix_world
    h=prism([(-.2,-1.3),(.2,-1.3),(.26,1.2),(-.26,1.2)],.2,'orange',.05);top=cyl(.58,.26,(0,1.55,0),'orange',bev=.05);s=box((.5,1,.8),(.1,1.98,0),'dark',0,(0,0,-.25));cut(top,s)
    bot=cyl(.48,.26,(0,-1.5,0),'orange',bev=.05);hx=cyl(.27,1,(0,-1.5,0),'dark',bev=0,n=6);cut(bot,hx);g=box((.2,1.5,.23),(0,0,0),'gold',.04)
    tilt([h,top,s,bot,hx,g],-.72,.35)
    sh=cyl(.09,1.7,(0,1.1,0),'cream',F,.01);tip=box((.24,.3,.07),(0,1.98,0),'cream',.02);hd=lathe([(0,-1.75),(.2,-1.72),(.29,-1.55),(.3,-1.2),(.24,-.9),(.3,-.6),(.3,-.1),(.2,.12),(.12,.25),(0,.25)],'pink',(0,0,0),(-pi/2,0,0));band=cyl(.315,.14,(0,-.45,0),'dark',F,.02)
    tilt([sh,tip,hd,band],.72,-.25)
    n=cyl(.44,.3,(0,1.75,.1),'green',bev=.05,n=6);k=cyl(.23,1,(0,1.75,.1),'dark',bev=0);cut(n,k);return(-.35,-.8,1.6)
def rocket():
    lathe([(0,-1.2),(.42,-1.2),(.56,-.7),(.62,-.1),(.6,.5),(.5,1.0)],'cream');lathe([(.51,.98),(.53,1.02),(.4,1.42),(.2,1.8),(.06,2.02),(0,2.05)],'orange');lathe([(.47,-1.22),(.52,-1.0),(.545,-.8),(.56,-.8),(.58,-.72),(.55,-.72)],'orange')
    tor(.535,.045,(0,0,.98),'gold');tor(.58,.04,(0,0,-.72),'gold')
    for i in range(3):
        a=-pi/2+.62+i*2*pi/3;prism([(.42,-.1),(.62,-.15),(1.12,-.85),(1.12,-1.5),(.88,-1.3),(.45,-1.1)],.12,'pink',.03,(0,0,0),(pi/2,0,a))
    cyl(.34,.1,(0,-.6,.42),'gold',F);cyl(.25,.14,(0,-.6,.42),'dark',F);cyl(.2,.15,(0,-.6,.42),'green',F)
    lathe([(0,-1.2),(.28,-1.2),(.4,-1.5),(.33,-1.5),(0,-1.4)],'dark');lathe([(0,-1.5),(.3,-1.5),(.36,-1.75),(.24,-2.1),(.1,-2.45),(0,-2.6)],'orange');lathe([(0,-1.5),(.2,-1.52),(.38,-1.6),(.2,-1.6)],'gold');return(0,-1,.12)
def target(arrow=False):
    t=(0,0,0)
    if not arrow:
        for i,(r,m) in enumerate([(1.5,'cream'),(1.18,'orange'),(.86,'cream'),(.54,'pink'),(.24,'dark')]):cyl(r,.24+.05*i,(0,0,0),m,F,.02,96)
        tor(1.5,.07,(0,-.08,0),'gold',F)
        for k in(-1,1):beam((.45*k,.2,-1.1),(1.15*k,.2,-2.15),.2,.2,'orange',.04);
        beam((0,.5,-.6),(0,1.0,-2.1),.18,.18,'orange',.04);box((1.9,.16,.16),(0,.2,-1.68),'cream',.03)
    else:
        d=V((1.0,-1.15,.62)).normalized();p=V((0,-.2,0));rod(p,p+d*2.7,.055,'cream',.0);
        for i in range(4):
            q=d.to_track_quat('Z','Y');o=prism([(.04,2.0),(.36,2.25),(.36,2.85),(.04,2.6)],.04,'green' if i%2 else 'pink',.01);o.rotation_mode='QUATERNION';o.rotation_quaternion=q@Matrix.Rotation(i*pi/2+.5,3,'Z').to_quaternion()@Matrix.Rotation(pi/2,3,'X').to_quaternion();o.location=p
        rod(p+d*2.6,p+d*2.78,.075,'dark')
    return(-.35,-1.5,.35)
def chip():
    box((2,2,.3),(0,0,0),'green',.05);box((1.35,1.35,.12),(0,0,.18),'orange',.04);box((.95,.95,.08),(0,0,.25),'cream',.03);cyl(.07,.06,(-.8,.8,.16),'gold')
    for i in range(6):
        t=-.75+.3*i
        for r in range(4):
            a=r*pi/2;c,s=cos(a),sin(a)
            for (x,z,sz) in((1.12,0,(.3,.13,.06)),(1.27,-.14,(.07,.13,.32)),(1.38,-.28,(.26,.13,.06))):box(sz,(x*c-t*s,x*s+t*c,z),'gold',.012,(0,0,a))
    box((.5,.07,.03),(0,.2,.3),'dark',0);box((.5,.07,.03),(0,0,.3),'dark',0);box((.3,.07,.03),(-.1,-.2,.3),'dark',0);return(-.55,-1,1.05)
def server():
    box((1.9,1.4,.14),(0,0,-1.5),'dark',.03);box((1.9,1.4,.14),(0,0,1.5),'dark',.03);box((1.7,1.25,2.9),(0,.06,0),'dark',.02)
    for i,m in enumerate(['orange','cream','pink','orange']):
        z=1.02-.68*i;box((1.84,1.36,.58),(0,0,z),m,.05)
        for k in range(6):box((.055,.05,.34),(-.05+.13*k,-.68,z),'dark',.01)
        for k,q in enumerate(['green','gold']):cyl(.075,.08,(-.68+.22*k,-.69,z+.1),q,F,.01)
        box((.36,.05,.06),(-.57,-.68,z-.12),'dark',.01);tube([(.79,-.66,z-.17),(.79,-.84,z-.17),(.79,-.84,z),(.79,-.84,z+.17),(.79,-.66,z+.17)],.035,'gold')
    for x in(-.7,.7):box((.3,.3,.16),(x,-.35,-1.64),'dark',.03)
    return(-.9,-1.5,.5)
def satellite():
    box((.8,.8,1.15),(0,0,0),'gold',.05);box((.84,.84,.14),(0,0,.3),'orange',.02);box((.84,.84,.14),(0,0,-.3),'orange',.02)
    for k in(-1,1):
        rod((.4*k,0,0),(.75*k,0,0),.06,'dark');box((1.9,.07,1.0),(1.7*k,0,0),'cream',.02)
        for a in range(4):
            for b in range(2):box((.4,.1,.4),(k*(.99+.473*a),0,-.23+.46*b),'green',.01)
    lathe([(.0,.0),(.3,.04),(.6,.18),(.8,.4),(.84,.4),(.64,.12),(.3,-.04),(0,-.06)],'cream',(0,-.1,.85),(.75,0,0));rod((0,0,.5),(0,-.06,.86),.09,'dark')
    q=V((0,-.1,.85));d=V((0,-sin(.75),cos(.75)));rod(q,q+d*.62,.03,'dark');ball(.09,q+d*.66,'pink');rod((0,0,-.55),(0,0,-.95),.04,'dark');ball(.1,(0,0,-1),'pink');return(-.6,-1.4,.5)
def envelope():
    box((2.6,.16,1.7),(0,0,0),'cream',.05);prism([(-1.24,.8),(1.24,.8),(.1,-.18),(-.1,-.18)],.06,'orange',.02,(0,-.1,0),F)
    for k in(-1,1):rod((1.2*k,-.09,-.76),(.32*k,-.09,.0),.018,'dark',0)
    cyl(.27,.1,(0,-.16,-.08),'pink',F,.04);tor(.17,.02,(0,-.215,-.08),'dark',F);box((2.0,.06,1.5),(0,-.02,.62),'gold',.02)
    for i in range(2):box((1.4-.5*i,.02,.05),(-.05-.25*i,-.055,1.2-.17*i),'dark',0)
    return(-.5,-1.5,.35)
def arrow():return target(True)
ALL=dict(compass=compass,floppy=floppy,mobile=mobile,arm=arm,plug=plug,wrench=wrench,rocket=rocket,target=target,arrow=arrow,chip=chip,server=server,satellite=satellite,envelope=envelope)
def mat(name,build):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');s=build(t);t.links.new(s,o.inputs[0]);return m
def emit(t,col=None,sock=None):
    e=t.nodes.new('ShaderNodeEmission')
    if sock:t.links.new(sock,e.inputs[0])
    else:e.inputs[0].default_value=(*col,1)
    return e.outputs[0]
def clay(t):
    d=t.nodes.new('ShaderNodeBsdfPrincipled');d.inputs['Base Color'].default_value=(.8,.8,.8,1);d.inputs['Roughness'].default_value=.38;return d.outputs[0]
def nrm(t):
    g=t.nodes.new('ShaderNodeNewGeometry');x=t.nodes.new('ShaderNodeVectorTransform');x.vector_type='NORMAL';x.convert_from='WORLD';x.convert_to='CAMERA';t.links.new(g.outputs['Normal'],x.inputs[0])
    a=t.nodes.new('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=(.5,.5,.5);a.inputs[2].default_value=(.5,.5,.5);t.links.new(x.outputs[0],a.inputs[0]);return emit(t,sock=a.outputs[0])
def frame(d,obs,res):
    C.view_layer.update();dg=C.evaluated_depsgraph_get();P=[]
    for o in obs:
        e=o.evaluated_get(dg);P+=[e.matrix_world@v.co for v in e.data.vertices]
    d=V(d).normalized();q=d.to_track_quat('Z','Y');R=q.to_matrix().transposed();L=[R@p for p in P];lo=[min(p[i] for p in L) for i in range(3)];hi=[max(p[i] for p in L) for i in range(3)]
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam;cam.data.type='ORTHO';cam.rotation_mode='QUATERNION';cam.rotation_quaternion=q
    cam.data.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.06;cam.location=q@V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]+5));cam.data.clip_end=100
    return q
for nm in names:
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=bpy.context
    S.render.engine='CYCLES';S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=5;S.render.resolution_x=S.render.resolution_y=1500;S.render.film_transparent=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
    d=ALL[nm]();obs=[o for o in S.objects if o.type=='MESH' and o.get('m')]
    fr=obs
    if nm in('target','arrow'):   # same camera for both layers
        ALL['arrow' if nm=='target' else 'target']();fr=[o for o in S.objects if o.type=='MESH' and o.get('m')]
        for o in fr:
            if o not in obs:o.hide_render=True
    q=frame(d,fr,1500)
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.22,.22,.22,1)
    for dr,e,a in(((-1,1.15,1.1),3.4,.12),((1.4,-.2,.5),.5,.5)):
        l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=a;o=bpy.data.objects.new('s',l);S.collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=q@V(dr).to_track_quat('Z','Y')
    def go(tag,samples,assign,view):
        for i,o in enumerate(obs):o.data.materials.clear();o.data.materials.append(assign(i,o))
        S.view_settings.view_transform=view;S.cycles.samples=samples;S.cycles.use_denoising=samples>8;S.render.filepath=os.path.join(out,f'{nm}-{tag}.png');bpy.ops.render.render(write_still=True)
    c=mat('clay',clay);n=mat('n',nrm)
    go('shade',40,lambda i,o:c,'Standard')
    go('norm',2,lambda i,o:n,'Raw')
    go('id',1,lambda i,o:mat('i',lambda t:emit(t,(IDS[o['m']],((i*37)%97)/97,((i*61)%89)/89))),'Raw')
    print('DONE',nm,flush=True)
