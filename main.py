import zlib, struct, math, os, sys

W0=1024; SS=2; W=W0*SS; H=W
buf=bytearray(W*H*3)

def sc(v): return v*SS
def setpx(x,y,c):
    if 0<=x<W and 0<=y<H:
        i=(y*W+x)*3; buf[i]=c[0]; buf[i+1]=c[1]; buf[i+2]=c[2]
def blendpx(x,y,c,a):
    if 0<=x<W and 0<=y<H:
        i=(y*W+x)*3
        buf[i]=int(buf[i]*(1-a)+c[0]*a); buf[i+1]=int(buf[i+1]*(1-a)+c[1]*a); buf[i+2]=int(buf[i+2]*(1-a)+c[2]*a)
def rect(x0,y0,x1,y1,c):
    x0,y0,x1,y1=sc(x0),sc(y0),sc(x1),sc(y1)
    for y in range(int(y0),int(y1)):
        for x in range(int(x0),int(x1)): setpx(x,y,c)
def vgrad(x0,y0,x1,y1,c1,c2):
    x0,y0,x1,y1=sc(x0),sc(y0),sc(x1),sc(y1)
    for y in range(int(y0),int(y1)):
        t=(y-y0)/max(1,(y1-y0)); c=(int(c1[0]+(c2[0]-c1[0])*t),int(c1[1]+(c2[1]-c1[1])*t),int(c1[2]+(c2[2]-c1[2])*t))
        for x in range(int(x0),int(x1)): setpx(x,y,c)
def ellipse(cx,cy,rx,ry,c,outline=None,ow=4):
    cx,cy,rx,ry=sc(cx),sc(cy),sc(rx),sc(ry)
    if outline:
        ellipse(cx/SS,cy/SS,rx/SS+ow,ry/SS+ow,outline)
    x0,x1=int(cx-rx),int(cx+rx); y0,y1=int(cy-ry),int(cy+ry)
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1: setpx(x,y,c)
def circle(cx,cy,r,c,outline=None,ow=4): ellipse(cx,cy,r,r,c,outline,ow)
def poly(pts,c,outline=None,ow=4):
    pts=[(sc(x),sc(y)) for x,y in pts]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    x0,x1,y0,y1=int(min(xs)),int(max(xs)),int(min(ys)),int(max(ys))
    n=len(pts)
    for y in range(y0,y1+1):
        nodes=[]
        for i in range(n):
            x1p,y1p=pts[i]; x2p,y2p=pts[(i+1)%n]
            if (y1p<=y<y2p) or (y2p<=y<y1p):
                nodes.append(x1p+(y-y1p)/(y2p-y1p)*(x2p-x1p))
        nodes.sort()
        for k in range(0,len(nodes)-1,2):
            for x in range(int(nodes[k]),int(nodes[k+1])+1): setpx(x,y,c)
    if outline:
        for i in range(n):
            x1p,y1p=pts[i]; x2p,y2p=pts[(i+1)%n]
            line(x1p/SS,y1p/SS,x2p/SS,y2p/SS,ow,outline)
def line(x0,y0,x1,y1,w,c):
    x0,y0,x1,y1,r=sc(x0),sc(y0),sc(x1),sc(y1),sc(w)/2
    d=math.hypot(x1-x0,y1-y0); steps=max(1,int(d/2))
    for i in range(steps+1):
        t=i/steps; cx=x0+(x1-x0)*t; cy=y0+(y1-y0)*t
        for y in range(int(cy-r),int(cy+r)+1):
            for x in range(int(cx-r),int(cx+r)+1):
                if (x-cx)**2+(y-cy)**2<=r*r: setpx(x,y,c)
def polyline(pts,w,c):
    for i in range(len(pts)-1): line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],w,c)
def arc(cx,cy,rx,ry,a0,a1,w,c):
    steps=max(90,int((rx+ry)/2*abs(a1-a0)/2.2))
    for i in range(steps+1):
        a=a0+(a1-a0)*i/steps; x=cx+rx*math.cos(a); y=cy+ry*math.sin(a)
        circle(x,y,w/2,c)
