# Design by Diva
"""Render original stepped pixel landscapes on a 400-pixel drawing grid."""
from pathlib import Path
from math import sin, cos, tau, pi
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
N, D, M, L, P, W = "#202B40", "#485A79", "#9DBFD8", "#BDA9D9", "#F1D5E4", "#F8F5FA"
def font(family,size):
    return ImageFont.truetype(str(next((ROOT/"scripts/fonts"/family).glob("*.ttf"))),size)
def label(d,xy,title,size=12,color=W,family="pixelifysans"):
    d.text(xy,title,font=font(family,size),fill=color,anchor="lm")
def blend(a,b,t):
    a=bytes.fromhex(a[1:]); b=bytes.fromhex(b[1:])
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def cat(d,x,y,t):
    shadow="#DDD4EC"
    def poly(points,c):
        d.polygon([(x+a,y+b) for a,b in points],fill=c)
    d.line([(x+9,y-4),(x+16,y-4),(x+19,y-8),(x+18+round(sin(t)),y-13)],fill=shadow,width=4)
    y+=round(.7*sin(t))
    poly([(-7,0),(-5,-8),(-6,-12),(-4,-19),(0,-15),(4,-19),(5,-11),(4,-8),(8,-7),(12,-3),(12,0)],W)
    poly([(-4,-16),(-4,-14),(-2,-14)],P)
    poly([(2,-15),(3,-17),(3,-14)],P)
    d.line((x-6,y-10,x-4,y-10),fill=D if cos(t)<.94 else M)
    d.point((x-3,y-10),fill=M)
    d.line((x+2,y-1,x+9,y-1),fill=shadow,width=2)
def fish(d,x,y,t):
    d.polygon([(x-7,y),(x-3,y-3),(x+2,y-3),(x+6,y),(x+2,y+3),(x-2,y+2)],fill=M)
    d.polygon([(x+5,y),(x+10,y-3+round(sin(t))),(x+9,y+3)],fill=L)
    d.line((x-3,y-2,x+1,y-2),fill=P)
    d.point((x-4,y),fill=N)
    for i in range(3):d.point((x+14+i*4,y+round(2*sin(i+t))),fill=M)
def coral(d,x,y,length,depth,seed,ink):
    r=random.Random(seed)
    def limb(x,y,n,direction,level):
        end=(x+round(n*sin(direction)),y-round(n*cos(direction)))
        d.line([(x,y),end],fill=ink,width=max(1,level))
        if level>1:
            for sign in [-1,1]:limb(*end,n*r.uniform(.59,.8),direction+sign*r.uniform(.23,.68),level-1)
    limb(x,y,length,0,depth)
