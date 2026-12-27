"""Permanent pad + polished nail test finger, dimensions mm. CadQuery 2.7.0.
Run from a copy: python build.py . Only STL files are needed for printing.
Assembly X points to the tip, +Y is dorsal, Z is along the pivot and test string.
"""
import cadquery as cq
from math import sqrt, sin, cos, radians
from pathlib import Path
out=Path(__file__).resolve().parent
T=9.0                      # printed thickness
PIN=3.50                   # nominal hole for smooth 3 mm shaft
GAP=T+1.2
EAR=4.
A=GAP/2+EAR
SEAM=53+sqrt(8**2-3**2)
def circle(a):
    t=radians(a)
    return (53+8*cos(t),1+8*sin(t))
def bore(part,pts,d):
    cutter=cq.Workplane("XY",origin=(0,0,-25)).pushPoints(pts).circle(d/2).extrude(50)
    return part.cut(cutter)
def centered(w,t):
    return w.extrude(t).translate((0,0,-t/2))

# A short integral nail shares its 8 mm radius with the front of the pad.
profile=(cq.Workplane('XY').moveTo(-21,-4).lineTo(43,-4).lineTo(SEAM,-2)
         .threePointArc((61,1),circle(40)).lineTo(53,6.15)
         .lineTo(35,4).lineTo(-21,4).threePointArc((-25,0),(-21,-4)).close())
bone=centered(profile,T).union(centered(cq.Workplane('XY').circle(6.5),T))
bone=bore(bone,[(0,0)],PIN)
bone=bore(bone,[(-20,0),(-14,0)],2.4)
shape=(cq.Workplane('XY').moveTo(43,-4).lineTo(SEAM,-2)
       .threePointArc(circle(-52),(53,-7))
       .threePointArc((48,-6.3),(43,-4)).close())
pad=centered(shape,T)
# Ears start at y=-9, merge into an upper bridge y=14..20.
fork=cq.Workplane('XY').box(22,6,2*A).translate((0,17,0))
for sign in [-1,1]:
    cheek=cq.Workplane('XY').box(22,23,EAR).translate((0,2.5,sign*(GAP/2+EAR/2)))
    fork=fork.union(cheek)
fork=bore(fork,[(0,0)],PIN)
for x in (-7,7):
    tap=cq.Workplane('XZ',origin=(x,25,0)).circle(1.8).extrude(14)
    fork=fork.cut(tap)
gauge=cq.Workplane('XY').box(36,11,3).translate((0,0,1.5))
for x,d in zip((-12,-4,4,12),(3.2,3.4,3.6,3.8)):
    gauge=bore(gauge,[(x,0)],d)
gauge=bore(gauge,[(-18,-5.5)],4)
parts=[('01_bone_nail',bone,'#296361'),('02_pad',pad,'#e3994b'),('03_fork',fork,'#65849d')]
assembly=cq.Assembly(name='string_finger')
def export(stem,p):
    assert p.val().isValid() and len(p.solids().vals())==1
    b=p.val().BoundingBox()
    print(stem, [round(t,3) for t in [b.xlen,b.ylen,b.zlen]], round(p.val().Volume(),2))
    cq.exporters.export(p,str(out/(stem+'.stl')),tolerance=.015,angularTolerance=.07)
for name,p,col in parts:
    assembly.add(p,name=name,color=cq.Color(col))
    # Orient for direct FDM slicing. All printed bodies sit on z=0.
    printable=p.rotate((0,0,0),(1,0,0),-90).translate((0,0,20)) if name=='03_fork' else p.translate((0,0,T/2))
    assert abs(printable.val().BoundingBox().zmin)<1e-5
    export(name,printable)
export('00_pin_gauge',gauge)
assembly.export(str(out/'finger.step'))
def overlap(p,q):
    return sum(obj.Volume() for obj in p.intersect(q).solids().vals())
assert overlap(bone,pad)<1e-6
for a in range(-15,16):
    for obj in (bone,pad):
        assert overlap(obj.rotate((0,0,0),(0,0,1),a),fork)<1e-6
print('No positive-volume overlap, unloaded rigid parts, -15 to +15 deg in 1 deg increments.')
