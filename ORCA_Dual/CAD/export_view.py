from dual import *
import json,trimesh
out=[]
for name,w,col,kind,stl,ori in assembly():
    if name in ('01_PP','02_IP'):
        # ORCA's original trimmed surfaces are represented by the tested 0.1 meshes
        m=trimesh.load_mesh(OLD/'STL'/('01_PP_fixed.stl' if name=='01_PP' else '02_IP_lever.stl'))
        pts=[(8-y,x-34,z+24) if name=='01_PP' else (45.036-y,x-21.5,z+33) for x,y,z in m.vertices]
        tri=m.faces.tolist()
    else:
        verts,tri=w.tessellate(.018,.12)
        pts=[v.toTuple() for v in verts]
    out.append((name,pts,tri,col[1:]))
with (ROOT/'CAD/view.json').open('w') as file:json.dump(out,file)
