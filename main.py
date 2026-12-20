#!/usr/bin/env python3
"""Santa's reindeer caught napping - procedural wordless image, stdlib only."""
import zlib, struct, math, os, sys

S = 2
W = 1024 * S
H = 1024 * S
buf = bytearray(W * H * 3)

def hx(c):
    return (int(c[1:3],16), int(c[3:5],16), int(c[5:7],16))

ESP = hx("#33201A"); NAVY = hx("#14213F")

def blend_px(x,y,r,g,b,a):
    if x<0 or x>=W or y<0 or y>=H: return
    i=(y*W+x)*3
    if a>=255:
        buf[i]=r; buf[i+1]=g; buf[i+2]=b
    else:
        ia=255-a
        buf[i]=(r*a+buf[i]*ia)//255; buf[i+1]=(g*a+buf[i+1]*ia)//255; buf[i+2]=(b*a+buf[i+2]*ia)//255

def span(y,x0,x1,col,a=255):
    if y<0 or y>=H: return
    x0=max(0,x0); x1=min(W-1,x1)
    if x1<x0: return
    r,g,b=col
    if a>=255:
        row=y*W*3
        for x in range(x0,x1+1):
            i=row+x*3; buf[i]=r; buf[i+1]=g; buf[i+2]=b
    else:
        for x in range(x0,x1+1):
            blend_px(x,y,r,g,b,a)

def fill_circle(cx,cy,rad,col,a=255):
    cx*=S; cy*=S; rad*=S
    y0=int(cy-rad); y1=int(cy+rad)
    for y in range(y0,y1+1):
        dy=y-cy
        if abs(dy)>rad: continue
        dx=math.sqrt(rad*rad-dy*dy)
        span(y,int(cx-dx),int(cx+dx),col,a)

def fill_ellipse(cx,cy,rx,ry,col,a=255,rot=0.0):
    pts=[]
    n=64
    cr=math.cos(rot); sr=math.sin(rot)
    for i in range(n):
        t=2*math.pi*i/n
        ex=rx*math.cos(t); ey=ry*math.sin(t)
        pts.append((cx+ex*cr-ey*sr, cy+ex*sr+ey*cr))
    fill_poly(pts,col,a)

def fill_poly(pts,col,a=255):
    p=[(x*S,y*S) for x,y in pts]
    ys=[q[1] for q in p]
    y0=int(min(ys)); y1=int(max(ys))
    n=len(p)
    for y in range(y0,y1+1):
        xs=[]
        for i in range(n):
            x1,y1_=p[i]; x2,y2_=p[(i+1)%n]
            if (y1_<=y<y2_) or (y2_<=y<y1_):
                xs.append(x1+(y-y1_)*(x2-x1)/(y2_-y1_))
        xs.sort()
        for i in range(0,len(xs)-1,2):
            span(y,int(xs[i]),int(xs[i+1]),col,a)

def thick_line(p1,p2,w,col,a=255):
    x1,y1=p1; x2,y2=p2
    dx=x2-x1; dy=y2-y1
    L=math.hypot(dx,dy)
    if L==0:
        fill_circle(x1,y1,w/2,col,a); return
    nx=-dy/L*w/2; ny=dx/L*w/2
    fill_poly([(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)],col,a)
    fill_circle(x1,y1,w/2,col,a); fill_circle(x2,y2,w/2,col,a)

def polyline(pts,w,col,a=255,closed=False):
    seq=list(pts)+([pts[0]] if closed else [])
    for i in range(len(seq)-1):
        thick_line(seq[i],seq[i+1],w,col,a)

def outline_poly(pts,w,col,a=255):
    polyline(pts,w,col,a,closed=True)

def ellipse_outline(cx,cy,rx,ry,w,col,a=255,rot=0.0):
    pts=[]
    n=64; cr=math.cos(rot); sr=math.sin(rot)
    for i in range(n):
        t=2*math.pi*i/n
        ex=rx*math.cos(t); ey=ry*math.sin(t)
        pts.append((cx+ex*cr-ey*sr, cy+ex*sr+ey*cr))
    polyline(pts,w,col,a,closed=True)

