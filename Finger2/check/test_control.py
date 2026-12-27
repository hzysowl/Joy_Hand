"""Exercise firmware with a simulated clock and GPIO, no hardware."""
from pathlib import Path
import sys, json, types, tempfile, os, csv
root = Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'control'),str(root/'skill')]
import learn
class Clock:
    ms = 0
    held_until = 100000
    def ticks_ms(self): return self.ms
    def ticks_add(self,a,b): return a+b
    def ticks_diff(self,a,b): return a-b
    def sleep_ms(self,n): self.ms += n

clock=Clock()
class Pin:
    OUT,IN,PULL_UP=1,2,3
    def __init__(self,n,*a,**kw): self.n=n
    def value(self): return int(clock.ms>=clock.held_until)

class PWM:
    active=set()
    pulses=[]
    def __init__(self,pin,freq,duty_ns):
        assert freq==50
        self.n=pin.n
        self.active.add(self.n)
        self.duty_ns(duty_ns)
    def duty_ns(self,ns):
        assert 1250000<=ns<=1750000
        self.pulses.append((self.n,ns//1000))
    def deinit(self): self.active.remove(self.n)

sys.modules['machine']=types.SimpleNamespace(Pin=Pin,PWM=PWM)
import finger
finger.time=clock
def reject(fn,kind=ValueError):
    try: fn()
    except kind: pass
    else: raise AssertionError(fn)
    assert not PWM.active
def write(name, obj):
    Path(name+'.json').write_text(json.dumps(obj))
def test():
    template=json.loads((root/'control/cal.json').read_text())
    write('cal',template)
    write('phrase',json.loads((root/'control/phrase.json').read_text()))
    reject(finger.single)
    reject(lambda:finger.jog('A',40))
    assert not PWM.pulses
    finger.jog('A',10)
    assert (14,1510) in PWM.pulses and not PWM.active
    template['verified']=True
    write('cal',template)
    clock.held_until=clock.ms+1151
    reject(finger.single,RuntimeError)
    assert clock.ms-clock.held_until<=5
    clock.held_until=200000
    PWM.pulses.clear()
    finger.single()
    last=None
    changes=[]
    for p in PWM.pulses:
        if last!=p[0]:changes.append(p[0]); last=p[0]
    assert changes[-5:]==[14,15,14,15,14]
    finger.study()
    reject(lambda:finger.single(40))
    reject(lambda:finger.run(template,[(0,120),(650,120)]))
    profile=learn.learn(root/'skill/demo.csv',template)
    profile['approved']=True
    write('profile',profile)
    reject(finger.play)
    with open(root/'skill/demo.csv',encoding='utf-8-sig') as f: table=list(csv.DictReader(f))
    def fixture():
        with open('test.csv','w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=table[0].keys()); w.writeheader();w.writerows(table)
        return learn.learn('test.csv',template)
    for r in table:r['source']='本地录音'
    profile=fixture()
    write('profile',profile)
    reject(finger.play)
    profile['approved']=True;write('profile',profile)
    finger.play()
    assert not PWM.active
    template['B'][2]+=1;write('cal',template)
    reject(finger.play)
    table[0]['status']='待听'
    reject(fixture)
    for r in table:r.update(status='干净',rms_dBFS='-35')
    reject(fixture)
    print('PASS: button, limits, sequences, reviewed profiles, bad data, cleanup')
if __name__=='__main__':
    cwd=os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        try: os.chdir(tmp); test()
        finally: os.chdir(cwd)
