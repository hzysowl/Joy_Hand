"""Joy Hand ORCA Dual 0.2, mm. ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0.
Board coordinates U,V,W = old Z, X, Y+40. Motors, sensors and board: original
interface envelopes, not vendor CAD. See docs/ASSEMBLY.md before printing.
"""
import sys, csv, math
from pathlib import Path
import cadquery as cq
ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT.parent/'ORCA_PIP'
sys.path.insert(0,str(OLD/'CAD'))
import build as old

M=-222.0      # motor axis U
F=-154.0      # force roller U
V=23.8        # roller pitch line V, assumes wire pitch radius 5.8
R=7.8         # spool core; R effective = 8.0 for 0.40 mm line
ARM=6.0       # factory horn pair pitch radius
def box(x1,x2,y1,y2,z1,z2):
    return cq.Solid.makeBox(x2-x1,y2-y1,z2-z1,(x1,y1,z1))
def cyl(x,y,z,Z,r):
    return cq.Solid.makeCylinder(r,Z-z,(x,y,z))
def yhole(x,y,Y,z,r):
    return cq.Solid.makeCylinder(r,Y-y,(x,y,z),(0,1,0))
def zholes(b,pts,d):
    for x,y in pts:b=b.cut(cyl(x,y,-60,120,d/2))
    return b
def rounded(w,r):
    return cq.Workplane(obj=w).edges('|Z').fillet(r).val()
def one(w):
    w=w.clean()
    assert w.isValid() and len(w.Solids())==1
    return w.Solids()[0]
def shift(w,x=0,y=0,z=0):
    return w.translate((x,y,z))
def reflect(w,s):
    return w if s==1 else w.mirror('XZ')
def ring(x,y,z,h,D,d):
    return cyl(x,y,z,z+h,D/2).cut(cyl(x,y,z-1,z+h+1,d/2))
def post(x,y,h,d=13):
    return one(ring(x,y,0,h,d,4.6))
def rotate(w,axis,a):
    return w.rotate((0,0,0),axis,a)
def frame(w):
    return shift(rotate(w,(1,1,1),120),z=40)
def ip_rot(w,q): return rotate(w,(0,0,1),q)
def spool():
    d=cyl(0,0,0,1.35,10.2).fuse(cyl(0,0,1.25,4.75,R),cyl(0,0,4.65,6,10.2))
    d=d.cut(cyl(0,0,-1,7,2.55),cyl(0,0,-1,1.00,3.22))
    # Two pilot holes for screws driven through the back of the stock disk.
    for x in (-ARM,ARM): d=d.cut(cyl(x,0,-1,5.25,.57))
    d=d.cut(yhole(0,4.3,12,3,.78),cyl(0,4.95,2.15,7,1.0))
    return one(d)
def window(w,x,y):
    w=w.cut(box(x-12.10,x+12.10,y-6.55,y+6.55,-5,40))
    return zholes(w,[(x-14.25,y),(x+14.25,y)],1.5)
motor_pts=[(u,v) for u in (-245,-210) for v in (-41,41)]
finger_pts=[(u,v) for u in (-40,-22) for v in (-26,26)]
stop_pts=[(16.5,27.72),(16.5,-27.72)]
bridge_pts=[(0,40),(0,-40)]
def deck():
    b=rounded(box(-251,-204,-48,48,19,25),3)
    for s in (-1,1):b=window(b,M-5.7,s*26)
    return one(zholes(b,motor_pts,4.6))
def gauge():
    # Test shell / ear fit and find a matching pair of holes on an 18 mm horn.
    b=rounded(box(-22,38,-12,12,0,4),2)
    b=window(b,-4,0)
    b=b.cut(cyl(25,0,3.1,6,9.25))
    b=zholes(b,[(25-ARM,0),(25+ARM,0)],1.55)
    b=zholes(b,[(25,0)],6.45)
    return one(b)
def roller(x,v):
    # Envelope without groove. Actual groove pitch radius must be measured.
    return one(ring(x,v,38,4,13,4))