def circle_outline(cx,cy,rad,w,col,a=255):
    ellipse_outline(cx,cy,rad,rad,w,col,a)

def arc(cx,cy,rx,ry,a0,a1,w,col):
    pts=[]
    n=24
    for i in range(n+1):
        t=a0+(a1-a0)*i/n
        pts.append((cx+rx*math.cos(t), cy+ry*math.sin(t)))
    polyline(pts,w,col)

def rrect(x0,y0,x1,y1,r,col,a=255):
    fill_poly([(x0+r,y0),(x1-r,y0),(x1,y0+r),(x1,y1-r),(x1-r,y1),(x0+r,y1),(x0,y1-r),(x0,y0+r)],col,a)
    fill_circle(x0+r,y0+r,r,col,a); fill_circle(x1-r,y0+r,r,col,a)
    fill_circle(x1-r,y1-r,r,col,a); fill_circle(x0+r,y1-r,r,col,a)

def lerp(c1,c2,t):
    return tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3))

def render():
    # sky gradient
    top=hx("#0B1233"); mid=hx("#1A2C60"); hor=hx("#31558A")
    for y in range(0,760*S):
        t=y/(760*S)
        c=lerp(top,mid,t*2) if t<0.5 else lerp(mid,hor,(t-0.5)*2)
        span(y,0,W-1,c)
    # moon glow + moon (soft radial falloff, no hard rings)
    for i in range(30,0,-1):
        rr=150+75*i/30
        fill_circle(822,298,rr,hx("#FFE7A6"),7)
    fill_circle(822,298,150,hx("#FFE7A6"))
    circle_outline(822,298,150,6,hx("#F2C56F"))
    fill_circle(770,250,22,hx("#F2C56F"),120)
    fill_circle(880,340,16,hx("#F2C56F"),110)
    fill_circle(845,225,12,hx("#F2C56F"),100)
    fill_circle(760,345,10,hx("#F2C56F"),100)
    # stars (away from antlers/hands/buckle)
    star=hx("#FFF6D8")
    for (x,y,r) in [(80,90,5),(180,170,4),(300,80,6),(430,140,4),(560,70,5),(650,160,4),(120,300,4),(240,360,5),(600,280,4),(90,470,4)]:
        fill_circle(x,y,r,star); thick_line((x-r*2,y),(x+r*2,y),3,star); thick_line((x,y-r*2),(x,y+r*2),3,star)
    # snowfield
    fill_poly([(0,730),(180,712),(420,728),(700,715),(1024,730),(1024,1024),(0,1024)],hx("#F7F2E8"))
    fill_poly([(0,760),(300,742),(650,758),(1024,745),(1024,1024),(0,1024)],hx("#DCE8FA"),120)
    # shadows
    sh=hx("#8FA4D0")
    fill_ellipse(140,758,130,16,sh,150)
    fill_ellipse(545,848,230,22,sh,150)
    fill_ellipse(350,882,95,14,sh,150)
    fill_ellipse(890,782,105,15,sh,150)

    # ---- SLEIGH left ----
    red=hx("#C22E2E"); gold=hx("#F2B441"); cream=hx("#F8F1E3")
    # runners
    polyline([(40,742),(215,742)],10,gold)
    arc(40,730,18,14,math.pi*0.5,math.pi*1.4,10,gold)
    arc(215,730,18,14,math.pi*1.6,math.pi*0.5+2*math.pi,10,gold)
    thick_line((70,742),(85,690),9,ESP); thick_line((185,742),(175,690),9,ESP)
    # body
    body=[(48,600),(60,680),(80,705),(190,705),(215,660),(225,545),(195,530),(190,600),(70,600)]
    fill_poly(body,red); outline_poly(body,8,ESP)
    # solid upturned prow (filled shape, never a letter-like curl)
    prow=[(48,640),(30,600),(34,568),(58,552),(72,572),(66,600),(70,640)]
    fill_poly(prow,red); outline_poly(prow,7,ESP)
    fill_circle(52,562,10,gold); circle_outline(52,562,10,4,ESP)
    # gold trim
    polyline([(58,640),(200,640)],6,gold)
    # gifts on sleigh
    rrect(95,540,155,600,6,cream); outline_poly([(95,540),(155,540),(155,600),(95,600)],5,ESP)
    thick_line((125,540),(125,600),12,red); thick_line((95,570),(155,570),12,red)
    rrect(150,515,205,565,6,hx("#1F8A70")); outline_poly([(150,515),(205,515),(205,565),(150,565)],5,ESP)
    thick_line((177,515),(177,565),10,cream)

    # ---- SANTA right ----
    coat=hx("#A8232B"); skin=hx("#E8B08C")
    # legs/boots
    fill_poly([(845,690),(875,690),(872,765),(842,765)],hx("#2B2B33"))
    fill_poly([(905,690),(935,690),(938,765),(908,765)],hx("#2B2B33"))
    rrect(828,758,880,778,8,ESP); rrect(900,758,952,778,8,ESP)
    # torso
    torso=[(825,500),(955,500),(962,660),(945,700),(835,700),(818,660)]
    fill_poly(torso,coat); outline_poly(torso,8,ESP)
    fill_poly([(878,500),(902,500),(902,700),(878,700)],cream)
    fill_poly([(830,640),(950,640),(950,672),(830,672)],ESP)
    rrect(872,642,908,670,4,gold); outline_poly([(872,642),(908,642),(908,670),(872,670)],4,ESP)
    # arms hands-on-hips: elbows wide, mittens on hips, sky triangles inside elbows
    polyline([(835,522),(798,572),(840,616)],32,coat)
    polyline([(945,522),(980,572),(940,616)],32,coat)
    fill_poly([(812,560),(830,540),(832,600)],hx("#31558A"))
    fill_poly([(966,560),(948,540),(946,600)],hx("#31558A"))
    fill_circle(838,618,18,skin); fill_circle(940,618,18,skin)
    circle_outline(838,618,18,5,ESP); circle_outline(940,618,18,5,ESP)
    # head (bigger, tilted down toward the reindeer)
    fill_circle(886,442,36,skin); circle_outline(886,442,36,6,ESP)
    # beard: wide, short wedge
    fill_poly([(852,452),(920,452),(910,515),(886,528),(862,515)],cream); outline_poly([(852,452),(920,452),(910,515),(886,528),(862,515)],5,ESP)
    # brows angled down + eyes looking down-left, mustache over mouth
    thick_line((858,434),(878,443),7,cream); thick_line((914,434),(894,443),7,cream)
    fill_circle(868,450,4,ESP); fill_circle(900,450,4,ESP)
    fill_circle(884,460,7,hx("#D98A6A"))
    thick_line((866,472),(884,478),8,cream); thick_line((902,472),(886,478),8,cream)
    # hat with flopped tip and attached pom
    fill_poly([(852,424),(884,378),(912,384),(934,404),(918,424)],red); outline_poly([(852,424),(884,378),(912,384),(934,404),(918,424)],6,ESP)
    rrect(848,416,926,436,8,cream); outline_poly([(848,416),(926,416),(926,436),(848,436)],5,ESP)
    fill_circle(936,406,14,cream); circle_outline(936,406,14,4,ESP)
    # moon rim light: short highlight on the left shoulder seam
    polyline([(828,512),(824,545)],5,hx("#FFE7A6"))

    # ---- REINDEER ----
    base=hx("#B96A3C"); shadow=hx("#8B4528"); hilite=hx("#DB8B56"); cream2=hx("#F6DDB8")
    # far legs (tucked under the belly, limp)
    polyline([(435,785),(452,850)],46,shadow); fill_ellipse(452,858,29,16,ESP)
    polyline([(730,790),(782,836)],46,shadow); fill_ellipse(788,842,28,15,ESP)
    # tail
    fill_ellipse(764,704,26,20,cream2); ellipse_outline(764,704,26,20,5,ESP)
    # body bean
    fill_ellipse(545,690,210,135,base)
    fill_ellipse(545,690,210,135,shadow,0)  # no-op keep
    fill_ellipse(560,625,170,70,hilite,90)
    fill_ellipse(545,795,170,38,cream2,130)
    ellipse_outline(545,690,210,135,9,ESP)
    # flatten belly: snow-colored cut is handled by foreground drift later; add belly shadow line
    arc(545,700,195,120,math.pi*0.15,math.pi*0.85,7,shadow)
    # neck merging
    fill_poly([(400,600),(500,580),(520,700),(430,740),(385,680)],base)
    # near legs
    polyline([(480,790),(500,862)],48,base); fill_ellipse(502,868,29,16,ESP)
    polyline([(660,790),(690,862)],48,base); fill_ellipse(692,868,29,16,ESP)

    # antlers (behind hat/head top, above body)
    ant=hx("#33201A")
    polyline([(360,610),(320,520),(285,440)],22,ant)
    polyline([(320,520),(270,500)],15,ant); polyline([(300,480),(255,455)],15,ant); polyline([(285,440),(300,405)],15,ant)
    polyline([(420,605),(460,510),(505,435)],22,ant)
    polyline([(460,510),(510,495)],15,ant); polyline([(480,472),(525,450)],15,ant); polyline([(505,435),(495,405)],15,ant)
    # rim light moon side on right antler
    polyline([(428,600),(468,508),(512,438)],5,hx("#FFE7A6"),160)

    # head
    fill_ellipse(370,686,85,67,base)
    ellipse_outline(370,686,85,67,9,ESP)
    # ear flop left
    fill_ellipse(300,640,34,16,shadow,255,-0.5); ellipse_outline(300,640,34,16,5,ESP,255,-0.5)
    # muzzle
    fill_ellipse(322,722,45,32,cream2); ellipse_outline(322,722,45,32,5,ESP)
    # nose glow + nose
    fill_circle(285,712,48,hx("#FF6B57"),90)
    fill_circle(285,712,30,hx("#EF443F")); circle_outline(285,712,30,6,ESP)
    fill_circle(275,702,8,hx("#FFD5C4"))
    # closed eye arc + lashes
    arc(365,678,22,9,0,math.pi,8,ESP)
    thick_line((348,686),(342,694),5,ESP); thick_line((382,686),(388,694),5,ESP)
    # brow relaxed
    arc(365,660,20,7,math.pi*1.05,math.pi*1.95,5,shadow)
    # slack mouth + blush
    arc(330,738,12,6,math.pi*0.1,math.pi*0.9,5,ESP)
    fill_ellipse(395,712,14,8,hx("#E89B7A"),120)

    # santa hat on reindeer (crooked, flopping back, eye uncovered)
    hatcone=[(335,612),(438,628),(472,602),(502,562),(458,548),(390,562),(350,588)]
    fill_poly(hatcone,hx("#D93632")); outline_poly(hatcone,6,ESP)
    thick_line((340,612),(438,628),22,cream)
    polyline([(340,602),(438,618)],5,ESP); polyline([(340,622),(438,638)],5,ESP)
    fill_circle(502,562,22,cream); circle_outline(502,562,22,5,ESP)

    # gift under head (squashed)
    gift=hx("#1F8A70"); coral=hx("#E4574C")
    fill_poly([(272,770),(428,770),(420,875),(280,875)],gift)
    outline_poly([(272,770),(428,770),(420,875),(280,875)],7,ESP)
    fill_poly([(272,749),(428,749),(428,775),(272,775)],hx("#27A887"))
    outline_poly([(272,749),(428,749),(428,775),(272,775)],6,ESP)
    thick_line((350,749),(350,875),16,cream)
    # bow at right top corner: one loop flattened under chin, other sprung up
    fill_ellipse(400,758,24,7,coral); ellipse_outline(400,758,24,7,4,ESP)
    fill_ellipse(446,720,14,26,coral,255,0.35); ellipse_outline(446,720,14,26,4,ESP,255,0.35)
    polyline([(452,742),(478,714),(490,720)],8,coral)
    fill_circle(424,750,8,coral); circle_outline(424,750,8,3,ESP)

    # ---- HARNESS ----
    goldh=hx("#F6BE45"); champ=hx("#F4E6C8")
    # buckled strap (taut over the neck, top tucked into the back line)
    polyline([(462,596),(444,676),(428,744)],30,ESP)
    polyline([(462,596),(444,676),(428,744)],24,goldh)
    # loose strap (dangling to snow, top tucked into the back line)
    loose=[(532,592),(566,652),(594,730),(604,810),(618,890)]
    polyline(loose,30,ESP); polyline(loose,24,goldh)
    polyline([(540,598),(572,652),(600,728)],4,hx("#FFE39A"))
    for hy in (775,800,825,850):
        fill_circle(606,hy,4,ESP)
    # open ring on snow
    fill_circle(624,898,30,hx("#F7F2E8"))
    circle_outline(624,898,24,10,goldh); circle_outline(624,898,24,4,ESP)
    fill_ellipse(660,905,22,8,hx("#F7F2E8")); fill_ellipse(590,908,18,7,hx("#F7F2E8"))
    # closed buckle: champagne frame, gold bar, visible prong
    bx,by=444,676
    fill_poly([(bx-30,by-27),(bx+30,by-27),(bx+30,by+27),(bx-30,by+27)],champ)
    outline_poly([(bx-30,by-27),(bx+30,by-27),(bx+30,by+27),(bx-30,by+27)],6,ESP)
    thick_line((bx-30,by),(bx+30,by),6,ESP)
    thick_line((bx,by),(bx+20,by),7,ESP)
    fill_circle(bx,by,5,ESP)

    # sleep bubble (topmost; clear of sleigh, antlers and face)
    polyline([(306,694),(292,662),(276,642)],7,NAVY)
    polyline([(306,694),(292,662),(276,642)],4,hx("#9BD9F2"))
    fill_circle(268,600,40,hx("#9BD9F2")); fill_circle(268,600,40,hx("#DFF6FF"),110)
    circle_outline(268,600,40,6,NAVY)
    arc(256,587,22,22,math.pi*0.9,math.pi*1.6,7,hx("#FFFFFF"))
    fill_circle(300,540,13,hx("#DFF6FF")); circle_outline(300,540,13,5,NAVY)

    # foreground drift + flakes
    fill_poly([(0,975),(250,955),(520,972),(800,958),(1024,975),(1024,1024),(0,1024)],hx("#F7F2E8"))
    fl=hx("#F8F1E3")
    for (x,y,r) in [(150,220,7),(520,200,6),(700,420,8),(60,650,6),(960,180,7),(480,900,6),(760,920,8),(200,880,6)]:
        fill_circle(x,y,r,fl,200)