def rrect(x0,y0,x1,y1,r,c,outline=None,ow=4):
    if outline: rrect(x0-ow,y0-ow,x1+ow,y1+ow,r+ow,outline)
    rect(x0+r,y0,x1-r,y1,c); rect(x0,y0+r,x1,y1-r,c)
    circle(x0+r,y0+r,r,c); circle(x1-r,y0+r,r,c); circle(x0+r,y1-r,r,c); circle(x1-r,y1-r,r,c)
def glow(cx,cy,rx,ry,c,a):
    cx,cy,rx,ry=sc(cx),sc(cy),sc(rx),sc(ry)
    for y in range(int(cy-ry),int(cy+ry)+1):
        for x in range(int(cx-rx),int(cx+rx)+1):
            if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1: blendpx(x,y,c,a)
def shadow(cx,cy,rx,ry): glow(cx,cy,rx,ry,(120,150,195),0.35)
def strap(pts):
    polyline(pts,42,DARKB); polyline(pts,30,GOLD)
def ring(cx,cy,r,inner):
    circle(cx,cy,r,DARKB); circle(cx,cy,r-5,GOLD); circle(cx,cy,r-10,inner)

# palette (Superbot v6)
DARKB=(59,35,20)        # #3B2314 outline / strap edge
BROWN=(168,108,62)      # reindeer coat
ANTLER=(107,66,38)      # #6B4226
CREAM=(241,210,168)     # #F1D2A8 belly
TAN=(233,198,152)       # muzzle
GOLD=(255,210,74)       # #FFD24A harness / runners / watch only
REDNOSE=(224,32,48)
SLEIGHRED=(240,74,50)   # #F04A32
COATRED=(184,29,43)     # #B81D2B
SKIN=(255,212,172)
PINK=(255,165,165)
SNOW=(246,250,255)
WHITE=(255,252,245)
STRAPSH=(169,188,224)   # #A9BCE0
GREEN=(38,138,80); BLUE=(72,142,222); MAGENTA=(214,74,138)

# ===== SKY y0-640: purple-blue gradient, brightest at horizon =====
# two continuous segments so the antler band (y250-610) sits on pale lilac
vgrad(0,0,1024,300,(58,62,132),(118,106,178))
vgrad(0,300,1024,640,(118,106,178),(190,172,228))
# crescent moon, diameter 90, upper left x60-160/y60-160 (v6.2: no halo disc,
# only a whisper of soft light around the crescent itself)
glow(110,110,50,50,(220,215,240),0.08)
circle(110,110,45,(255,242,195))
circle(130,97,38,(84,84,154))
# stars y<260 only: mostly small dots of varied size, two soft four-point stars
for (sx,sy,sr) in [(300,90,3),(430,60,2),(560,110,4),(700,70,2.5),(830,100,3),(950,60,2),(640,190,2.5),(380,160,2),(760,150,2)]:
    circle(sx,sy,sr,(255,244,205))
for (sx,sy) in [(560,110),(830,100)]:
    poly([(sx,sy-10),(sx+3,sy-3),(sx+10,sy),(sx+3,sy+3),(sx,sy+10),(sx-3,sy+3),(sx-10,sy),(sx-3,sy-3)],(255,244,205))
# one faint snow hill silhouette behind Santa, no outline, peak clear of x330-560
poly([(660,640),(850,465),(1024,640)],(168,160,210))

# ===== SNOW GROUND =====
rect(0,640,1024,1024,SNOW)
ellipse(512,644,560,24,SNOW)
ellipse(300,962,230,26,(226,236,249))
ellipse(770,978,210,24,(226,236,249))

# ground shadows (two cool-blue layers under sleigh, raised with it in v6.1)
shadow(142,720,135,13); shadow(142,725,108,10)
shadow(470,898,305,34)
shadow(870,934,128,22)

