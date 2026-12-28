"""Small-angle passive PIP test. No motor commands. Units mm, N, radians internally.
Run without arguments for ideal predictions or give the path to a measured CSV.
"""
import math, csv, statistics, sys
R=18.0        # centerline to inlet
L=30.0        # centerline to test pin
GAP=4.0       # nominal delayed engagement
K1,K2=.35,.70 # illustrative rates, replace with individually measured rates
def spring(x, extra=K2):
    return K1*max(0,x)+extra*max(0,x-GAP)
def state(q,c,d=0.0,extra=K2):
    # c = common actual elongation at neutral, d = differential retraction.
    # Positive q shortens A (red) and lengthens B (blue).
    dx=R*math.sin(q)
    a,b=c+d-dx,c-d+dx
    A,B=spring(a,extra),spring(b,extra)
    return A,B,R*math.cos(q)*(A-B)/1000 # restorative moment in Nm
def k0(c,extra=K2):
    if c<=0 or (extra and c==GAP):raise ValueError('slack or knee')
    return 2*R**2*(K1+(extra if c>GAP else 0))/1000
def deflection(force,c,extra=K2):
    # Small perturbations, fixed horizontal pull, active springs remain in the same region.
    q=math.asin(force*L/(1000*k0(c,extra)))
    if abs(math.degrees(q))>5 or c<=abs(R*math.sin(q)) or (extra and abs(c-GAP)<=abs(R*math.sin(q))):
        raise ValueError('outside local model')
    return math.degrees(q)
def estimate(row):
    vals=[float(row[k]) for k in ('q_zero_deg','q_minus_deg','q_plus_deg','force_minus_N','force_plus_N','q_release_deg')]
    q0,m,p,fm,fp,rel=vals
    if not all(math.isfinite(x) for x in vals) or not (0<fp<=.35 and 0<fm<=.35 and -5<=m<q0<p<=5 and abs(rel)<=5):
        raise ValueError('Check signs, limits or load on '+str(row))
    # Force columns are positive magnitudes. Direction set by minus/plus.
    k=L/1000*(fp*math.cos(math.radians(p))+fm*math.cos(math.radians(m)))/math.radians(p-m)
    return k,abs(rel-q0),q0,p-m
def report(path):
    rows={}
    with open(path,encoding='utf-8-sig',newline='') as f:
        for line in csv.DictReader(f):
            if not any(line.values()):continue
            key=line['mode'],line['level']
            if key[0] not in ('single','staged') or key[1] not in ('low','high'):raise ValueError(key)
            rows.setdefault(key,[]).append(estimate(line))
    if not rows:raise ValueError('No measured rows')
    for name in ('single','staged'):
        k=[]
        for c in ('low','high'):
            g=rows.get((name,c),[])
            if not g:continue
            ks,res,z,span=zip(*g)
            print('%s %s n=%d median=%.4f Nm/rad range=%.4f..%.4f max_return=%.3f deg center=%.3f deg min_span=%.3f deg'%
                  (name,c,len(g),statistics.median(ks),min(ks),max(ks),max(res),statistics.median(z),min(span)))
            k.append(statistics.median(ks))
        if len(k)==2:print('%s high/low %.3f (review zero drift and repeats separately)'%(name,k[1]/k[0]))
if __name__=='__main__':
    if len(sys.argv)>1:report(sys.argv[1])
    else:
        for mode,s in [('single',0.),('staged',K2)]:
            for c in (2.,6.):
                print('%s c=%.1f mm per-side T=%.2f N K=%.4f Nm/rad +0.25N => +%.3f deg'%
                      (mode,c,spring(c,s),k0(c,s),deflection(.25,c,s)))
