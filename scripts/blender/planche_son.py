"""Contrôle final d'une longue : une image au milieu de chaque réplique, avec son texte dessous. L'image dit-elle ce que dit la voix ?

    python planche_son.py video.mp4 repliques.json dossier      (repliques.json : écrit par 6_longue.py) → dossier/s0.jpg, s1.jpg…"""
import json,subprocess,sys,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
F,R,D=sys.argv[1:4]
d=json.load(open(R))
fo=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
def g(i):
    r=d[i];t=(r['debut']+r['fin'])/2
    b=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{t:.3f}','-i',F,'-frames:v','1','-vf','scale=384:216','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return Image.frombytes('RGB',(384,216),b)
with ThreadPoolExecutor(4) as p: ims=list(p.map(g,range(len(d))))
for s in range(0,len(d),40):
    P=Image.new('RGB',(384*5,266*8),'white');q=ImageDraw.Draw(P)
    for k,i in enumerate(range(s,min(s+40,len(d)))):
        x,y=k%5*384,k//5*266;P.paste(ims[i],(x,y));r=d[i]
        q.text((x+3,y+217),'\n'.join(textwrap.wrap(f"{r['debut']:.1f} {r['qui']}: {r['texte']}",54)[:3]),fill='black',font=fo)
    P.save(f'{D}/s{s//40}.jpg',quality=85)