# ===== SLEIGH x15-272 / y430-710 (v6.2: ~20% bigger, body 105px tall) =====
# body+gifts stay left of x250 so the x250-330/y300-640 isolation band is
# empty; only the runner reaches x272, at y710 below the band. Runner:
# 18px gold over 26px dark edge, front scroll curl clear of the head.
line(45,710,272,710,26,DARKB); line(45,710,272,710,18,GOLD)
arc(45,687,23,23,math.pi/2,2*math.pi,26,DARKB); arc(45,687,23,23,math.pi/2,2*math.pi,18,GOLD)
line(100,631,94,710,12,DARKB); line(168,631,162,710,12,DARKB)
# body bright vermilion 105px tall (y526-631), 9px dark-brown edge
poly([(15,526),(248,526),(232,631),(32,631)],SLEIGHRED,DARKB,9)
line(15,528,248,528,10,DARKB)
line(38,600,228,600,6,(198,48,34))
# gift pile enlarged, top y~430, ribbons white/red
rrect(28,485,124,532,8,GREEN,DARKB,6); rect(68,485,84,532,WHITE); rect(28,505,124,519,WHITE)
rrect(128,432,244,532,8,BLUE,DARKB,6); rect(178,432,194,532,REDNOSE); rect(128,476,244,492,REDNOSE)
ellipse(168,428,19,10,REDNOSE,DARKB,3); ellipse(204,428,19,10,REDNOSE,DARKB,3)
rrect(48,448,118,490,6,MAGENTA,DARKB,5); rect(75,448,91,490,WHITE)
# tow rope: 16px deep brown with dark edge, from the sleigh nose (248,565)
# down behind the head to the snap hook on the snow at (405,905); the hook
# itself is drawn later, in front, below the head edge
polyline([(248,565),(275,680),(340,810),(395,885),(405,905)],24,DARKB)
polyline([(248,565),(275,680),(340,810),(395,885),(405,905)],16,(110,72,40))

# ===== PILLOW GIFT under reindeer head x40-190/y790-900 (the only loose gift) =====
rrect(40,790,190,900,12,MAGENTA,DARKB,6); rect(105,790,125,900,WHITE); rect(40,838,190,856,WHITE)

# ===== REINDEER x120-790/y590-890: 3 tapered legs first (shoulders covered by body) =====
def leg(pts,hoof):
    for i in range(len(pts)-1):
        w=pts[i][2]
        line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],w+12,DARKB)
        line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],w,BROWN)
    ellipse(hoof[0],hoof[1],hoof[2],hoof[3],DARKB)
# front leg 1 is drawn later, draped in front of the head's lower edge
# front leg 2: only a hoof shows under the chest (420-480,855-890)
leg([(452,822,46),(452,862,44)],(450,872,30,17))
# rear leg: hip (650,800) stretches back to hoof (730-790,840-880)
leg([(648,798,52),(724,844,46),(758,858,44)],(762,862,32,18))

# body + head as one silhouette: fills first, outer arcs only for the outline
poly([(330,640),(432,668),(432,852),(330,842)],BROWN)          # S-neck fill
ellipse(530,770,170,120,BROWN)                                   # bean body x360-700/y650-890
ellipse(260,720,140,130,BROWN)                                   # head x120-400/y590-850
arc(260,720,140,130,0.65,2*math.pi-0.65,8,DARKB)                 # head outer edge
arc(530,770,170,120,math.pi+0.55,3*math.pi-0.55,8,DARKB)        # body outer edge
ellipse(565,805,95,45,CREAM)                                    # cream belly, no outline
ellipse(690,705,28,21,CREAM,DARKB,6)                             # tail blob, attached to the haunch
# front leg 1: chest (380,780) folds forward over the pillow edge, hoof (200-270,845-885)
leg([(390,785,54),(310,845,46),(245,868,44)],(232,868,34,19))
# ear on the near side of the head, clear of antler root and buckle
ellipse(368,642,32,15,BROWN,DARKB,7); ellipse(370,642,18,7,PINK)
# muzzle + glowing red nose d76 at (165,790) (v6.2: shrunk from d84)
ellipse(190,780,68,52,TAN,DARKB,7)
circle(165,790,38,REDNOSE,DARKB,7); circle(151,776,9,WHITE)
# closed eye 55px + 3 lashes, one eye only (230-285,680-700)
arc(257,688,27,13,0.15*math.pi,0.85*math.pi,10,DARKB)
line(239,697,234,711,6,DARKB); line(257,701,257,715,6,DARKB); line(275,697,280,711,6,DARKB)
circle(305,750,17,PINK)                                          # blush
# small mouth + snot bubble
arc(215,822,20,10,0.2*math.pi,0.8*math.pi,6,DARKB)
circle(247,837,15,(175,225,255),DARKB,4); circle(242,832,4,WHITE)

