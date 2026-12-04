import math, numpy as np
from PIL import Image, ImageFilter
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=os.path.join(ROOT,"maquina")+os.sep
def load(n): return Image.open(D+n).convert('RGBA')
p1,p2,tapa=load('p1.webp'),load('p2.webp'),load('tapa.webp')
board=Image.open(D+'tablero.jpg').convert('RGB')

def mesh(th1,T1,T2,phi): return -(T1/T2)*th1+(1+T1/T2)*phi+180-180/T2

def compose(S, k, shift=(0,0), opaque=False):
    # fondo: nogal oscuro (recorte del tablero), con viñeta
    bw,bh=board.size; side=int(min(bw,bh*0.55)); bg=board.crop((bw//2-side//2, 260, bw//2+side//2, 260+side)).resize((S,S),Image.LANCZOS)
    v=np.asarray(bg).astype(np.float32); yy,xx=np.mgrid[0:S,0:S]; r=np.hypot(xx-S/2,yy-S*0.45)/(S*0.75)
    v*= (1-0.55*np.clip(r,0,1)**2)[...,None]*1.15; bg=Image.fromarray(np.clip(v,0,255).astype(np.uint8)).convert('RGBA')
    layer=Image.new('RGBA',(S,S),(0,0,0,0)); shadow=Image.new('RGBA',(S,S),(0,0,0,0))
    c1=(S*0.37+shift[0], S*0.39+shift[1]); beta=math.radians(35); dist=(98.7+77.5)*k
    c2=(c1[0]+dist*math.cos(beta), c1[1]+dist*math.sin(beta))
    phi=math.degrees(math.atan2(c2[0]-c1[0], -(c2[1]-c1[1])))
    th1=12.0; th2=mesh(th1,14,11,phi)
    for img,c,th,sc in ((p1,c1,th1,k),(p2,c2,th2,k)):
        im=img.resize((int(img.width*sc),int(img.height*sc)),Image.LANCZOS).rotate(-th,resample=Image.BICUBIC,expand=False)
        pos=(int(c[0]-im.width/2), int(c[1]-im.height/2))
        a=im.split()[3].filter(ImageFilter.GaussianBlur(S*0.012)); sh=Image.new('RGBA',im.size,(0,0,0,140)); sh.putalpha(a.point(lambda x:int(x*0.62)))
        shadow.alpha_composite(sh,(pos[0]+int(S*0.012),pos[1]+int(S*0.022)))
        layer.alpha_composite(im,pos)
        t=tapa.resize((int(tapa.width*sc*0.55),int(tapa.height*sc*0.55)),Image.LANCZOS)
        layer.alpha_composite(t,(int(c[0]-t.width/2),int(c[1]-t.height/2)))
    bg.alpha_composite(shadow); bg.alpha_composite(layer)
    return bg.convert('RGB') if opaque else bg

out=os.path.join(ROOT,'icons')+os.sep
compose(512,1.22).convert('RGB').save(out+'icon-512.png',optimize=True)
compose(512,1.22).resize((192,192),Image.LANCZOS).convert('RGB').save(out+'icon-192.png',optimize=True)
compose(512,1.22).resize((180,180),Image.LANCZOS).convert('RGB').save(out+'apple-touch-icon.png',optimize=True)
compose(512,0.98,shift=(22,26)).convert('RGB').save(out+'icon-maskable-512.png',optimize=True)   # contenido dentro de la zona segura
print('listo')