def scene(name,t):
    h=134 if name in ("banner","aquarium") else 96
    im=Image.new("RGB",(400,h),N); d=ImageDraw.Draw(im); r=random.Random(23)
    if name=="banner":
        for y in range(72):d.line((0,y,400,y),fill=blend(D,P,(y//3*3)/72))
        d.ellipse((282,16,311,45),fill=P)
        for i in range(28):
            x=(r.randrange(400)+round(3*sin(t)))%400;y=r.randrange(6,58)
            d.line((x,y,x+r.randrange(3,26),y),fill=blend(L,P,.45),width=r.randrange(1,3))
        for base,ink,amp in [(65,"#777F9D",9),(72,D,7),(78,"#35445D",6)]:
            points=[(x,base-round(amp*(.6*sin(x/19+base)+.4*cos(x/8)))) for x in range(0,402,2)]
            d.polygon([(0,83),*points,(400,83)],fill=ink)
        for y in range(80,134):d.line((0,y,399,y),fill=blend("#687A98",N,min(1,(y-80)/37)))
        for i in range(240):
            x=r.randrange(400); y=r.randrange(81,134); dx=round(3*sin(t+i))
            ink=r.choice([M,L,P]) if abs(x-296)<(y-65)/2 else r.choice([D,"#60738E"])
            d.line((x+dx,y,x+dx+r.randrange(2,12),y),fill=ink)
        y=92+round(sin(t))
        d.polygon([(282,y),(342,y-3),(332,y+5),(292,y+6)],fill=N)
        d.line((285,y,340,y-3),fill="#BD97A3",width=2)
        d.line((311,y-2,310,y-51),fill=N,width=2)
        d.polygon([(308,y-48),(305,y-19),(287,y-6),(308,y-7)],fill=P)
        d.polygon([(313,y-44),(334,y-9),(314,y-9)],fill="#DDD4EC")
        cat(d,330,y-3,t);fish(d,350+round(5*sin(t)),y+13,t)
        label(d,(28,38),"adiva",53,N)
    elif name=="aquarium":
        for y in range(h):d.line((0,y,399,y),fill=blend(D,N,min(1,y/85)))
        for x in [45,115,265,335]:
            d.polygon([(x,0),(x+11,0),(x-33,85),(x-44,85)],fill="#394A64")
        for layer,ink in [(0,"#334660"),(1,"#61748C"),(2,L)]:
            for i in range(11-layer*3):
                x=r.randrange(400);coral(d,x,121+layer*4,r.randrange(6,15),4,x,ink)
        for x,y in [(90,51),(124,36),(302,75)]:
            y+=round(3*sin(t+x)); d.pieslice((x-8,y-8,x+8,y+8),180,360,fill=L)
            for j in range(4):d.line([(x-5+j*3,y),(x-5+j*3,y+5),(x-5+j*3+round(2*sin(t+j)),y+9)],fill=M)
        fish(d,202+round(24*cos(t)),68+round(4*sin(t)),t)
        for i in range(50):
            x=r.randrange(400);y=(r.randrange(134)-round(t/tau*134))%134
            d.point((x,y),fill=M)
        for x in range(0,415,9):d.ellipse((x-15,120+r.randrange(9),x+13,147),fill=N)
    else:
        for i in range(220):d.point((r.randrange(400),r.randrange(h)),fill=r.choice([D,M,L]))
        for i in range(12):
            x,y=r.randrange(400),r.randrange(h)
            d.point((x,y),fill=blend(D,P,(1+sin(t+i))/2))
        for k,(codes,accent) in enumerate([(TOOLKIT,L),(EXPLORE,M),(RADAR,P)]):
            left=[7,175,314][k];cols=[5,4,2][k]
            pos=[(left+(j%cols)*31,24+(j//cols)*23) for j in range(len(codes))]
            d.line(pos,fill=D)
            for j,(x,y) in enumerate(pos):
                d.rectangle((x,y-6,x+22,y+7),fill=N,outline=accent)
                label(d,(x+2,y),codes[j],9,accent)
            label(d,(left,9),["Toolkit","Exploring","Radar"][k],11,accent)
        cat(d,367,85,t)
    return im
TOOLKIT="HT CS Bs Tw Nx Ph La Fi Ca Kt AS SP My C++ VS".split()
EXPLORE="Py Pd Np Mp Co SQ Sl JS Re Ja Gi GH".split()
RADAR=["BI","Tb"]
def export(name,seconds):
    frames=[scene(name,tau*i/32).resize((1200,402 if name in ("banner","aquarium") else 288),Image.Resampling.NEAREST) for i in range(32)]
    if name in ("banner","aquarium"):frames=[f.crop((0,0,1200,400)) for f in frames]
    frames[0].save(ASSETS/(name+".png"))
    frames[0].save(ASSETS/(name+".gif"),save_all=True,append_images=frames[1:],duration=round(seconds*1000/32),loop=0,optimize=True,disposal=1)
def projects(name):
    im=Image.new("RGB",(240,180),N);d=ImageDraw.Draw(im)
    main,hi=("#74C69D","#B7E4C7") if name=="Grocerly" else ("#7E91B6","#EBC5D7")
    for i in range(180):d.line((0,i,239,i),fill=blend(N,main,i/280))
    for x in range(-140,340,20):d.line((x,180,x+90,97),fill=D)
    for y in [108,123,144,171]:d.line((0,y,240,y),fill=D)
    if name=="Grocerly":
        d.polygon([(54,78),(69,131),(132,140),(154,87)],fill=main,outline=hi,width=2)
        for x in [74,86,98,110,122]:d.line((x,91,x+4,125),fill=N,width=3)
        d.line([(67,81),(87,50),(108,54),(121,83)],fill=hi,width=4)
        d.polygon([(127,63),(144,40),(156,45),(139,79)],fill="#D8A594")
        d.rectangle((148,64,184,125),fill="#E7E6D8")
        for j,w in enumerate([23,17,26,12]):d.line((154,76+j*8,154+w,76+j*8),fill=D)
        for j,v in enumerate([5,11,18]):d.rectangle((154+j*7,118-v,158+j*7,118),fill=main)
    else:
        for x,y in [(63,69),(171,58),(183,97)]:
            d.line([(x,y),(x,81),(119,81),(119,103)],fill=M,width=2)
            d.ellipse((x-9,y-9,x+9,y+9),fill=hi,outline=P,width=2)
            d.line((x,y-4,x,y+4),fill=main,width=2)
        d.polygon([(80,98),(119,84),(157,98),(119,114)],fill=hi)
        d.polygon([(80,98),(119,114),(119,143),(80,126)],fill=main)
        d.polygon([(119,114),(157,98),(157,126),(119,143)],fill=D)
        d.line((103,99,125,92),fill=N,width=3)
    label(d,(12,15),name,18,W)
    label(d,(13,162),"Shopping & spending" if name=="Grocerly" else "Donation programs",12,W,"cormorantgaramond")
    im.resize((720,540),Image.Resampling.NEAREST).save(ASSETS/(name+".png"))
if __name__=="__main__":
    ASSETS.mkdir(exist_ok=True)
    for name,fn in [("kuva",cat),("kian",fish)]:
        im=Image.new("RGBA",(44,30));fn(ImageDraw.Draw(im),15,24 if name=="kuva" else 15,0)
        im.resize((132,90),Image.Resampling.NEAREST).save(ASSETS/(name+".png"))
    for name,sec in [("banner",14),("constellations",10),("aquarium",20)]:export(name,sec)
    for name in ["Grocerly","KITABANTU"]:projects(name)
    im=Image.new("RGB",(400,38),N);d=ImageDraw.Draw(im)
    d.line([(x,3+round(1.5*sin(x/9))) for x in range(400)],fill=D)
    cat(d,104,30,0);fish(d,298,22,0);label(d,(141,17),"adiva",19);label(d,(196,20),"The Digital Ocean",12,P,"cormorantgaramond")
    im.resize((1200,114),Image.Resampling.NEAREST).save(ASSETS/"footer.png")


