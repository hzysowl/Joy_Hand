"""Finger2 r1.1, dimensions mm. Rebuild with Python 3.12 and cadquery 2.7.
+Z is out of the drawing, parallel to the guitar string. +Y is up.
The A (finger) motor rides the B (lift) rocker. Servo solids are clearance
envelopes, not parts to print. All pivots rotate around +Z. No splines printed.
"""
from math import sqrt,cos,sin,radians,atan2,pi,hypot,degrees
from pathlib import Path
import cadquery as cq
ROOT=Path(__file__).resolve().parent.parent
CAD=ROOT/'CAD'
STL=ROOT/'STL'
STL.mkdir(exist_ok=True)
D=4.30                    # FDM M4 pivot clearance
PILOT=1.65                # 2 mm plastic threading screws: test first
WX,WY=24.0,13.4            # FS90 case window
EAR_PITCH=27.3             # near 27 nominal, 0.15 extra each side
OFFSET=5.35                # estimated shaft offset; real units vary
S=(38.,10.)
B=(52.,55.)
P=(86.,0.)
H=(62.,16.)
def box(x,y,z,w,h,t):
    return cq.Workplane('XY',origin=(x,y,z)).box(w,h,t,centered=(True,True,False))
def disk(x,y,z,d,t):
    return cq.Workplane('XY',origin=(x,y,z)).circle(d/2).extrude(t)
def drill(w,pts,d):
    return w.cut(cq.Workplane('XY',origin=(0,0,-35)).pushPoints(pts).circle(d/2).extrude(100))
def poly(pts,z,h):
    return cq.Workplane('XY',origin=(0,0,z)).polyline(pts).close().extrude(h)
def window(w,s):
    x,y=s[0]-OFFSET,s[1]
    return drill(w.cut(box(x,y,-9,WX,WY,45)),[(x+side*EAR_PITCH/2,y) for side in (-1,1)],PILOT)
def hinge(w,p):
    return w.rotate((0,0,0),(0,0,1),p)
def at(w,p,a):
    x,y=p
    return w.rotate((x,y,0),(x,y,1),a)
def link_b(w,b):return hinge(w,b)
def link_a(w,a,b):return hinge(at(w,P,a),b)
def rot(p,a):
    c,s=cos(radians(a)),sin(radians(a)); x,y=p
    return x*c-y*s,x*s+y*c
def add(p,q):return p[0]+q[0],p[1]+q[1]
def qpoint(p,a,b):return rot(add(P,rot(p,a)),b)
def dist(p,q):return hypot(p[0]-q[0],p[1]-q[1])
def horn_end(s,deg,r=10):
    return add(s,rot((r,0.),deg))
def nominal_horns(a,b,r=10):
    # Simplified in-plane inverse kinematics for a taut straight line.
    # Real tie points, arm hole radius, spline index, backlash must be calibrated.
    def solve(s, anchor0,anchor,mid):
        length=dist(horn_end(s,mid,r),anchor0)
        l,h=-45,45
        for i in range(46):
            t=(l+h)/2
            diff=dist(horn_end(s,mid+t,r),anchor)-length
            if diff>0:h=t
            else:l=t
        return (l+h)/2
    return (solve(S,qpoint((0,20),0,0),qpoint((0,20),a,0),90),
            solve(B,rot(H,2.5),rot(H,b),0))
# Rigid plate, rear at z=0. Raised stops are part of the print.
base=poly([(-44,-18),(11,-18),(11,34),(71,34),(71,83),(-44,83)],0,5)
base=window(base,B)
base=drill(drill(base,[(0,0)],D),[(-20,42)],2.6)
base=drill(base,[(x,y) for x in (-35,-5) for y in (52,73)],5.6)
for y in (8.5,-11.8):base=base.union(disk(-32,y,5,7,9))
# Rocker, rear at z=8. Main plate bridges the two pivot centres.
arm=poly([(-40,-5),(-8,-5),(0,-12),(19,-16),(66,-16),(72,-31),
          (102,-31),(102,10),(71,10),(69,22),(12,22),(3,10),(-8,5),(-40,5)],8,5)