def station():
    # M4 bolt from under board. Metallic precision spacer 2 mm under the inner race.
    return one(rounded(box(F-31.5,F+31.5,V-7,V+7,0,5),2)
        .fuse(cyl(F-24,V,4,36,6.5),cyl(F+24,V,4,36,6.5))
        .cut(cyl(F-24,V,-2,40,2.3),cyl(F+24,V,-2,40,2.3)))
def fixed():
    x=F-40
    b=rounded(box(x-14,x+14,53,76,0,6),2)
    b=b.fuse(box(x-6,x+6,53,60,4,49),box(x-3,x+3,52,54,33,47))
    for h in (37,43): b=b.cut(yhole(x,48,65,h,1.65))
    return one(zholes(b,[(x-9,68),(x+9,68)],4.6))
def fork():
    # Supported 4 mm idler axle in double shear, gap 12 mm.
    b=box(F-3,F+3,40,46,30,50)
    for z in (30,46): b=b.fuse(box(F-6,F+6,17,44,z,z+4))
    for z in (37,43): b=b.cut(yhole(F,36,50,z,1.65))
    return one(zholes(b,[(F,V)],4.25))
def beam():
    # rectangular keep-out, conservative except the two bolt end faces
    b=box(F-43.5,F+3.5,46,52,34,46)
    for x in (F-40,F):
        for z in (37,43):b=b.cut(yhole(x,45,53,z,1.6 if x<F else 1.5))
    return one(b)
def magnet_arm():
    # Seats on the existing 02_IP_lever bar, outside the original IP shell.
    b=rounded(box(-6,18,-14,14,51,55),2)
    for v in (-10.5,10.5):b=b.fuse(box(12.3,17.7,v-2.35,v+2.35,44,52))
    b=b.cut(cyl(0,0,53,57,3.15))
    return one(zholes(b,[(15,-10.5),(15,10.5)],2.2))
def bridge():
    b=rounded(box(-14,14,-46,46,56,59),3)
    b=zholes(b,bridge_pts,4.6).cut(cyl(0,0,53,65,8.1))
    # two pairs of slots for 1.8 mm straps; board is centered optically
    for x in [-9.5,9.5]:
        for v in [-14,14]:b=b.cut(box(x-1.6,x+1.6,v-1.1,v+1.1,54,61))
    return one(b)
def servo(v):
    # Origin = output shaft; 16.8 below tab, boss 8.45 above, pin 3.2.
    x=M-5.7
    b=box(x-11.65,x+11.65,v-6.05,v+6.05,8.2,29.65)
    b=b.fuse(box(x-16.25,x+16.25,v-5.50,v+5.50,25,26.6),
             cyl(M,v,28,33.45,5.9),cyl(M,v,33,36.65,2.02))
    return one(zholes(b,[(x-14.25,v),(x+14.25,v)],2.0))
def horn(v):
    # Face position is an assembly target with optional height adjustment.
    return one(cyl(M,v,35.5,37,9).fuse(cyl(M,v,33.5,37.6,2.95))
        .cut(cyl(M,v,32,36.7,2.08),cyl(M,v,35.5,38,1.1)))
def board_points():
    a=[('PP',p) for p in finger_pts]+[('MOTOR',p) for p in motor_pts]+[('AS5600',p) for p in bridge_pts]+[('STOP',p) for p in stop_pts]
    for s in (1,-1):
        a += [('LOAD', (F-40+x,s*68)) for x in [-9,9]]
        a += [('ROLLER',(F+x,s*V)) for x in [-24,24]]
    return a
