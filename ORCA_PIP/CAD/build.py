"""Joy Hand PIP bench 0.1, mm. ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0.
Changes, original files and terms in ../NOTICE.md. Right index, Base v2.
Frame: original ORCA axes, translated so PIP is (0,0,0), Y up, Z distal.
"""
from pathlib import Path
import cadquery as cq
ROOT=Path(__file__).resolve().parents[1]
def component(name):
    return cq.importers.importStep(str(ROOT/'upstream'/('I-'+name+'.step'))).solids().val()
def block(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,(x0,y0,z0))
def vhole(x,z,r,y0=-30,y1=30):
    return cq.Solid.makeCylinder(r,y1-y0,(x,y0,z),(0,1,0))
def longitudinal(x,z0,z1,r):
    return cq.Solid.makeCylinder(r,z1-z0,(x,0,z0),(0,0,1))
def fillet_y(obj,r):
    return cq.Workplane(obj=obj).edges('|Y').fillet(r).val()
def solid(w):
    w=w.clean()
    assert w.isValid() and len(w.Solids())==1
    return w.Solids()[0]
def pp_features():
    # Retain the factory joint socket. The proximal end is now fixed to a board.
    add=[fillet_y(block(-34,34,-16,-11,-49,-13),3),block(-8.5,7.0,-12,-3.4,-43,-14)]
    sub=[vhole(x,z,2.3) for x in (-26,26) for z in (-40,-22)]
    return add,sub
def ip_features():
    # Opposing arms, center of axial bore at x=+/-18; transverse test hole at z=30.
    add=[block(-20,20,-4,4,12,18),block(-7,7,-6.6,6.6,25,35)]
    sub=[vhole(0,30,1.25)]
    for x in (-18,18):
        add.append(block(x-3.5,x+3.5,-4,4,0,18))
        sub.extend([longitudinal(x,-1,19,1.15),
                    cq.Solid.makeCone(1.9,1.15,1.0,(x,0,0),(0,0,1))])
    return add,sub
def cad_part(name,delta,fs):
    w=component(name).translate(delta)
    add,sub=fs
    for a in add:w=w.fuse(a)
    for b in sub:w=w.cut(b)
    return solid(w)
def platform():return cad_part('PP',(-1.5,0,-37),pp_features())
def distal():return cad_part('IP',(0,0,0),ip_features())
def native_mesh(name,delta,fs,out,cad_volume):
    # Use the manufacturer's closed STL as the tessellation of the original body.
    # Re-tessellating the original trimmed tip from STEP can leave open edges.
    import trimesh as tm
    import numpy as np
    def mesh(shape):
        verts,faces=shape.tessellate(.008,.07)
        obj=tm.Trimesh([v.toTuple() for v in verts],faces,validate=True)
        assert obj.is_volume
        return obj
    body=tm.load_mesh(ROOT/'upstream'/('I-'+name+'.stl'),validate=True)
    body.apply_translation(delta)
    add,sub=fs
    m=tm.boolean.union([body]+[mesh(a) for a in add],engine='manifold')
    for q in sub:m=tm.boolean.difference([m,mesh(q)],engine='manifold')
    m.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    m.apply_translation(-m.bounds[0])
    assert m.is_volume and m.body_count==1 and abs(m.volume-cad_volume)<.002*cad_volume
    m.export(out)
def bar():
    b=fillet_y(block(-36,36,-16,10,-188,-172),2)
    for x in (-18,18):b=b.cut(longitudinal(x,-190,-170,2.35))
    for x in (-29,29,0):b=b.cut(vhole(x,-180,2.3))
    return solid(b)
def coupon():
    p=fillet_y(block(-24,24,-16,-10,-11,11),2)
    for x,r in zip([-16,0,16],[1.90,1.95,2.00]):
        p=p.fuse(vhole(x,-5,r,-11,-6.85)).cut(vhole(x,5,r+2.175))
    # corner index nearest smallest trial post
    return solid(p.cut(vhole(-21,-8,1.3)))
def bearing(y):
    return vhole(0,0,4,y-1.5,y+1.5).cut(vhole(0,0,2,y-2,y+2))
def parts():
    return {'00_fit':coupon(),'01_PP_fixed':platform(),'02_IP_lever':distal(),'03_tension_bar':bar()}
def for_print(w):
    b=w.rotate((0,0,0),(1,0,0),90)
    bb=b.BoundingBox()
    return b.translate((-bb.xmin,-bb.ymin,-bb.zmin))
def build():
    ps=parts()
    for name,w in ps.items():
        # +90 about X places -Y face on bed. IP requires local supports.
        s=for_print(w)
        b=s.BoundingBox()
        print(name,*(round(x,2) for x in [b.xlen,b.ylen,b.zlen,s.Volume()]),flush=True)
        out=ROOT/'STL'/(name+'.stl')
        if name.startswith('01'):native_mesh('PP',(-1.5,0,-37),pp_features(),out,s.Volume())
        elif name.startswith('02'):native_mesh('IP',(0,0,0),ip_features(),out,s.Volume())
        else:cq.exporters.export(s,str(out),tolerance=.015,angularTolerance=.08)
    assembly=cq.Assembly(name="Joy_ORCA_PIP")
    for (n,s),color in zip(list(ps.items())[1:],['#205666','#dba247','#458778']):
        assembly.add(s,name=n,color=cq.Color(color))
    for i,y in enumerate([-5.52,5.52]):
        assembly.add(bearing(y),name='REF_MR84_'+str(i),color=cq.Color('#a1aead'))
    assembly.export(str(ROOT/'CAD'/'bench.step'))
if __name__=='__main__':build()
