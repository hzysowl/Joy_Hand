import bpy, mathutils, math, json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=20
s.cycles.use_denoising=False
s.render.resolution_x=1800
s.render.resolution_y=1360
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('World');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(0.78,.82,.85,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.63
s.render.film_transparent=True
s.render.image_settings.color_mode='RGBA'
def aimed(o,aim):
    o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((-150,180,260),800000,160),((270,90,100),400000,130),((-65,-205,100),180000,100)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;aimed(l,(25,12,20))
bpy.ops.object.camera_add()
cam=bpy.context.object;s.camera=cam
cam.data.type='ORTHO';cam.data.clip_end=2000
for view in ['iso','exp']:
    E=view=='exp'
    aim=(30,13,60 if E else 10)
    cam.location=Vector(aim)+400*Vector((-.95,.42,.62) if E else (.33,-.57,1.12))
    aimed(cam,aim)
    cam.data.ortho_scale=297 if E else 260
    for ob in list(s.objects):
        if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
    for n,(v,f,c) in enumerate(json.load(open(view+'.json'))):
        m=bpy.data.meshes.new(str(n));m.from_pydata(v,[],f);m.update()
        o=bpy.data.objects.new('object',m);s.collection.objects.link(o)
        bpy.context.view_layer.objects.active=o
        if n<=10 and n not in (2,3):
            bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.remove_doubles(threshold=.0001)
            bpy.ops.object.mode_set(mode='OBJECT')
            b=o.modifiers.new('b','BEVEL');b.width=.19;b.segments=3;b.limit_method='ANGLE';b.angle_limit=.6
            o.modifiers.new('s','WEIGHTED_NORMAL')
        mat=bpy.data.materials.new(c);mat.use_nodes=True
        ps=mat.node_tree.nodes.get('Principled BSDF')
        ps.inputs['Base Color'].default_value=[(int(c[i:i+2],16)/255)**2.2 for i in (1,3,5)]+[1]
        ps.inputs['Roughness'].default_value=.49;m.materials.append(mat)
    s.render.filepath=bpy.path.abspath('//'+view+'.png') if bpy.data.filepath else __import__('os').path.abspath('figures/'+view+'.png')
    bpy.ops.render.render(write_still=True)
