# Joy Hand study. ORCA model by ORCA Dexterity (description repo MIT, see ORCA-MIT.txt).
import bpy,bmesh,os,json,math
from math import cos,sin,pi
from mathutils import Vector,Matrix
from pathlib import Path
cwd=Path.cwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('N','6'))
sc.cycles.use_denoising=False
sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3
sc.render.resolution_x=int(os.getenv('W','1056'));sc.render.resolution_y=int(sc.render.resolution_x*.625)
sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('world');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.58,.68,.78,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.32
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def color(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def paint(name,h,r=.44,m=0):
 a=bpy.data.materials.new(name);a.use_nodes=True
 bs=a.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=color(h)
 bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=m
 return a
def woodgrain(name,low,high):
 a=paint(name,low,.39)
 nd=a.node_tree.nodes;link=a.node_tree.links
 mix=nd.new('ShaderNodeMixRGB');mix.inputs[1].default_value=color(low);mix.inputs[2].default_value=color(high)
 t=nd.new('ShaderNodeTexCoord');mul=nd.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(4,250,12)
 n=nd.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.2;n.inputs['Detail'].default_value=3.5
 link.new(t.outputs['Generated'],mul.inputs[0]);link.new(mul.outputs[0],n.inputs[0]);link.new(n.outputs[0],mix.inputs[0])
 link.new(mix.outputs[0],nd['Principled BSDF'].inputs['Base Color'])
 return a
slate=paint('slate','233038',.35,.36);armor=paint('shell','304b56',.32,.23);gray=paint('soft','51636a')
rubber=paint('rubber','171F24',.55);ivory=paint('silicone','E6EBE4',.41)
gold=paint('accent','ff9637',.31,.22);salmon=paint('index','f9a442',.42)
steel=paint('aluminium','AEBFCB',.23,.8);dark=paint('black','141315',.55)
board=paint('ground','223038',.78);maple=woodgrain('spruce','9d4e22','f9bc65');walnut=woodgrain('wood','2e1514','6b3823')
cream=paint('binding','f7ddb0',.3);bronze=paint('bass','e5a967',.26,.55);inlay=paint('inlay','336264',.4)
def finish(o,m,bevel=0):
 o.data.materials.append(m)
 if bevel:
  md=o.modifiers.new('bevel','BEVEL');md.width=bevel;md.segments=4
  md.harden_normals=True
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def obmesh(n,v,f,m):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update()
 o=bpy.data.objects.new(n,mesh);sc.collection.objects.link(o)
 finish(o,m)
 return o
def cube(p,d,m,bev=.5,mat=None):
 bpy.ops.mesh.primitive_cube_add(location=p,size=1);o=bpy.context.object
 for v in o.data.vertices:v.co=Vector([v.co[i]*d[i] for i in range(3)])
 if mat is not None:o.matrix_world=mat@o.matrix_world
 return finish(o,m,bev)
def cyl(p,r,d,m,axis=(0,0,1),bev=.14,s=40):
 bpy.ops.mesh.primitive_cylinder_add(vertices=s,radius=r,depth=d,location=p);o=bpy.context.object
 o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 return finish(o,m,bev)
def rod(a,b,r,m,bev=.07):
 a,b=Vector(a),Vector(b)
 return cyl((a+b)/2,r,(a-b).length,m,b-a,bev)
def wire(xyz,r,m,loop=False,smooth=False):
 cu=bpy.data.curves.new('wire','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;cu.use_fill_caps=True
 sp=cu.splines.new('BEZIER' if smooth else 'POLY')
 pts=sp.bezier_points if smooth else sp.points;pts.add(len(xyz)-1)
 for p,c in zip(pts,xyz):
  if smooth:
   p.co=c;p.handle_left_type=p.handle_right_type='AUTO'
  else:p.co=(*c,1)
 sp.use_cyclic_u=loop
 o=bpy.data.objects.new('cord',cu);sc.collection.objects.link(o);return finish(o,m)
def mark(s,p,size,m,mat=None,rot=0):
 cu=bpy.data.curves.new('label','FONT');cu.body=s;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.045
 o=bpy.data.objects.new('label',cu);sc.collection.objects.link(o)
 o.matrix_world=(Matrix.Identity(4) if mat is None else mat)@Matrix.Translation(p)@Matrix.Rotation(rot,4,'Z')
 return finish(o,m)
def pin(p,r,m):
 cyl(p,r,.65,m,s=24);cyl((p[0],p[1],p[2]+.35),r*.6,.27,slate,s=6,bev=0)
body=json.loads((cwd/'placed.json').read_text());T=Matrix(body['base'])
for n,f,c,v,tri in body['parts']:
 m=ivory if c=='white' else slate
 if n in ('index_dp','middle_dp') and c=='white':m=salmon
 if n in ('tower','carpals','forearm'):m=armor
 if n=='carpals' and 'Skin' in f:m=rubber
 o=obmesh(f,v,tri,m)
 bm=bmesh.new();bm.from_mesh(o.data)
 for a in bm.faces:a.smooth=True
 for e in bm.edges:
  if e.calc_face_angle(0)>.47:e.smooth=False
 bm.to_mesh(o.data);bm.free()
# Product intent: a removable rear brace with two rails, height stage and table base.
def L(x,y,z):return T@Vector((x,y,z))
rod(L(-10,-66,0),L(-10,-55,0),42,slate,.75)
rod(L(-10,-68,0),L(-10,-65,0),38,gold)
rod(L(-10,-79,0),L(-10,-66,0),34,rubber)
for z in (-17,17):rod(L(-10,-134,z),L(-10,-77,z),8,steel)
cx,cy,cz=L(-10,-139,0)
cube((cx,cy,cz),(70,60,81),slate,5)
cube((cx,cy,cz+43),(62,56,6),gray,2)
for p in [-21,21]:
 for s in [-1,1]:pin((cx+p,cy+s*19,cz+46.3),3,steel)
cyl((cx,cy,cz+54),16,17,gold,bev=1);cyl((cx,cy,cz+63),14,2,rubber)
for i in range(16):
 t=2*pi*i/16
 cyl((cx+15.8*cos(t),cy+15.8*sin(t),cz+54),.79,14,gold,s=10)
for k in [-1,1]:
 cyl((cx+k*38,cy,cz),19,7,steel,(1,0,0))
 cyl((cx+k*44,cy,cz),15,10,rubber,(1,0,0))
 cyl((cx+k*50,cy,cz),8,2,gold,(1,0,0))
cube((cx,cy,(cz-120)/2),(46,46,cz+120),gray,2)
for j in [-1,1]:
 for i in [-1,1]:
  cube((cx+j*23,cy+i*9,(cz-120)/2),(1,5,cz+118),rubber,.2)
  cube((cx+i*9,cy+j*23,(cz-120)/2),(5,1,cz+118),rubber,.2)
cube((cx,cy,-110),(75,72,20),slate,4)
cube((cx,cy,-120),(180,118,15),slate,4)
for j in [-68,68]:
 for i in [-40,40]:pin((cx+j,cy+i,-112),5,steel)
wire([(cx-32,cy,cz+7),(cx-59,cy-2,cz+3),(cx-58,cy-13,cz-70),(cx-38,cy-40,-100),(cx-54,cy-60,-120),(cx-151,cy-85,-123),(cx-205,cy-200,-123)],2.75,rubber,smooth=True)
# Visual identity laid over the simplified forearm envelope.
cube((-10,13,57.1),(48,48,.5),slate,.23,T)
for i in range(6):cube((-22,13+5*(i-2.5),57.5),(12,2,.45),rubber,.2,T)
mark('JOY  HAND',(-5,13,57.55),5.2,ivory,T,pi/2)
cube((1,13,57.52),(.9,24,.46),gold,.21,T)
for y in (-6,32):
 for x in (-29,9):
  rod(L(x,y,57.3),L(x,y,57.9),1.45,steel)
  rod(L(x,y,57.9),L(x,y,58.05),.85,rubber)
# Classical guitar with 650 mm scale. Y is transverse, X increases towards bridge.
cube((0,0,-138),(4000,4000,20),board,0)
outline=[(-222,0),(-218,65),(-190,115),(-138,142),(-92,138),(-32,119),(4,122),(83,163),(139,189),(197,187),(246,158),(272,105),(287,0)]
outline=outline+[(x,-y) for x,y in outline[-2:0:-1]]
from mathutils.geometry import interpolate_bezier
def bez(pp):
 pp=[Vector((x,y,0)) for x,y in pp];out=[]
 for i,a in enumerate(pp):
  b=pp[(i+1)%len(pp)]
  out+=interpolate_bezier(a,a+(b-pp[i-1])/6,b-(pp[(i+2)%len(pp)]-a)/6,b,26)[:-1]
 return out
curve=bez(outline)
def pad(shape,z,d,m):
 verts=[(p.x,p.y,z) for p in shape];N=len(shape)
 verts+=[(p.x,p.y,z-d) for p in shape]
 faces=[list(reversed(range(N))),list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
 return obmesh('body',verts,faces,m)
pad(curve,-2.8,96,walnut);pad(curve,0,3,maple)
for z,r,m in [(0,1.3,cream),(-1.8,1.15,dark),(-96,1.8,cream)]:wire([(v.x,v.y,z) for v in curve],r,m,True)
for sf,m in [(.987,walnut),(.976,walnut)]:wire([(v.x*sf,v.y*sf,.17) for v in curve],.56,m,True)
for x in [-150,172]:
 cube((x,0,-112),(66,162,28),slate,5)
 cube((x,0,-101),(62,160,10),rubber,2)
# Concentric rosette and sound hole
hx=-39
for k,(r,m) in enumerate([(59,dark),(58.2,cream),(57,walnut),(56,cream),(55,walnut),(53,inlay),(48,walnut),(46.7,cream),(46,walnut),(45,maple),(42.9,walnut),(41.4,dark)]):
 cyl((hx,0,.014+k*.028),r,.034,m,bev=0,s=192)
verts=[];fac=[]
for i in range(140):
 a=i*2*pi/140;n=len(verts)
 for j,t in [(48.2,0),(50.4,-.016),(52.8,0),(50.4,.016)]:verts.append((hx+cos(a+t)*j,sin(a+t)*j,.31))
 fac.append((n,n+1,n+2,n+3))
obmesh('marquetry',verts,fac,cream)
cube((-375,0,-10),(424,58,25),walnut,7)
cube((-294.5,0,4.1),(431,57.4,8.2),dark,.75)
cube((-511,0,6.3),(4,58,7.5),cream,.55)
cube((-552,0,1),(78,67,10),walnut,3)
for i in range(18):
 x=143-650*2**(-(i+1)/12)
 rod((x,-28.7,8.3),(x,28.7,8.3),.52,steel)
 if i+1 in [5,7,9,12,15,17]:cyl((x-10,0,8.3),1.8,.18,cream)
cube((146,0,2),(30,183,4),walnut,1.7)
cube((147,0,6),(23,83,8),walnut,1.5)
cube((143,0,9.8),(2.4,70,2.4),cream,.4)
cube((155,0,9),(7.5,72,2.7),cream,.4)
for i in range(6):
 y=26-10.4*i
 wire([(-589,y,7.7),(-510,y,10.1),(143,y,11),(155,y,10.6),(160,y,5.2),(157,y,4)],(.35,.4,.48,.42,.5,.59)[i],ivory if i<3 else bronze)
 wire([(156,y-.7,5),(151,y-.7,10.2),(154,y-.7,11.3),(158,y+1.0,10.8),(160,y+1.0,6)],.4,cream if i<3 else bronze)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for p,w,h,col in [((-250,210,550),5300000,410,(1,.92,.81)),((340,-240,330),3550000,290,(.78,.87,1)),((-190,-430,120),1450000,160,(.73,1,1)),((130,300,80),900000,360,(1,.91,.84))]:
 bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.data.energy=w;o.data.shape='DISK';o.data.size=h;o.data.color=col;aim(o,(0,-80,19))
bpy.ops.object.camera_add()
cam=bpy.context.object;sc.camera=cam
cam.data.clip_end=4000;cam.data.type='ORTHO'
for view,at,di,width in [('whole',(0,-110,63),(1.38,.89,1.00),759),('macro',(9,5,43),(-.48,1.4,.57),232)]:
 if view not in os.getenv('VIEWS','whole macro'):continue
 cam.location=Vector(at)+Vector(di)*750;aim(cam,at);cam.data.ortho_scale=width
 sc.render.filepath=str(cwd/(view+'.png'));bpy.ops.render.render(write_still=True)