# ===== ANTLERS (v6.2: gently curved trunks, staggered uneven forks, round
# tips; visible span stays in x330-560/y250-610, solid deep brown) =====
def antler(trunk,widths,forks):
    for i in range(len(trunk)-1):
        line(trunk[i][0],trunk[i][1],trunk[i+1][0],trunk[i+1][1],widths[i],ANTLER)
    circle(trunk[-1][0],trunk[-1][1],widths[-1]/2,ANTLER)   # round trunk tip
    for (p0,p1,w) in forks:
        line(p0[0],p0[1],p1[0],p1[1],w,ANTLER)
        circle(p1[0],p1[1],w/2,ANTLER)                       # round fork tip
antler([(290,600),(340,540),(385,465),(420,385),(455,300),(470,258)],[26,24,21,18,15],
       [((370,495),(332,428),15),((420,385),(478,338),15),((448,315),(518,282),13)])
antler([(350,615),(405,545),(455,460),(495,375),(525,305),(535,272)],[26,23,20,17,14],
       [((438,492),(400,428),14),((495,375),(545,332),13)])

# ===== HARNESS: one buckled, one loose. 30px gold + 6px dark edge =====
# buckled collar: shoulder peak (390,655) around chest to sternum (430,865)
strap([(390,655),(402,715),(415,785),(430,865)])
# 80x80 square buckle on the shoulder x400-480/y660-740, dark tongue across
rrect(400,660,480,740,8,GOLD,DARKB,6)
rrect(420,680,460,720,4,BROWN,DARKB,4)
line(402,700,464,700,10,DARKB)
# tow ring low on the collar, facing the snap hook on the snow
ring(420,822,16,BROWN)
# v6.2 tow link, all in the open snow in front of the chest: a short gold
# connector strap hangs from the ring and stops ~25px short of the big
# closed snap hook (60x44, gold with dark-brown edge, closed oval + gate
# lever) that the sleigh rope ends at - one step from clipped on
line(420,836,426,862,20,DARKB); line(420,836,426,862,13,GOLD)
ellipse(432,912,33,25,DARKB); ellipse(432,912,30,22,GOLD)
ellipse(432,912,19,12,SNOW)
line(419,901,445,923,7,DARKB); circle(419,901,4,DARKB)
# small ring below the buckle where the loose strap hangs from (455,760)
line(448,742,453,752,6,DARKB); ring(455,762,15,BROWN)
# loose belly strap: blue shadow first, then strap drooping to the snow
polyline([(455,770),(470,870),(560,925),(700,945),(760,910)],30,STRAPSH)
strap([(455,760),(470,860),(560,915),(700,935),(760,900)])
for (hx,hy) in [(638,931),(673,923),(708,910)]: circle(hx,hy,8,DARKB)   # 3 strap holes d16
circle(740,905,9,GOLD,DARKB,3); line(740,905,754,897,5,DARKB)           # gold pin at the tail

