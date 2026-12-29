"""Joy Hand, idealised static study only, never send these pose values to hardware.
Uses orcahand_description 78580a5: copyright (c) 2025 ORCA, MIT.
"""
import json
from scipy.spatial.transform import Rotation as R
import numpy as np,xml.etree.ElementTree as ET,trimesh as tm
from pathlib import Path
root=Path('desc/v2/models')
urdf=ET.parse(root/'urdf/orcahand_right.urdf')
def arr(s):return np.fromstring(s,sep=' ')
def mat(r=np.eye(3),p=(0,0,0)):
    g=np.eye(4);g[:3,:3]=r;g[:3,3]=p;return g
def origin(j):
    o=j.find('origin')
    return mat(R.from_euler('xyz',arr(o.get('rpy','0 0 0'))).as_matrix(),arr(o.get('xyz'))*1000)
def pose(q):
    links={'right_forearm':np.eye(4)}
    for j in urdf.findall('joint'):
        par=j.find('parent').get('link')
        child=j.find('child').get('link')
        T=links[par]@origin(j)
        if j.get('type')!='fixed':
            key=j.get('name')[6:]
            angle=q.get(key,0)*np.pi/180
            lim=j.find('limit')
            assert float(lim.get('lower'))-1e-7<=angle<=float(lim.get('upper'))+1e-7,(key,q.get(key))
            T=T@mat(R.from_rotvec(arr(j.find('axis').get('xyz'))*angle).as_matrix())
        links[child]=T
    return {k[6:]:v for k,v in links.items()}
def assets():
    objs=[]
    for l in urdf.findall('link'):
        name=l.get('name')[6:]
        for vis in l.findall('visual'):
            f=vis.find('geometry/mesh').get('filename').split('/')[-1]
            mesh=tm.load_mesh(root/'assets/right'/f)
            mesh.apply_transform(origin(vis))
            objs.append((name,f,mesh,vis.find('material').get('name')))
    return objs
pieces=assets()
fingers=['index','middle','ring','pinky','thumb']
q={'wrist': -10, 'index_mcp': 45, 'index_pip': 38, 'index_abd': -9, 'middle_mcp': 42, 'middle_pip': 49, 'middle_abd': -4, 'ring_mcp': 28, 'ring_pip': 49, 'ring_abd': 0, 'pinky_mcp': 26, 'pinky_pip': 47, 'pinky_abd': 8, 'thumb_abd': 36, 'thumb_mcp': 27, 'thumb_dip': 29, 'thumb_cmc': -36}
def basis(q):
 return mat(R.from_euler('xyz',[-12,2,-19],degrees=True).as_matrix())
def tips(q,base=None):
 p=pose(q)
 if base is None:base=basis(q)
 tips=[]
 for finger in fingers:
    n,f,m,c=next((n,f,m,c)for n,f,m,c in pieces if n==finger+'_dp' and 'Skin' in f)
    w=tm.transform_points(m.vertices,base@p[n])
    tips.append(w[w[:,2].argmin()])
 return np.array(tips)
def setup(q):
 v=tips(q);base=basis(q)
 base[:3,3]=np.array([5,26,12.6])-v[0]
 return base
def check(q):
 b=setup(q)
 v=tips(q,b);print('forearm origin',b[:3,3].round(1),'\n',v.round(2))
 p=pose(q)
 for j in ['index','middle','ring','pinky','thumb']:
    print(j,*(np.round((b@p[j+'_'+a])[:3,3],1).tolist() for a in ['pp','dp','tip']))
def export():
    p=pose(q)
    b=setup(q)
    check(q)
    out=[]
    for name,f,m,c in pieces:
        pts=tm.transform_points(m.vertices,b@p[name])
        out.append((name,f,c,pts.round(5).tolist(),m.faces.tolist()))
        if name in ('forearm','tower','carpals')or c=='white'and '_dp' in name:
            print(f,pts.min(0).round(2),pts.max(0).round(2))
    print('base',b)
    Path('placed.json').write_text(json.dumps({'parts':out,'base':b.tolist()},separators=(',',':')))


def skin_gap(vertices,faces,j):
    """Min separation from skin triangles to the jth straight cylinder, mm.
    Project triangles to a plane normal to the string. Only valid for the
    long cylindrical middle section used here, not for the end fittings.
    """
    x,y,z=vertices.T
    assert x.min()>-500 and x.max()<140
    slope=.9/653
    w=np.c_[y-(26-10.4*j),(z-10.1-(x+510)*slope)/np.sqrt(1+slope**2)]
    a=w[faces]
    d=np.roll(a,-1,axis=1)-a
    cross=a[:,:,0]*d[:,:,1]-a[:,:,1]*d[:,:,0]
    inside=np.any((cross.min(1)>0)|(cross.max(1)<0))
    fraction=-(a*d).sum(2)/np.maximum(1e-18,(d*d).sum(2))
    L=np.linalg.norm(a+d*fraction.clip(0,1)[:,:,None],axis=2).min()
    return (0.0 if inside else float(L))-[.35,.4,.48,.42,.5,.59][j]

def probe():
    # Read-only geometry: independent static poses, no controller or actuator commands.
    B=setup(q)
    out={'string_spacing_mm':10.4,'string_height_over_plate_mm':[10.1,11.0],
         'units':'mm','note':'Skin geometry only. Negative = overlap with undeflected string. No dynamics or self-collision check.'}
    for finger in fingers:
        name,f,m,c=next((n,f,m,c) for n,f,m,c in pieces if n==finger+'_dp' and 'Skin' in f)
        def clearance(test):
            v=tm.transform_points(m.vertices,B@pose(test)[name])
            return [skin_gap(v,m.faces,j) for j in range(6)]
        g=clearance(q)
        out[finger]={'ready_gap_to_each_string':[round(a,3) for a in g]}
        assert min(g)>0
        if finger not in ['index','middle']:continue
        # Test a small neighbourhood for first contact; not a plucking cycle.
        contact=[]
        for i in range(9):
            for j in range(-9,1):
                cand=q.copy()
                cand[finger+'_mcp']+=i
                cand[finger+'_pip']+=j
                vals=clearance(cand)
                if -.35<vals[0]<=0:contact.append(vals)
        out[finger]['near_first_contact_static_poses']=len(contact)
        if contact:
            out[finger]['min_gap_to_other_strings_in_these_poses']=round(min(min(a[1:]) for a in contact),3)
    Path('geometry.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    export()
    probe()