def downscale():
    out=bytearray(1024*1024*3)
    for y in range(1024):
        for x in range(1024):
            s=[0,0,0]
            for dy in (0,1):
                base=((y*2+dy)*W+x*2)*3
                for dx in (0,1):
                    i=base+dx*3
                    s[0]+=buf[i]; s[1]+=buf[i+1]; s[2]+=buf[i+2]
            o=(y*1024+x)*3
            out[o]=s[0]//4; out[o+1]=s[1]//4; out[o+2]=s[2]//4
    return bytes(out)

def png_bytes(rgb):
    raw=bytearray()
    stride=1024*3
    for y in range(1024):
        raw.append(0); raw.extend(rgb[y*stride:(y+1)*stride])
    comp=zlib.compress(bytes(raw),9)
    def chunk(t,d):
        c=struct.pack(">I",len(d))+t+d
        return c+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    ihdr=struct.pack(">IIBBBBB",1024,1024,8,2,0,0,0)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",ihdr)+chunk(b"IDAT",comp)+chunk(b"IEND",b"")

def main():
    render()
    data=png_bytes(downscale())
    out="/output/entry.png"
    d=os.path.dirname(out)
    if d and not os.path.isdir(d):
        os.makedirs(d,exist_ok=True)
    with open(out,"wb") as f:
        f.write(data)
    os.chmod(out,0o644)

if __name__=="__main__":
    main()