arm=window(arm,S)
arm=drill(arm,[(0,0),P],D)
arm=drill(arm,[(-20,0),H,(39,-10)],2.6)
for x in [75.85,96.15]:arm=arm.union(disk(x,-25,13,6,15))
# Blade designed in a local frame, X distal, +Y dorsal. Output is mirrored for a rightward pluck.
seam=53+sqrt(64-9)
def arc(a):return 53+8*cos(radians(a)),1+8*sin(radians(a))
bone=(cq.Workplane('XY').moveTo(-21,-4).lineTo(43,-4).lineTo(seam,-2)
      .threePointArc((61,1),arc(40)).lineTo(53,6.15).lineTo(35,4)
      .lineTo(-21,4).threePointArc((-25,0),(-21,-4)).close().extrude(9))
bone=bone.union(disk(0,0,0,13,9))
bone=drill(drill(bone,[(0,0)],D),[(-20,0),(14,0)],2.4)
pad=(cq.Workplane('XY').moveTo(43,-4).lineTo(seam,-2)
     .threePointArc(arc(-52),(53,-7)).threePointArc((48,-6.3),(43,-4))
     .close().extrude(9))
def blade(w):return hinge(w,-90).mirror('YZ').translate((86,0,18))
bone,pad=blade(bone),blade(pad)
sp3=drill(disk(0,0,5,10,3),[(0,0)],4.45)
sp5=drill(disk(86,0,13,10,5),[P],4.45)
gauge=window(box(0,0,0,54,26,5), (OFFSET,0))
gauge=drill(gauge,[(-22,0),(22,0)],D)
gauge=drill(gauge,[(-27,-13)],5)
def motor(s,z):
    # Model a conservative casing, ears and an approximate round output boss.
    x,y=s; cx=x-OFFSET
    m=box(cx,y,z-16.4,23.2,12.5,23)
    for sign in (-1,1):
        ear=box(cx+sign*13.95,y,z,4.7,11.8,2.4)
        m=m.union(ear)
    m=drill(m,[(cx+side*13.5,y) for side in (-1,1)],2.15)
    m=m.union(disk(x,y,z+6.6,11.5,2.1))
    return m.union(disk(x,y,z+8.7,4.8,2.2))
def horn(s,z):
    x,y=s
    m=disk(x,y,z+9.1,7.0,2.9).union(box(x+6,y,z+10.4,12,4.4,1.6)).union(disk(x+12,y,z+10.4,4.4,1.6))
    return drill(drill(m,[s],4.9),[(x+10,y)],1.5)
mb,ma=motor(B,5),motor(S,13)
hb,ha=horn(B,5),horn(S,13)
cbase='#345366';carm='#2d897e';cbone='#eadbb7';cpad='#e7964a';csp='#dfa342'
parts=[('01_frame',base,cbase),('02_lift',arm,carm),('03_finger',bone,cbone),('04_pad',pad,cpad),
       ('05_O_spacer_3',sp3,csp),('06_P_spacer_5',sp5,csp)]
def transformed(a,b):
    da,db=nominal_horns(a,b)
    return [base,hinge(arm,b),link_a(bone,a,b),link_a(pad,a,b),sp3,hinge(sp5,b),
            mb,at(hb,B,db),hinge(ma,b),hinge(at(ha,S,90+da),b)]
def export():
    for name,w,col in [('00_coupon',gauge,'')]+parts:
        bb=w.val().BoundingBox()
        assert len(w.solids().vals())==1 and w.val().isValid()
        print(name,*[round(u,2) for u in (bb.xlen,bb.ylen,bb.zlen)],'mm',round(w.val().Volume()/1000,2),'cc')
        p=w.translate((-bb.xmin,-bb.ymin,-bb.zmin))
        cq.exporters.export(p,str(STL/(name+'.stl')),tolerance=.015,angularTolerance=.07)
    extras=[('REF_B_FS90',mb,'#29303b'),('REF_B_horn',hb,'#db8b17'),
            ('REF_A_FS90',ma,'#29303b'),('REF_A_horn',ha,'#b04942')]
    asm=cq.Assembly(name='Finger2')
    for (name,_,col),shape in zip(parts+extras,transformed(0,2.5)):
        asm.add(shape,name=name,color=cq.Color(col))
    asm.export(str(CAD/'assembly.step'))
if __name__=='__main__':export()
