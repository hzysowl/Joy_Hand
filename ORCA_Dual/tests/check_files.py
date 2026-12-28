from pathlib import Path
import csv, struct, hashlib
r=Path(__file__).resolve().parents[1]
b=(r/'firmware/joy_dual.uf2').read_bytes()
assert len(b)>512 and len(b)%512==0
for n in range(len(b)//512):
    assert struct.unpack_from('<8I',b,n*512)==(0x0a324655,0x9e5d5157,0x2000,
        0x10000000+n*256,256,n,len(b)//512,0xe48bff56)
    assert struct.unpack_from('<I',b,n*512+508)[0]==0x0ab16f30
payload=b''.join(b[n+32:n+288] for n in range(0,len(b),512))
stack,start=struct.unpack_from('<II',payload,256)
assert 0x20000000<=stack<=0x20042000 and 0x10000001<=start<0x10000000+len(payload)
print("PASS RP2040 UF2",len(b)//512,"blocks, SHA256",hashlib.sha256(b).hexdigest())
drill=list(csv.DictReader(open(r/'CAD/drill.csv')))
assert len(drill)==len(set((d['U_mm'],d['V_mm']) for d in drill))==20
for p in drill:
    assert float(p['U_mm'])+270==float(p['from_left_mm'])
    assert abs(float(p['V_mm'])+80-float(p['from_bottom_mm']))<1e-6
print("PASS drill coordinates")
