"""Summarise a single completed USB log. No serial port and no motor commands."""
import sys, csv, statistics
from pathlib import Path

def analyze(text):
    lines=text.splitlines()
    ends=[s for s in lines if s.startswith('POWER OFF:')]
    if ends!=['POWER OFF: normal end']:
        raise ValueError("use one normally completed trial per log")
    data=[list(map(int,r[1:])) for r in csv.reader(lines) if r and r[0]=='D']
    if not data or any(len(r)!=9 for r in data):
        raise ValueError("no data or bad row length")
    if data[0][0]>100 or data[-1][0]<14900 or any(not 0<b[0]-a[0]<=90 for a,b in zip(data,data[1:])):
        raise ValueError("incomplete trial, duplicates, or gap in serial log")
    if any(abs(r[2])>3000 or min(r[3:5])<180 or max(r[3:5])>4300 or abs(r[3]-r[4])>1600 for r in data):
        raise ValueError("out-of-bounds measurements")
    plateau=[r for r in data if 4500<=r[0]<11000]
    result={}
    for i,name in enumerate(('ref_deg','angle_deg','A_N','B_N'),start=1):
        vals=[r[i]/1000 for r in plateau]
        result[name+'_median']=statistics.median(vals)
        result[name+'_span']=max(vals)-min(vals)
    result['median_angle_error_deg']=statistics.median(abs(r[1]-r[2])*.001 for r in plateau)
    result['peak_N']=max(max(r[3:5]) for r in data)*.001
    result['return_shift_deg']=(statistics.median(r[2] for r in data if r[0]>=14600)-
                                statistics.median(r[2] for r in data if r[0]<=400))*.001
    return result
if __name__=='__main__':
    for k,v in analyze(Path(sys.argv[1]).read_text(encoding='utf-8-sig')).items():
        print(f"{k:28s} {v:.4f}")
