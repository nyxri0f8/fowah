# python ink.py <passes dir> <out dir> [names]   turns the Blender passes into engraved, limited-colour artwork
import sys,os,glob
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
P,O,*N=sys.argv[1:]
H=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
INK=H('4a0d05')
# highlight, base, shade colour (hatched), deep hatch
PAL={.1:('fff6e2','fbe2b0','ff6a26'),.25:('ffcf9c','ff5c1a','c2330a'),.4:('ffe6f0','ff9fc8','e2557f'),.55:('b5e2c6','2f9a74','0d5b45'),.7:('fff2c4','ffbe3d','f07a1c'),.85:('ff8a4a','5a1206','4a0d05')}
def one(n):
    L=lambda t:np.asarray(Image.open(f'{P}/{n}-{t}.png').convert('RGBA')).astype(float)/255
    s,m,i=L('shade'),L('norm'),L('id');al=s[...,3];h,w=al.shape;y,x=np.mgrid[0:h,0:w].astype(float)
    rng=np.random.default_rng(3);wob=lambda sg,a:(lambda g:g/np.abs(g).max()*a)(nd.gaussian_filter(rng.standard_normal((h,w)),sg))
    dx,dy=wob(14,2.6),wob(14,2.6)
    warp=lambda a,o=1:nd.map_coordinates(a,[y+dy,x+dx],order=o,mode='nearest')
    v=warp(nd.gaussian_filter(s[...,:3].mean(2)/np.maximum(al,.02),1.2));nz=[warp(m[...,k]) for k in range(3)]
    mask=warp(al);sol=al>.5;idr=np.where(sol,i[...,0],0);hue=nd.map_coordinates(idr,[y+dy,x+dx],order=0,mode='nearest')
    # lines: part borders, creases, outline
    key=np.round(i[...,:3]*255);e=np.zeros((h,w))
    for ax in(0,1):
        d=np.abs(np.diff(key,axis=ax,append=np.take(key,[-1],ax))).max(2)>6;e=np.maximum(e,d&sol)
        c=np.sqrt(sum(np.diff(m[...,k],axis=ax,append=np.take(m[...,k],[-1],ax))**2 for k in range(3)));e=np.maximum(e,(c>.13)&sol)
    fat=lambda b,r:np.clip(r+.5-nd.distance_transform_edt(b<.5),0,1)
    line=warp(fat(e,2.3));press=1+wob(40,.5);edge=nd.distance_transform_edt(sol);out=warp(np.clip((5.2*press)-edge,0,1)*sol)
    # tone 0 dark .. 1 light, per-drawing levels
    lo,hi=np.percentile(v[sol],[4,96]);t=np.clip((v-lo)/(hi-lo),0,1);t=np.clip(t+wob(3,.05)+wob(60,.06),0,1)
    bend=(nz[0]-.5)*46+(nz[1]-.5)*30
    ln=lambda ang,p,k=1:np.abs(((x*np.cos(ang)+y*np.sin(ang)+bend*k)/p)%1-.5)*2
    dots=lambda p:(lambda u,q:np.hypot(u-np.round(u),q-np.round(q))*2)((x+y)/p,(x-y)/p)
    aa=lambda c,g=6:np.clip(c*g+.5,0,1)
    A,B=ln(.95,11),ln(-.75,11,-1);D=dots(13)
    shade=np.maximum(aa(np.clip((.62-t)*2.1,0,1.05)-A),aa(np.clip((.30-t)*2.6,0,1)-B))      # hatch in the shade colour
    stip=aa(np.clip((.80-t)*1.5,0,.62)-D)*(t>.40)                                            # stipple through the mid tones
    deep=np.maximum(aa(np.clip((.22-t)*3.2,0,.9)-ln(.95,11)),0)                              # ink hatch in the shadows
    lite=np.maximum(aa(np.clip((t-.86)*7,0,1.2)-ln(.95,9)),aa(t-.955,20))                    # carved highlight
    img=np.zeros((h,w,3))
    for k,(a,b,c) in PAL.items():
        r=np.abs(hue-k)<.06;q=np.broadcast_to(H(b),(h,w,3)).copy()
        if k==.85:lay=((lite*.0+aa(np.clip((t-.45)*1.1,0,.55)-dots(11)),H(a)),)
        else:lay=((lite,H(a)),(np.maximum(shade,stip*(1 if k==.1 else .75)),H(c)),(deep,INK))
        for g,col in lay:q=q*(1-g[...,None])+col*g[...,None]
        img[r]=q[r]
    img[~np.isin(np.round(hue,1),[1])&(hue==0)]=INK
    g=np.maximum(line,out)[...,None];img=img*(1-g)+INK*g
    # worn ink specks
    sp=nd.gaussian_filter(rng.standard_normal((h,w)),1.3);sp=(sp>np.percentile(sp,99.72))&(line<.2)&(out<.2);img[sp]=img[sp]*.35+INK*.65
    a=np.clip((mask-.5)*3+.5,0,1);im=Image.fromarray(np.dstack([img,a*255]).round().clip(0,255).astype('uint8'))
    im=im.resize((900,900),Image.LANCZOS)
    if n not in('target','arrow'):
        b=im.getbbox();im=im.crop(b)
    im.save(f'{O}/{n}.webp',quality=86,method=5);return n,im.size,os.path.getsize(f'{O}/{n}.webp')//1024
if __name__=='__main__':
    N=N or sorted(os.path.basename(f)[:-9] for f in glob.glob(P+'/*-norm.png'));os.makedirs(O,exist_ok=True)
    with ProcessPoolExecutor(5) as ex:
        for r in ex.map(one,N):print(*r)
    W=Image.new('RGB',(5*460,3*460),'#0b4a3b')
    for k,n in enumerate(N):
        a=Image.open(f'{O}/{n}.webp').convert('RGBA');a.thumbnail((420,420));W.paste(['#0b4a3b','#f7f1ea','#ff9fc8','#ff5c1a','#ffbe3d'][k%5],(k%5*460,k//5*460,k%5*460+460,k//5*460+460));W.paste(a,(k%5*460+(460-a.width)//2,k//5*460+(460-a.height)//2),a)
    W.save(P+'/_sheet.png')
