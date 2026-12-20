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

def rot_pts(cx,cy,w,h,rot):
    cr=math.cos(rot); sr=math.sin(rot); pts=[]
    for dx,dy in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]:
        pts.append((cx+dx*cr-dy*sr, cy+dx*sr+dy*cr))
    return pts

def arc_pts(cx,cy,rx,ry,a0,a1,n=32):
    return [(cx+rx*math.cos(a0+(a1-a0)*i/n), cy+ry*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]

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
    # warm horizon band (20% peach at snowline, fading upward, no hard edge)
    for i in range(13):
        y0=600+i*10
        fill_poly([(0,y0),(1024,y0),(1024,y0+10),(0,y0+10)],hx("#FFB37A"),2+i*4)
    # moon glow + moon (warmer glow, soft radial falloff, no hard rings)
    for i in range(30,0,-1):
        rr=150+75*i/30
        fill_circle(822,298,rr,hx("#FFD9A0"),8)
    fill_circle(822,298,150,hx("#FFE7A6"))
    circle_outline(822,298,150,6,hx("#F2C56F"))
    fill_circle(770,250,22,hx("#F2C56F"),120)
    fill_circle(880,340,16,hx("#F2C56F"),110)
    fill_circle(845,225,12,hx("#F2C56F"),100)
    fill_circle(760,345,10,hx("#F2C56F"),100)
    # 8 stars, all outside the x90-480/y440-780 story zone
    star=hx("#FFF6D8")
    for (x,y,r) in [(80,90,5),(180,170,4),(300,80,6),(430,140,4),(560,70,5),(650,160,4),(600,280,4),(60,300,4)]:
        fill_circle(x,y,r,star); thick_line((x-r*2,y),(x+r*2,y),3,star); thick_line((x,y-r*2),(x,y+r*2),3,star)
    # snowfield
    fill_poly([(0,730),(180,712),(420,728),(700,715),(1024,730),(1024,1024),(0,1024)],hx("#F7F2E8"))
    fill_poly([(0,760),(300,742),(650,758),(1024,745),(1024,1024),(0,1024)],hx("#DCE8FA"),120)
    # deepened lavender ground shadows
    sh=hx("#7E93C4")
    fill_ellipse(150,760,140,17,sh,185)
    fill_ellipse(555,852,240,23,sh,185)
    fill_ellipse(360,884,100,15,sh,185)
    fill_ellipse(890,784,110,16,sh,185)

    # ---- SLEIGH left ----
    red=hx("#C22E2E"); gold=hx("#F2B441"); cream=hx("#F8F1E3")
    # far runner (thinner, higher)
    polyline([(70,736),(240,736)],10,ESP); polyline([(70,736),(240,736)],5,hx("#8E1F2A"))
    # near runner: heavy espresso stroke, gold highlight on upper edge,
    # front curl r42 at (48,706), straight y752, back sweep up to (282,700)
    run=[(282,700),(262,730),(252,752),(62,752)]
    run+=arc_pts(52,712,38,40,math.pi*0.5,math.pi*1.38,20)
    polyline(run,22,ESP)
    polyline([(252,744),(62,744)],5,gold)
    # two struts body underside -> runner
    thick_line((88,688),(88,744),20,ESP); thick_line((204,688),(204,744),20,ESP)
    # body with raised backrest sweeping (212,500) down to (246,682)
    body=[(60,612),(70,672),(92,692),(205,692),(232,668),(240,600),(228,540),(212,500),(196,512),(192,612)]
    fill_poly(body,red); outline_poly(body,8,ESP)
    fill_poly([(92,692),(205,692),(232,668),(240,600),(228,560),(222,660),(200,676),(100,676)],hx("#8E1F2A"),120)
    # prow curl r30 (filled, reads as sleigh prow)
    prow=arc_pts(52,596,30,30,math.pi*0.2,math.pi*1.7,20)+[(66,640),(52,640)]
    fill_poly(prow,red); outline_poly(prow,7,ESP)
    fill_circle(46,572,10,gold); circle_outline(46,572,10,4,ESP)
    # gold trim along seat + prow
    polyline([(66,622),(196,622)],8,gold)
    polyline(arc_pts(52,596,30,30,math.pi*0.4,math.pi*1.2,12),8,gold)
    # cargo low/left inside the bed, tops below y568, sky gap to backrest
    rrect(82,572,130,618,6,cream); outline_poly([(82,572),(130,572),(130,618),(82,618)],5,ESP)
    thick_line((106,572),(106,618),11,red); thick_line((82,595),(130,595),11,red)
    rrect(140,568,192,616,6,hx("#1F8A70")); outline_poly([(140,568),(192,568),(192,616),(140,616)],5,ESP)
    thick_line((166,568),(166,616),10,cream)

    # sleigh trace (exactly one), drawn now so antlers/hat/head pass in front of the long span:
    # ring on the sleigh's right edge (234,644) -> visible sagging segment through the
    # sleigh/head gap (below the bubbles, left of the ear) -> hidden span behind
    # antler/hat/head -> collar top (covered later by collar strap)
    trace=[(234,644),(250,652),(262,642),(284,628),(300,612),(340,614),(390,604),(430,588),(472,566)]
    polyline(trace,24,ESP); polyline(trace,16,hx("#6B3A24"))
    polyline([(x,y-6) for x,y in trace],4,hx("#C08A5A"))
    fill_circle(234,644,10,cream); circle_outline(234,644,10,4,ESP)

    # ---- SANTA right (leaning in, reacting to the nap) ----
    coat=hx("#8E1F2A"); skin=hx("#E8B08C")
    # legs: near boot turned toward reindeer, far boot splayed
    fill_poly([(848,688),(878,688),(874,762),(846,762)],hx("#2B2B33"))
    fill_poly([(906,688),(936,688),(944,762),(912,762)],hx("#2B2B33"))
    fill_poly([(846,756),(880,756),(876,776),(820,776),(824,762)],ESP)
    fill_poly([(908,756),(946,756),(962,772),(950,778),(910,776)],ESP)
    # torso: uneven lean, shoulders 112 / waist 96 / hem 118, top sheared 12px left
    torso=[(824,502),(936,502),(932,596),(949,692),(831,692),(844,596)]
    fill_poly(torso,coat); outline_poly(torso,8,ESP)
    # fur trim only at hem + cuffs (no center stripe)
    fill_poly([(831,668),(949,668),(949,692),(831,692)],cream)
    outline_poly([(831,668),(949,668),(949,692),(831,692)],5,ESP)
    # belt 22px + rounded 34x28 gold buckle, slightly rotated
    fill_poly([(840,585),(936,585),(938,607),(842,607)],ESP)
    bk=rot_pts(892,596,34,28,0.10); fill_poly(bk,gold); outline_poly(bk,4,ESP)
    fill_poly(rot_pts(892,596,18,14,0.10),ESP)
    # asymmetric arms: left elbow (800,560) mitten (842,610); right elbow (984,566) mitten (940,606)
    polyline([(838,520),(800,560),(842,610)],30,coat)
    polyline([(930,520),(984,566),(940,606)],30,coat)
    fill_poly([(818,556),(838,540),(840,596)],hx("#31558A"))
    fill_poly([(962,560),(944,542),(940,596)],hx("#31558A"))
    fill_circle(842,610,17,cream); circle_outline(842,610,17,5,ESP)
    fill_circle(940,606,17,cream); circle_outline(940,606,17,5,ESP)
    fill_circle(842,612,12,skin); fill_circle(940,608,12,skin)
    # head tilted 15deg down toward reindeer, three-quarter facing left, center (876,448)
    fill_ellipse(876,448,37,40,skin,255,0.26); ellipse_outline(876,448,37,40,6,ESP,255,0.26)
    # beard: wide wedge covering the jaw, top edge below the mouth
    beard=[(838,466),(848,518),(876,538),(904,522),(914,470),(894,500),(860,504)]
    fill_poly(beard,cream); outline_poly(beard,5,ESP)
    # one visible eye dot + one thick brow angled down toward the nose
    fill_circle(858,448,5,ESP)
    thick_line((842,432),(870,444),11,cream)
    fill_ellipse(851,463,6,8,hx("#D98A6A"),255,0.3)
    # clean dark oval mouth fully inside the beard wedge (mustache jumble removed)
    fill_ellipse(862,513,7,9,ESP)
    # hat (moon stays behind head/hat), flopped tip + pom
    fill_poly([(844,424),(872,376),(904,382),(928,402),(912,426)],red); outline_poly([(844,424),(872,376),(904,382),(928,402),(912,426)],6,ESP)
    rrect(840,416,918,436,8,cream); outline_poly([(840,416),(918,416),(918,436),(840,436)],5,ESP)
    fill_circle(930,404,14,cream); circle_outline(930,404,14,4,ESP)

    # ---- REINDEER ----
    base=hx("#B96A3C"); shadow=hx("#8B4528"); hilite=hx("#DB8B56"); cream2=hx("#F6DDB8")
    # far legs: front far hoof (446,858); far hind splayed back via hock (790,780) to hoof (836,862)
    polyline([(440,788),(446,850)],44,shadow)
    polyline([(688,772),(790,780),(830,852)],44,shadow)
    # tail
    fill_ellipse(752,704,26,20,cream2); ellipse_outline(752,704,26,20,5,ESP)
    # body shortened to x360-748, with shoulder hump (500,660) rx100 ry105 merged in
    fill_ellipse(554,690,194,135,base)
    fill_ellipse(500,660,100,105,base)
    fill_ellipse(560,625,160,68,hilite,90)
    fill_ellipse(554,795,160,38,cream2,130)
    polyline(arc_pts(554,690,194,135,-0.5,2.6,40),9,ESP)
    polyline(arc_pts(500,660,100,105,math.pi*1.15,math.pi*1.95,24),9,ESP)
    arc(554,700,180,118,math.pi*0.15,math.pi*0.85,7,shadow)
    # neck merging head into shoulder
    fill_poly([(395,612),(505,592),(525,705),(435,752),(382,692)],base)
    # near legs: front folded knee (470,800) hoof (500,864); near hind tucked hoof (700,872)
    polyline([(478,782),(470,800),(496,856)],46,base)
    polyline([(676,792),(696,862)],46,base)
    # hooves 62x40, cloven notch, 6px highlight
    for hx_,hy_ in [(446,858),(500,864),(700,872),(836,862)]:
        fill_ellipse(hx_,hy_,31,20,ESP)
        fill_poly([(hx_-4,hy_+20),(hx_+4,hy_+20),(hx_,hy_+6)],hx("#DCE8FA"))
        arc(hx_,hy_,24,13,math.pi*1.15,math.pi*1.7,6,hx("#8A6A55"))

    # antlers: light tan fill, espresso outline, moon rim only on upper-right edges
    antf=hx("#D9A56A"); ants=hx("#B07A45")
    def antler(beam,tines):
        polyline(beam,34,ESP); polyline(beam,26,antf)
        for t in tines:
            polyline(t,26,ESP); polyline(t,18,antf)
        polyline([(x+9,y-7) for x,y in beam],6,hx("#FFE7A6"))
    antler([(338,624),(312,532),(282,448)],[[(312,532),(272,506)],[(298,492),(264,460)],[(282,448),(298,414)]])
    antler([(450,622),(488,548),(520,520)],[[(488,548),(502,464)],[(504,532),(548,486)],[(516,524),(558,536)]])
    polyline([(459,614),(497,542),(528,514)],6,hx("#FFE7A6"))

    # gift under head: body 168x132 center (360,814) rot -4deg, dented lid slab 28px
    gift=hx("#1F8A70"); coral=hx("#E4574C")
    gbody=rot_pts(360,814,168,132,-0.07)
    fill_poly(gbody,gift); outline_poly(gbody,8,ESP)
    lid=[(278,762),(300,754),(350,782),(422,756),(444,766),(444,794),(278,790)]
    fill_poly(lid,hx("#176B58")); outline_poly(lid,7,ESP)
    thick_line((360,782),(360,872),16,cream)
    for (x1,y1,x2,y2) in [(330,790,322,820),(352,792,352,826),(376,790,386,820)]:
        thick_line((x1,y1),(x2,y2),5,hx("#145C4C"))

    # head enlarged 200x156 center (370,692), tilted 10deg nose-down, chin to y770 over the lid
    fill_ellipse(370,692,100,78,base,255,0.17)
    ellipse_outline(370,692,100,78,9,ESP,255,0.17)
    # cheek-squash bulge under the eye overhanging the lid edge
    fill_ellipse(330,756,42,20,base,255,0.17)
    polyline(arc_pts(330,756,42,20,math.pi*0.1,math.pi*0.95,20),7,ESP)
    # ear flop left
    fill_ellipse(288,646,34,16,shadow,255,-0.5); ellipse_outline(288,646,34,16,5,ESP,255,-0.5)
    # muzzle
    fill_ellipse(310,724,48,34,cream2); ellipse_outline(310,724,48,34,5,ESP)
    # nose glow tightened r40 at 25% + nose
    fill_circle(272,714,40,hx("#FF6B57"),64)
    fill_circle(272,714,30,hx("#EF443F")); circle_outline(272,714,30,6,ESP)
    fill_circle(262,704,8,hx("#FFD5C4"))
    # heavy closed eye: downward U lid arc (322,656)-(386,656) bottom (354,676), 12px stroke,
    # three short lashes on the outer (left) edge only, angled down-left
    polyline(arc_pts(354,656,32,20,0,math.pi,24),12,ESP)
    thick_line((324,660),(313,670),6,ESP); thick_line((332,669),(322,680),6,ESP); thick_line((343,674),(335,686),6,ESP)
    # relaxed brow
    thick_line((320,636),(386,634),8,shadow)
    # slack mouth + blush
    arc(318,742,12,6,math.pi*0.1,math.pi*0.9,5,ESP)
    fill_ellipse(392,714,14,8,hx("#E89B7A"),120)

    # bow at lid right-front corner, knot (436,776): shifted right/down so loops clear the cheek bulge
    fill_ellipse(452,742,19,27,coral,255,-0.35); ellipse_outline(452,742,19,27,6,ESP,255,-0.35)
    fill_ellipse(464,798,23,10,coral,255,0.14); ellipse_outline(464,798,23,10,6,ESP,255,0.14)
    polyline([(444,768),(460,740),(474,722)],17,coral)
    polyline([(444,786),(454,814),(462,838)],17,coral)
    polyline([(444,768),(460,740),(474,722)],5,hx("#FF8A7A"))
    fill_circle(436,776,12,coral); circle_outline(436,776,12,5,ESP)
    fill_circle(432,772,4,hx("#FF8A7A"))

    # santa hat on reindeer (crooked, eye uncovered); pom (408,540) r22, >=14px clear of collar strap top
    hatcone=[(312,630),(428,644),(436,580),(420,554),(356,566),(322,600)]
    fill_poly(hatcone,hx("#D93632")); outline_poly(hatcone,6,ESP)
    thick_line((316,628),(430,642),22,cream)
    polyline([(316,618),(430,632)],5,ESP); polyline([(316,638),(430,652)],5,ESP)
    fill_circle(408,540,22,cream); circle_outline(408,540,22,8,ESP)

    # ---- HARNESS (half on: collar buckled, girth loose with open hook) ----
    goldh=hx("#F6BE45"); champ=hx("#F4E6C8")
    # (sleigh trace drawn earlier, behind antlers/hat/head; collar strap covers its collar end)
    def strap(pts):
        polyline(pts,38,ESP); polyline(pts,30,goldh)
        polyline([(x+9,y-4) for x,y in pts],5,hx("#FFE39A"))
        polyline([(x-10,y+3) for x,y in pts],6,hx("#C9862A"))
    # loose girth strap first (behind collar buckle zone), soft navy drop shadow
    loose=[(560,580),(596,680),(606,775),(612,850)]
    polyline([(x+10,y+8) for x,y in loose],30,NAVY,76)
    strap(loose)
    for hy in (782,804,826,844):
        fill_circle(610,hy,4,ESP)
    # collar strap: one continuous band wrapping the shoulder, under chest behind belly shadow
    collar=[(466,568),(548,570),(540,618),(528,660),(512,706),(492,748)]
    strap(collar)
    fill_ellipse(500,752,40,14,shadow,140)
    # buckle at (528,660) rotated 18deg: frame 80x100 with 20px bars, opening 40x60, strap crossing it
    brot=0.31
    frame=rot_pts(528,660,80,100,brot)
    fill_poly(frame,champ); outline_poly(frame,8,ESP)
    outline_poly(rot_pts(528,660,60,80,brot),4,hx("#FFF6E0"))
    opening=rot_pts(528,660,40,60,brot)
    fill_poly(opening,hx("#C9862A"))
    fill_poly(rot_pts(528,660,30,60,brot),goldh)
    polyline([(x-10,y+3) for x,y in [(540,618),(528,660),(512,706)]],6,hx("#C9862A"))
    outline_poly(opening,5,ESP)
    # prong: from top bar through opening into notch on bottom bar
    cr=math.cos(brot); sr=math.sin(brot)
    def bp(dx,dy): return (528+dx*cr-dy*sr, 660+dx*sr+dy*cr)
    thick_line(bp(0,-42),bp(0,40),24,ESP); thick_line(bp(0,-42),bp(0,40),12,hx("#FFE39A"))
    fill_poly(rot_pts(bp(0,40)[0],bp(0,40)[1],14,10,brot),ESP)
    # keeper + strap tail with rounded tip and four punched holes
    keep=rot_pts(bp(0,62)[0],bp(0,62)[1],46,18,brot)
    fill_poly(keep,goldh); outline_poly(keep,5,ESP)
    tail=[bp(0,50),bp(0,96),bp(0,116),(498,798),(494,824)]
    polyline(tail,36,ESP); polyline(tail,28,goldh)
    for dy in (78,90,102,112):
        px,py=bp(0,dy); fill_circle(px,py,4,ESP)
    # tail tip tucks behind the front leg + belly shadow (bow occupies the gift corner)
    polyline([(488,816),(496,856)],44,base)
    fill_ellipse(500,864,31,20,ESP)
    fill_poly([(496,884),(504,884),(500,870)],hx("#DCE8FA"))
    arc(500,864,24,13,math.pi*1.15,math.pi*1.7,6,hx("#8A6A55"))
    fill_ellipse(500,822,24,11,shadow,100)
    # open C-hook at loose end: 240deg arc, outer r42, 16px band, gap facing lower-left
    hook=arc_pts(612,886,34,34,math.radians(195),math.radians(195+240),40)
    polyline(hook,24,ESP); polyline(hook,16,champ)
    hx0,hy0=hook[0]
    thick_line((hx0,hy0),(hx0-30,hy0-26),20,ESP); thick_line((hx0,hy0),(hx0-30,hy0-26),12,champ)
    fill_ellipse(612,928,20,8,hx("#F7F2E8"))

    # sleep bubbles (no connecting line): three, nostril-anchored, clear of the sleigh backrest
    def bubble(cx,cy,r):
        fill_circle(cx,cy,r,hx("#9BD9F2")); fill_circle(cx,cy-r*0.25,r*0.8,hx("#DFF6FF"),120)
        circle_outline(cx,cy,r,8,NAVY)
        arc(cx-r*0.2,cy-r*0.15,r*0.55,r*0.55,math.pi*0.9,math.pi*1.6,6,hx("#FFFFFF"))
    bubble(292,698,8); bubble(274,662,16); bubble(276,592,32)

    # foreground drift + 6 snowflakes outside the story zone
    fill_poly([(0,975),(250,955),(520,972),(800,958),(1024,975),(1024,1024),(0,1024)],hx("#F7F2E8"))
    fl=hx("#F8F1E3")
    for (x,y,r) in [(150,220,6),(520,200,5),(700,420,6),(960,180,5),(760,920,6)]:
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
