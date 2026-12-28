"""No hardware. Exercise ideal equations, sign conventions and CSV estimator."""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments'))
import stiffness as m
for s in (0.,m.K2):
    for c in (2.,6.):
        eps=.00001
        deriv=(m.state(-eps,c,extra=s)[2]-m.state(eps,c,extra=s)[2])/(2*eps)
        assert abs(deriv-m.k0(c,s))<1e-8
        q=m.deflection(.25,c,s)
        A,B,tau=m.state(math.radians(q),c,extra=s)
        assert B>A>0 and abs(tau+.25*.03*math.cos(math.radians(q)))<1e-9
        T=m.estimate(dict(q_zero_deg=0,q_minus_deg=-q,q_plus_deg=q,force_minus_N=.25,force_plus_N=.25,q_release_deg=0))
        assert abs(T[0]-deriv)<.001
assert m.k0(6.,0)==m.k0(2.,0)
assert math.isclose(m.k0(6.)/m.k0(2.),3)
assert m.state(0.,2.,.3)[2]>0
try:m.deflection(.25,4.)
except ValueError:pass
else:raise AssertionError
print('PASS: derivatives, direction, moment balance, load estimator, linear control and knee')
