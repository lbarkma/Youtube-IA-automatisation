"""Textes de miniature dans une autre langue, même style que les originales (blanc penché, contour noir, halo de couleur, flèches).

Exemple (« PEUR » en anglais, à partir de l'image sans mots) :
    im = Image.open("assets/miniatures/peur_sans_mots.jpg").convert("RGB")
    halo(im, texte("HELLO?", 372, 61, 450, 90, 4), VERT)       # centre x, y, largeur et hauteur maximum, angle
    halo(im, fleche((470, 100), (490, 125), (476, 172), 10, 24), VERT, 5, 6)
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import math
from pathlib import Path
F=Path(__file__).resolve().parents[2]/'assets/polices/Bangers-Regular.ttf'; K=3
W,H=1280,720
def halo(base, masque, coul, contour=7, glow=13, blanc=(255,255,255)):
    """masque L taille K*W ; contour noir puis halo de couleur, forme blanche."""
    m=masque
    def gros(r):
        x=m.filter(ImageFilter.GaussianBlur(r*K*0.5)); return x.point(lambda v:255 if v>6 else 0).filter(ImageFilter.GaussianBlur(K*0.6))
    n=gros(contour); g=gros(contour+glow); d=g.filter(ImageFilter.GaussianBlur(7*K))
    r=lambda x:x.resize((W,H),Image.LANCZOS)
    base.paste(Image.new('RGB',(W,H),coul),(0,0),r(d)); base.paste(Image.new('RGB',(W,H),coul),(0,0),r(g))
    base.paste(Image.new('RGB',(W,H),(8,8,10)),(0,0),r(n)); base.paste(Image.new('RGB',(W,H),blanc),(0,0),r(m))
def texte(t, cx, cy, large, haut, angle, cis=0.10, gras=2.2):
    f=ImageFont.truetype(str(F),150*K); b=f.getbbox(t)
    g=int(gras*K*150/110)
    x=0; bb=[]
    im=Image.new('L',(b[2]-b[0]+30*K*len(t)+80,b[3]-b[1]+80),0); d=ImageDraw.Draw(im)
    for c in t:
        d.text((x-b[0]+40,40-b[1]),c,font=f,fill=255,stroke_width=g,stroke_fill=255); x+=f.getlength(c)+(12*K if c!=' ' else -4*K)
    im=im.crop(im.getbbox())
    e=min(large*K/im.width,haut*K/im.height); sx=min(large*K/im.width,e*1.12)
    im=im.resize((int(im.width*sx),int(im.height*e)),Image.LANCZOS)
    p=int(im.height*cis); q=Image.new('L',(im.width+2*p,im.height),0); q.paste(im,(p,0))
    q=q.transform(q.size,Image.AFFINE,(1,cis,-p*0.5,0,1,0),Image.BICUBIC).rotate(angle,expand=True,resample=Image.BICUBIC)
    m=Image.new('L',(W*K,H*K),0); m.paste(q,(int(cx*K-q.width/2),int(cy*K-q.height/2))); return m
def fleche(p0,p1,p2,ep=11,tete=26):
    m=Image.new('L',(W*K,H*K),0); d=ImageDraw.Draw(m); N=60; pts=[]
    for i in range(N+1):
        t=i/N; pts.append(tuple(((1-t)**2*a+2*t*(1-t)*b+t*t*c)*K for a,b,c in zip(p0,p1,p2)))
    for i,(x,y) in enumerate(pts[:-6]):
        r=ep*K*(0.35+0.4*i/N); d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    a=math.atan2(pts[-1][1]-pts[-12][1],pts[-1][0]-pts[-12][0]); x,y=pts[-1]
    d.polygon([(x,y)]+[(x+tete*K*math.cos(a+s*2.55),y+tete*K*math.sin(a+s*2.55)) for s in(1,-1)],fill=255); return m
def coins(im,L):
    k=im.resize((W*K,H*K),Image.LANCZOS); d=ImageDraw.Draw(k)
    for cx,cy,an,lo in L:
        a=math.radians(an); u=(math.cos(a),math.sin(a)); v=(-u[1],u[0])
        q=[(cx-u[0]*lo/2-v[0]*4,cy-u[1]*lo/2-v[1]*4),(cx+u[0]*lo/2-v[0]*10,cy+u[1]*lo/2-v[1]*10),(cx+u[0]*lo/2+v[0]*10,cy+u[1]*lo/2+v[1]*10),(cx-u[0]*lo/2+v[0]*4,cy-u[1]*lo/2+v[1]*4)]
        q=[(x*K,y*K) for x,y in q]; d.polygon(q,fill=(255,225,20)); d.line(q+q[:2],fill=(8,8,10),width=5*K,joint='curve')
    return k.resize((W,H),Image.LANCZOS)
VERT,ROUGE,VIOLET=(20,215,40),(235,15,25),(185,40,255)