# ===== SANTA x780-1000/y330-930 =====
# legs (v6.2): one back one forward - back leg planted flat, front leg
# stepped ahead on tiptoe with the heel raised; slight fold lines on both
polyline([(825,820),(818,862),(820,900)],44,DARKB); polyline([(825,820),(818,862),(820,900)],34,COATRED)
ellipse(818,912,30,14,DARKB)
line(806,852,830,858,4,DARKB); line(808,880,830,885,4,DARKB)
polyline([(912,820),(928,858),(938,892)],44,DARKB); polyline([(912,820),(928,858),(938,892)],34,COATRED)
poly([(920,888),(962,896),(960,910),(922,902)],DARKB)   # tiptoe shoe, heel up
line(916,848,940,854,4,DARKB); line(924,876,946,881,4,DARKB)
line(922,918,952,918,5,DARKB); line(928,930,948,930,5,DARKB)
# coat deep red, white centre + hem, silver-white belt buckle
poly([(788,555),(952,555),(968,825),(772,825)],COATRED,DARKB,9)
rect(858,555,882,825,WHITE)
rect(772,718,968,760,DARKB)
rrect(845,714,895,764,6,(232,238,244),DARKB,4); rect(858,727,882,751,DARKB)
rect(774,798,966,824,WHITE); line(774,798,966,798,6,DARKB)
# left arm: hand on hip
line(795,585,752,665,40,DARKB); line(795,585,752,665,30,COATRED)
line(752,665,795,715,38,DARKB); line(752,665,795,715,28,COATRED)
circle(798,718,15,SKIN,DARKB,4)
# head: face 180 wide
ellipse(868,492,90,76,SKIN,DARKB,8)
# beard with 3 scallops at the bottom
ellipse(868,612,88,78,WHITE,DARKB,8)
arc(818,668,24,14,0.1*math.pi,0.9*math.pi,6,DARKB)
arc(868,682,24,14,0.1*math.pi,0.9*math.pi,6,DARKB)
arc(918,668,24,14,0.1*math.pi,0.9*math.pi,6,DARKB)
ellipse(842,556,22,10,WHITE); ellipse(894,556,22,10,WHITE)      # moustache, merges into beard
arc(868,550,19,10,1.1*math.pi,1.9*math.pi,7,DARKB)              # downturned mouth
circle(868,512,15,(255,170,150),DARKB,4)                        # round nose
circle(798,522,14,PINK); circle(938,522,14,PINK)                # blush
# open eyes gazing down-left at the reindeer, brows angled up
ellipse(836,490,15,11,WHITE,DARKB,3); ellipse(900,490,15,11,WHITE,DARKB,3)
circle(831,493,6,DARKB); circle(895,493,6,DARKB)
line(816,466,856,454,16,DARKB); line(816,466,856,454,10,WHITE)
line(880,454,920,466,16,DARKB); line(880,454,920,466,10,WHITE)
# hat
poly([(790,448),(946,448),(925,375),(850,335),(800,380)],COATRED,DARKB,8)
circle(845,332,17,WHITE,DARKB,4)
rrect(782,430,954,462,10,WHITE,DARKB,5)
# raised arm (v6.2): one smooth curved sweep shoulder->elbow->hand, no
# segmented joints; pocket watch d110 shifted right/up 15px clear of the
# hat pom, tick dots d8 and bolder hands, still no numerals or letters
polyline([(938,590),(965,520),(978,450),(972,385),(958,335)],40,DARKB)
polyline([(938,590),(965,520),(978,450),(972,385),(958,335)],30,COATRED)
circle(960,347,55,GOLD,DARKB,6); circle(960,347,44,WHITE,DARKB,3)
for a in range(12):
    ang=a*math.pi/6; circle(960+35*math.cos(ang),347+35*math.sin(ang),4,DARKB)
line(960,347,960,317,8,DARKB); line(960,347,949,323,8,DARKB); circle(960,347,6,DARKB)
rrect(953,283,967,299,3,GOLD,DARKB,3)
circle(965,293,14,SKIN,DARKB,4)                                 # hand gripping the crown
line(920,280,909,263,5,DARKB); line(960,273,960,255,5,DARKB); line(1000,280,1011,263,5,DARKB)

# downsample 2x2
out=bytearray(W0*W0*3)
for y in range(W0):
    for x in range(W0):
        for ch in range(3):
            s=0
            for dy in (0,1):
                for dx in (0,1):
                    s+=buf[((2*y+dy)*W+(2*x+dx))*3+ch]
            out[(y*W0+x)*3+ch]=s//4

def chunk(t,data):
    c=struct.pack('>I',len(data))+t+data; return c+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
def write_png(path,pix,w,h):
    raw=b''.join(b'\x00'+bytes(pix[y*w*3:(y+1)*w*3]) for y in range(h))
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
    with open(path,'wb') as f: f.write(png)
    os.chmod(path,0o644)
    return len(png)

os.makedirs('/output',exist_ok=True)
n=write_png('/output/entry.png',out,W0,W0)
print(n)
# 200px thumbnail for review (box downscale of the finished frame);
# review aid only - never let it fail the entry write above
try:
    T=200; thumb=bytearray(T*T*3)
    for ty in range(T):
        y0=ty*W0//T; y1=max(y0+1,(ty+1)*W0//T)
        for tx in range(T):
            x0=tx*W0//T; x1=max(x0+1,(tx+1)*W0//T)
            for ch in range(3):
                s=0; cnt=0
                for y in range(y0,y1):
                    for x in range(x0,x1):
                        s+=out[(y*W0+x)*3+ch]; cnt+=1
                thumb[(ty*T+tx)*3+ch]=s//cnt
    write_png('/output/thumb-200.png',thumb,T,T)
except Exception:
    pass
