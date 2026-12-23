# put each captured screen into a tablet: status bar, black bezel, aluminium edge, soft shadow
import glob,os,sys,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from concurrent.futures import ProcessPoolExecutor
F=lambda s:ImageFont.truetype('fonts/Inter.ttf' if os.path.exists('fonts/Inter.ttf') else '../film2/fonts/Inter.ttf',s)
def screen(n):
    im=Image.open(f'pad/{n}.png').convert('RGB');w,h=im.size;sb=44
    o=Image.new('RGB',(w,h+sb),im.getpixel((6,6)));o.paste(im,(0,sb));d=ImageDraw.Draw(o);f=F(24)
    try:f.set_variation_by_axes([14,600]) 
    except Exception: pass
    c=(235,240,238);d.text((36,9),'10:24',font=f,fill=c)
    x=w-40;d.rounded_rectangle((x-44,14,x,33),6,outline=c,width=2);d.rounded_rectangle((x-40,18,x-10,29),3,fill=c);d.rectangle((x+2,20,x+5,27),fill=c)
    cx,cy=x-74,32
    for r in(20,13,6): d.arc((cx-r,cy-r,cx+r,cy+r),225,315,fill=c,width=4)
    return o
def rr(sz,box,r,ss=3):
    m=Image.new('L',(sz[0]*ss,sz[1]*ss),0);ImageDraw.Draw(m).rounded_rectangle([v*ss for v in box],r*ss,fill=255);return m.resize(sz,1)
def bake(n):
    s=screen(n);s.save(f'pad/S_{n}.png') if n in('r_desk','f_acf','h_dcf') else 0
    w,h=s.size;B=52;E=9;M=70;W=w+2*(B+E+M);H=h+2*(B+E+M)
    o=Image.new('RGB',(W,H),'white')
    sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).rounded_rectangle((M+6,M+26,W-M-6,H-M+22),100,fill=130);sh=sh.filter(ImageFilter.GaussianBlur(24));o.paste((40,52,50),(0,0),sh)
    g=Image.linear_gradient('L').resize((W,H));al=Image.merge('RGB',[g.point(lambda v,k=k:int(222-v*.32)+k) for k in(0,2,3)])
    o.paste(al,(0,0),rr((W,H),(M,M,W-M,H-M),96))
    o.paste((11,13,14),(0,0),rr((W,H),(M+E,M+E,W-M-E,H-M-E),88))
    o.paste(s,(M+E+B,M+E+B),rr((w,h),(0,0,w-1,h-1),38))
    d=ImageDraw.Draw(o)
    a,b=(W//2,M+E+B//2) if w>h else (W//2,M+E+B//2)
    d.ellipse((a-9,b-9,a+9,b+9),fill=(24,28,34));d.ellipse((a-4,b-4,a+4,b+4),fill=(38,48,70))
    k=1560/W if w>h else 1080/W
    o.resize((round(W*k),round(H*k)),3).save(f'out/img/T_{n}.jpg',quality=91,subsampling=0)
    return n,((M+E+B)/W,(M+E+B+44)/H,w/2/ (W/2)/ (w/2),1/(H/2)),W/H
if __name__=='__main__':
    N=[os.path.basename(p)[:-4] for p in glob.glob('pad/*.png') if not os.path.basename(p).startswith(('S_','H_'))]
    import json
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(bake,N))
    json.dump({n:[*t,a] for n,t,a in r},open('pad/geo.json','w'));print(len(r))
