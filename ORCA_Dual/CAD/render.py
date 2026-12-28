"""Blender 4.3.2. Run python CAD/export_view.py first."""
from pathlib import Path
import bpy,bmesh,json,math
from math import pi,cos,sin
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=False
s.render.resolution_x=1650
s.render.resolution_y=1024
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('World');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.86,.93,.94,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.77
s.render.film_transparent=True
s.render.image_settings.color_mode='RGBA'
def paint(ob,c):
    mat=bpy.data.materials.get(c)
    if mat is None:
        mat=bpy.data.materials.new(c);mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=[(int(c[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
        bs.inputs['Roughness'].default_value=.48
    ob.data.materials.append(mat)
for key,v,f,c in json.load(open(root/'CAD/view.json')):
    m=bpy.data.meshes.new(key);m.from_pydata(v,[],f);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.000001);bm.to_mesh(m);bm.free()
    ob=bpy.data.objects.new(key,m);s.collection.objects.link(ob);paint(ob,c)
def tube(points,rad,col):
    c=bpy.data.curves.new('line','CURVE');c.dimensions='3D';c.bevel_depth=rad;c.bevel_resolution=3;c.use_fill_caps=True
    sp=c.splines.new('POLY');sp.points.add(len(points)-1)
    for p,xyz in zip(sp.points,points):p.co=(*xyz,1)
    ob=bpy.data.objects.new('line',c);s.collection.objects.link(ob);paint(ob,col)
for sign,c in [(1,'ec4e23'),(-1,'3277cf')]:
    # visual wires exaggerated; roller contact shown schematically
    def line(pts):tube([(x,sign*y,40) for x,y in pts],.68,c)
    line([(-222,18),(-178,18),(-154,30.6),(-130,18),(-116,18)])
    for off in [-3.5,3.5]:
        x=-111 if off>0 else -107
        line([(-116,18),(x,18+off)])
        tube([(x,sign*(18+off),40)]+[(x+(-64-x)*i/450,sign*(18+off+2.55*sin(i*pi*38/450)),40+2.55*cos(i*pi*38/450)) for i in range(451)]+[(-64,sign*(18+off),40)],.59,'869198')
        line([(-64,18+off),(-59,18)])
    line([(-59,18),(19,18)])
    tube([(18.1,sign*18,40),(20.4,sign*18,40)],2,c)
    tube([(-222,sign*31,40),(-222,sign*31,44)],.79,c)
def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
at=(-100,0,12)
for pos,power,size in [((-180,-130,280),480000,190),((150,70,250),400000,170),((-70,260,90),180000,100)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;aim(l,at)
bpy.ops.object.camera_add()
cam=bpy.context.object;s.camera=cam
cam.data.type='ORTHO';cam.data.clip_end=2000
cam.location=Vector(at)+Vector((93,-335,456));aim(cam,at)
cam.data.ortho_scale=398
s.render.filepath=str(root/'docs/assembly.png')
bpy.ops.render.render(write_still=True)
