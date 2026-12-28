"""Sampled, static CAD checks. No claim of fit under load."""
import itertools,json,sys,math
from pathlib import Path
import trimesh as tm
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'CAD'))
import dual as d
boxes={}
def bounds(p):
    if id(p) not in boxes:boxes[id(p)]=(p,p.BoundingBox())
    return boxes[id(p)][1]
def collision(p,q):
    a,b=bounds(p),bounds(q)
    for k in 'xyz':
        if getattr(a,k+'min')>=getattr(b,k+'max')-1e-5 or getattr(b,k+'min')>=getattr(a,k+'max')-1e-5:return 0.
    return sum(w.Volume() for w in p.intersect(q).Solids())
def run():
    parts=d.assembly()
    assert len(d.cq.importers.importStep(str(d.ROOT/'CAD/dual.step')).solids().vals())==len(parts)
    print('Parts',len(parts),flush=True)
    report={}
    for f in sorted((d.ROOT/'STL').glob('*.stl')):
        m=tm.load_mesh(f)
        assert m.is_volume and m.is_watertight and m.body_count==1 and abs(m.bounds[0][2])<.01,f
        report[f.stem]=dict(closed=True,vol_mm3=round(float(m.volume),3))
    assert len(report)==12
    bad=[]
    def check(a,b):
        v=collision(a[1],b[1])
        if v>1e-4:bad.append([a[0],b[0],round(v,5)]);print('collision',bad[-1],flush=True)
    for a,b in itertools.combinations(parts,2):check(a,b)
    print('Neutral checks done',flush=True)
    joint_angles=[-3.5,-3,-2,-1,0,1,2,3,3.5]
    for q in joint_angles:
        for name,w,c,kind,*_ in parts:
            if kind=='joint':
                turned=d.ip_rot(w,q)
                for b in parts:
                    if b[3]!='joint':check((name,turned),b)
        print('PIP',q,flush=True)
    for step in range(-10,51,10):
        for name,w,c,kind,*_ in parts:
            if kind.startswith('hub'):
                y=26 if kind=='hubA' else -26
                a=w.rotate((d.M,y,0),(d.M,y,1),-step if y>0 else step)
                for b in parts:
                    if b[3]!=kind:check((name,a),b)
    q=math.degrees(math.acos(26.5/math.hypot(27.72,16.5))-math.atan2(16.5,27.72))
    assert 3.5<q<5 and 12 < 16.5*math.cos(math.radians(q))+27.72*math.sin(math.radians(q)) < 18.5
    # Finite corner of lever: above analytic value uses extended tangent, verify actual contact.
    ip=next(x[1] for x in parts if x[0]=='02_IP')
    stops=[p[1] for p in parts if p[0].startswith('stop')]
    def hits(q):
        return max(collision(d.ip_rot(ip,q),s) for s in stops)>1e-6
    contact=[]
    for sign in [-1,1]:
        lo,hi=3.5,5
        assert not hits(sign*lo) and hits(sign*hi)
        for _ in range(7):
            mid=(lo+hi)/2
            if hits(sign*mid):hi=mid
            else:lo=mid
        contact.append([round(sign*lo,3),round(sign*hi,3)])
    print('stop contact brackets',contact,flush=True)
    assert not bad,bad
    out=dict(solids=len(parts),meshes=report,static_pairs=len(parts)*(len(parts)-1)//2,ip_deg=joint_angles,
             winding_deg=list(range(-10,51,10)),overlaps_mm3_over_1e_4=bad,stop_contact_deg=contact,
             limits='Sampled envelopes only. No wiring, bolts, springs, deflection or physical fit tested.')
    (d.ROOT/'tests/geometry.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run()
