"""Make a RAM-only calibration command from measured counts, never drives motors."""
import argparse, math

def calibration(zero, moved, a, b):
    if not (0<=zero<=4095 and 0<=moved<=4095):
        raise ValueError("angle counts must be 0..4095")
    delta=(moved-zero+2048)%4096-2048
    if not 8<=abs(delta)<=34:
        raise ValueError("move by +1 to +2 deg toward A, check the raw angle")
    cmd=[zero,1 if delta>0 else -1]
    for raw,loaded,grams,home,wind in (a,b):
        if not 100<=grams<=400 or not 400<=home<=620 or abs(wind)!=1:
            raise ValueError("require 100..400 g, home 400..620 and wind +1 or -1")
        if max(abs(raw),abs(loaded))>8000000:
            raise ValueError("load cell near saturation")
        scale=round((loaded-raw)/(grams*.00980665))
        if not 1000<=abs(scale)<=1000000:
            raise ValueError("check excitation, polarity, mechanical load path and tare")
        cmd.extend((raw,scale))
    cmd.extend([a[3],a[4],b[3],b[4]])
    return "CAL "+" ".join(map(str,cmd))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zero",type=int)
    parser.add_argument("positive",type=int)
    for side in ("A","B"):
        parser.add_argument("--"+side,type=int,nargs=5,required=True,
                            metavar=("ZERO","LOADED","GRAMS","HOME","WIND"))
    v=parser.parse_args()
    try:
        print(calibration(v.zero,v.positive,v.A,v.B))
    except ValueError as e:
        parser.error(str(e))
