"""Blender 4.3. Run from ORCA_PIP with blender -b -t 4 -P CAD/render.py.
Illustrative hardware only. Bench dimensions in mm. World axes are Z,X,Y of the STEP.
"""
from pathlib import Path
import bpy,bmesh,struct,math
from mathutils import Vector
from math import pi,cos,sin
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=False
s.render.resolution_x=1800
s.render.resolution_y=840
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('World');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.86,.93,.94,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.69
s.render.film_transparent=True
s.render.image_settings.color_mode='RGBA'
def paint(ob,c):
    mat=bpy.data.materials.get(c)
    if mat is None:
        mat=bpy.data.materials.new(c);mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=[(int(c[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
        bs.inputs['Roughness'].default_value=.52
        if c=='85919b':bs.inputs['Metallic'].default_value=.52
    ob.data.materials.append(mat)
def part(key,x0,z1,y0,color):
    v=[];faces=[]
    for tri in struct.iter_unpack('<12fH',next((root/'STL').glob(key+'*.stl')).read_bytes()[84:]):
        n=len(v);faces.append((n,n+1,n+2))
        for k in [3,6,9]:v.append((z1-tri[k+1],x0+tri[k],y0+tri[k+2]))
    m=bpy.data.meshes.new(key);m.from_pydata(v,[],faces);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.000001);bm.to_mesh(m);bm.free()
    obj=bpy.data.objects.new(key,m);s.collection.objects.link(obj);paint(obj,color)
def tube(points,rad,col):
    c=bpy.data.curves.new('line','CURVE');c.dimensions='3D';c.bevel_depth=rad;c.bevel_resolution=3;c.use_fill_caps=True
    sp=c.splines.new('POLY');sp.points.add(len(points)-1)
    for p,xyz in zip(sp.points,points):p.co=(*xyz,1)
    ob=bpy.data.objects.new('line',c);s.collection.objects.link(ob);paint(ob,col)
part('01',-34,8,-16,'215b6e');part('02',-21.5,45.036,-7,'efb755');part('03',-36,-172,-16,'35877e')
metal='85919b'
for a,col in [(18,'ed4d2b'),(-18,'337ac6')]:
    tube([(-200,a,0),(-155,a,0)],2,metal)
    tube([(-150+5*cos(k*pi/32),a+5*sin(k*pi/32),0) for k in range(65)],1.45,metal)
    tube([(-191,a,0),(-188.1,a,0)],4.5,metal)
    tube([(-145,a,0),(-112,a,0)],.54,col)
    for off in [-3.4,3.4]:
        start=-108 if off<0 else -104
        tube([(-112,a,0),(start,a+off,0)],.48,col)
        tube([(start,a+off,0),(start+2,a+off,2.25)]+[(start+2+(-65-start-2)*k/576,a+off+2.25*sin(36*pi*k/576),2.25*cos(36*pi*k/576)) for k in range(577)]+[(-63,a+off,0)],.53,metal)
        tube([(-63,a+off,0),(-59,a,0)],.48,col)
    tube([(-59,a,0),(20,a,0)],.54,col)
    tube([(18.1,a,0),(20.6,a,0)],1.95,col)
def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
at=(-77,0,0)
for pos,power,size in [((-180,-120,250),450000,170),((170,80,220),400000,160),((-40,200,80),160000,90)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;aim(l,at)
bpy.ops.object.camera_add()
cam=bpy.context.object;s.camera=cam
cam.data.type='ORTHO';cam.data.clip_end=1500
cam.location=Vector(at)+Vector((65,-255,410));aim(cam,at)
cam.data.ortho_scale=276
s.render.filepath=str(root/'figures/bench.png')
bpy.ops.render.render(write_still=True)