def assembly():
    a=[]
    def put(name,w,col,kind='fixed',stl='',ori='flat'):
        a.append((name,one(w),col,kind,stl,ori))
    navy='#235568';green='#298677';g='#f1b760';steel='#9aaab1';dark='#293d49'
    put('REF_board',zholes(box(-270,70,-80,80,-12,0),[p for _,p in board_points()],4.6),'#e1e6dd','board')
    put('01_PP',frame(old.platform()),navy)
    put('02_IP',frame(old.distal()),g,'joint')
    for i,y in enumerate([-5.52,5.52]):put('REF_pip_brg'+str(i),frame(old.bearing(y)),steel)
    for i,(x,y) in enumerate(stop_pts):put('stop'+str(i),post(x,y,48,10),g,'fixed','20_stop')
    put('deck',deck(),green,'fixed','10_deck')
    for stem,pts,h,num in [('deck',motor_pts,19,'11'),('finger',finger_pts,24,'12'),('bridge',bridge_pts,56,'13')]:
        for i,(x,y) in enumerate(pts):put(stem+'_post'+str(i),post(x,y,h),navy,'fixed',num+'_post_'+str(h))
    for s,L in [(1,'A'),(-1,'B')]:
        v=26*s
        put('REF_motor_'+L,servo(v),dark)
        put('REF_horn_'+L,horn(v),steel,'hub'+L)
        # line hole initially points outwards so each wire follows half a turn.
        put('drum_'+L,shift(rotate(spool(),(0,0,1),0 if s==1 else 180),M,v,37),
            '#ee6346' if s==1 else '#337db2','hub'+L,'14_spool')
        put('idlers_'+L,reflect(station(),s),navy,'fixed','15_idlers')
        put('support_'+L,reflect(fixed(),s),green,'fixed','16_load_mount')
        put('REF_TAL221_'+L,reflect(beam(),s),steel)
        put('free_fork_'+L,reflect(fork(),s),g,'fixed','17_fork','side')
        for j,d in enumerate((-24,0,24)):
            u=F+d;y=V*s
            put('REF_roller_'+L+str(j),roller(u,y),dark)
            put('REF_lower_'+L+str(j),ring(u,y,34 if not d else 36,4 if not d else 2,6,4.15),steel)
            put('REF_upper_'+L+str(j),ring(u,y,42,4 if not d else 2,6,4.15),steel)
    put('flag',magnet_arm(),g,'joint','18_magnet','flip')
    put('REF_magnet',cyl(0,0,53,56,3),steel,'joint')
    put('bridge',bridge(),green,'fixed','19_bridge')
    put('REF_AS5600',box(-11.5,11.5,-11.5,11.5,59,60.6),'#337aba')
    put('REF_chip',box(-2.6,2.6,-3.1,3.1,57.25,59),dark)
    return a
def orientation(w,ori):
    if ori=='side':w=rotate(w,(0,1,0),90)
    if ori=='flip':w=rotate(w,(1,0,0),180)
    bb=w.BoundingBox()
    return shift(w,-bb.xmin,-bb.ymin,-bb.zmin)
def build():
    ass=cq.Assembly(name='Joy_ORCA_Dual')
    parts={'09_coupon':(gauge(),'flat',1)}
    for name,w,c,kind,key,ori in assembly():
        ass.add(w,name=name,color=cq.Color(c))
        if key:parts[key]=(*parts[key][:2],parts[key][2]+1) if key in parts else (w,ori,1)
    ass.export(str(ROOT/'CAD/dual.step'))
    with (ROOT/'CAD/print.csv').open('w') as out:
        print('part,qty,length_mm,width_mm,height_mm',file=out)
        for key,(w,ori,n) in parts.items():
            obj=orientation(w,ori)
            obj.exportStl(str(ROOT/'STL'/(key+'.stl')),tolerance=.012,angularTolerance=.085,relative=False)
            b=obj.BoundingBox()
            print(key,n,*(round(l,2) for l in (b.xlen,b.ylen,b.zlen)),sep=',',file=out)
    with (ROOT/'CAD/drill.csv').open('w') as out:
        print('station,U_mm,V_mm,from_left_mm,from_bottom_mm,hole_mm',file=out)
        for k,(x,y) in board_points():print(k,x,y,x+270,round(y+80,2),4.6,sep=',',file=out)
if __name__=='__main__':build()
