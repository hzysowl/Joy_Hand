"""Pack a Pico SDK RP2040 flash .bin as UF2 without a host picotool."""
import struct, sys
from pathlib import Path

def pack(data):
    assert 256 < len(data) <= 2*1024*1024 and len(set(data[:256]))>10
    blocks=(len(data)+255)//256
    out=bytearray()
    for n in range(blocks):
        i=n*256
        out+=struct.pack('<8I',0x0A324655,0x9E5D5157,0x2000,0x10000000+i,
                         256,n,blocks,0xE48BFF56)
        out+=data[i:i+256].ljust(256,b'\xff')+bytes(220)+struct.pack('<I',0x0AB16F30)
    assert len(out)==512*blocks
    assert b''.join(out[i+32:i+288] for i in range(0,len(out),512))[:len(data)]==data
    return out
if __name__=='__main__':
    p=Path(sys.argv[1])
    p.with_suffix('.uf2').write_bytes(pack(p.read_bytes()))
