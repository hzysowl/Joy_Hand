"""Offline per-device lookup table. Python >=3.10, standard library only."""
import csv, json, sys, statistics as st
from pathlib import Path

ORDER = '轻中重 重轻中 中重轻 中轻重 重中轻 轻重中 轻中重 中重轻 重轻中 轻重中'.replace(' ','')
DURATIONS = {'轻':240, '中':180, '重':120}
STATUSES = {'干净','复拨','邻弦','杂音','误检','漏拨','漏检','疑似削波','时长不足'}

def learn(path, cal):
    with open(path,encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=30 or any(int(r['trial'])!=i+1 or r['target']!=ORDER[i] for i,r in enumerate(rows)):
        raise ValueError('Expected the 30 study() trials in the original order.')
    sources = {r['source'] for r in rows}
    if sources == {'本地录音'}:
        if cal['verified'] is not True:
            raise ValueError('Use the verified cal.json from the recorded setup')
        source = 'bench'
    elif sources == {'SIM'}:
        source = 'demo'
    else:
        raise ValueError('Choose a single local recording. Synthesized self-check is not training data.')
    if any(r['status'] not in STATUSES for r in rows):
        raise ValueError('Review every detection (待听) before learning.')
    if any(abs(float(r['slot_s'])-float(rows[0]['slot_s'])-i*2)>.01 for i,r in enumerate(rows)):
        raise ValueError('Expected 2 s study spacing.')
    groups=[]
    good = [r for r in rows if r['status']=='干净']
    latency = [bool(r.get('latency_ms','').strip()) for r in good]
    if any(latency) and not all(latency):
        raise ValueError('Supply all measured command-to-onset delays or none.')
    for k, d in DURATIONS.items():
        group = [r for r in good if r['target']==k]
        if len(group)<9:
            raise ValueError('Fewer than 9 clean trials in a group; check mechanics and audio.')
        db = [float(r['rms_dBFS']) for r in group]
        if any(not -120 <= x < 0 for x in db):
            raise ValueError('Invalid RMS level')
        lag = [int(r['latency_ms']) for r in group] if any(latency) else [0]
        if any(not 0<=v<=320 for v in lag):
            raise ValueError('Invalid measured delay')
        med = st.median(db)
        groups.append(dict(sweep_ms=d, clean=len(db), rms_dBFS=round(med,2),
                           mad_dB=round(st.median(abs(x-med) for x in db),2),
                           latency_ms=round(st.median(lag))))
    groups.sort(key=lambda g:g['rms_dBFS'])
    for x,y in zip(groups,groups[1:]):
        if y['rms_dBFS']-x['rms_dBFS'] < max(2.0,x['mad_dB']+y['mad_dB']):
            raise ValueError('Levels overlap. Recheck gain, depth and travel. Do not force three levels.')
    return dict(source=source,approved=False,device=cal['device'],setup=cal['setup'],
                calibration=[cal['A'],cal['B']],latency_measured=any(latency),
                levels=dict(zip('pmf',groups)))

if __name__=='__main__':
    if len(sys.argv)!=4:
        sys.exit('python learn.py reviewed.csv cal.json new_profile.json')
    cal = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
    profile = learn(sys.argv[1],cal)
    with open(sys.argv[3],'x',encoding='utf-8') as f:
        json.dump(profile,f,indent=2)
        f.write('\n')
    print(profile['source'], 'candidate only; review before use')
