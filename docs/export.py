import sys,os
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'Finger2'/'CAD'))
from build import *
import json
def run(view):
    data=[]
    def obj(w,col,delta=0):
        v,f=w.val().tessellate(.015,.075)
        data.append(([(p.x,p.y,p.z+delta) for p in v], f, col))
    def wire(p,q,col,r):
        start=cq.Vector(*p)
        diff=cq.Vector(*q)-start
        obj(cq.Workplane(obj=cq.Solid.makeCylinder(r,diff.Length,start,diff.normalized())),col)
    a,b=0,2.5
    E=view=='exp'
    ds=([0,46,95,95,23,70,0,0,46,46] if E else [0]*10)
    for i,(w,c,d) in enumerate(zip(transformed(a,b),[cbase,carm,cbone,cpad,csp,csp,'#3f494d','#e6a535','#3f494d','#cf4e35'],ds)):
        obj(w,c,d)
    def v(x,y,z):return (*rot((x,y),b),z)
    if not E:
        for x,y,z0,z1 in [(0,0,0,13),(*rot(P,b),8,27)]:
            obj(disk(x,y,z0-4,4,z1+4-z0).union(disk(x,y,z1,7,3.3)),'#83959c')
            obj(cq.Workplane('XY',origin=(x,y,z1+3.3)).polygon(6,3.3).extrude(.10),'#233f45')
        for s,z in [(B,5),(rot(S,b),13)]:
            for side in (-1,1):
                pt=(B[0]-OFFSET+side*13.65,55) if z==5 else rot((38-OFFSET+side*13.65,10),b)
                obj(disk(*pt,z+2.4,3.55,1.2),'#a6b3b8')
        wire(v(38,20,25.4),v(86,20,27.5),'#e24320',.68)
        wire((62,55,17.4),v(62,16,13.5),'#f6b427',.72)
        wire(v(39,-10,13.6),v(86,-14,18.5),'#945aaf',.85)
        wire((-20,42,5.6),v(-20,0,7.6),'#945aaf',.85)
    else:
        for p in [(0,0,-5),(*rot(P,b),47)]:
            for z in range(p[2],p[2]+(75 if p[2]<0 else 90),5):
                wire((*p[:2],z),(*p[:2],z+2.8),'#889898',.43)
    json.dump(data,open(view+'.json','w'))
for g in ['iso','exp']:run(g)
