"""Pico / MicroPython. No actuation on import. Use from the REPL, never as main.py.
A = [start, neutral, end], B = [low, neutral, high] in microseconds.
GP16 to ground is a hold-to-run input, not a safety-rated switch.
"""
from machine import Pin, PWM
import time
import json

def read(path):
    with open(path) as f:
        return json.load(f)

def bounded(n, low, high):
    if type(n) is not int or not low <= n <= high:
        raise ValueError((n, low, high))
    return n

def calibration(need_verified):
    c = read('cal.json')
    if need_verified and c['verified'] is not True:
        raise ValueError('Bench calibration required')
    for axis, travel in [('A',115), ('B',140)]:
        x,m,y = c[axis]
        bounded(m, 1400, 1600)
        for v in (x,y):
            bounded(v, max(1250,m-travel), min(1750,m+travel))
        if (x-m)*(y-m) >= 0:
            raise ValueError('endpoints must straddle trim')
    return c

def guard(key):
    if key.value() != 0:
        raise RuntimeError('GP16 released; pulses stopped')

def wait(key, ms):
    end = time.ticks_add(time.ticks_ms(), ms)
    while True:
        guard(key)
        left = time.ticks_diff(end, time.ticks_ms())
        if left <= 0:
            return
        time.sleep_ms(min(left, 5))

def drive(c, action):
    key = Pin(16, Pin.IN, Pin.PULL_UP)
    wait(key, 40)
    pwm = []
    pos = [c[k][1] for k in ('A','B')]
    def move(i, target, duration):
        lo, _, hi = c['AB'[i]]
        bounded(target, min(lo,hi), max(lo,hi))
        n = duration // 20
        start = pos[i]
        for j in range(1,n+1):
            guard(key)
            us = round(start + (target-start)*j/n)
            pwm[i].duty_ns(us*1000)
            wait(key, 20)
        pos[i] = target
    try:
        for pin, us in zip((14,15), pos):
            guard(key)
            pwm.append(PWM(Pin(pin), freq=50, duty_ns=us*1000))
        wait(key, 500)
        action(key, move)
        print('END: support arm, isolate servo power')
        wait(key, 1000)
    finally:
        for p in pwm:
            p.deinit()
        for n in (14,15):
            Pin(n, Pin.OUT, value=0)

def jog(axis='A', delta=0):
    # delta is relative to trim every time, never incremental.
    if axis not in ('A','B'):
        raise ValueError(axis)
    c = calibration(False)
    x,m,y = c[axis]
    pos = bounded(m+delta, min(x,y), max(x,y))
    def action(key, move):
        move(0 if axis=='A' else 1, pos, 400)
        wait(key, 1200)
        move(0 if axis=='A' else 1, m, 400)
    drive(c, action)

def run(c, events):
    # events = absolute pluck command offsets in ms, durations in ms
    if not events or len(events)>30 or events[0][0] != 0:
        raise ValueError('need 1..30 notes starting at zero')
    for k,(t,d) in enumerate(events):
        bounded(t, 0, 180000)
        bounded(d, 100, 260)
        if d%20 or (k and t-events[k-1][0] < 950):
            raise ValueError('use 20 ms steps and allow >=950 ms between sweeps')
    if c['verified'] is not True:
        raise ValueError('unverified')
    a0,_,a1 = c['A']
    low,_,high = c['B']
    def action(key, move):
        move(1, high, 200)
        wait(key, 120)
        move(0, a0, 200)
        wait(key, 100)
        origin = time.ticks_ms()
        for i,(t,d) in enumerate(events):
            left = t-time.ticks_diff(time.ticks_ms(),origin)
            if left < -30:
                raise RuntimeError('timing overrun; stopped')
            wait(key, max(0,left))
            move(1, low, 140)
            wait(key, 80)
            print('SWEEP', i+1, time.ticks_diff(time.ticks_ms(),origin), d)
            move(0, a1, d)
            wait(key, 60)
            move(1, high, 140)
            wait(key, 80)
            move(0, a0, 140)
            wait(key, 60)
    drive(c, action)

def single(duration=240):
    run(calibration(True), [(0, duration)])

def study():
    order = 'pmf fpm mfp mpf fmp pfm pmf mfp fpm pfm'.replace(' ','')
    duration = {'p':240,'m':180,'f':120}
    run(calibration(True), [(i*2000, duration[k]) for i,k in enumerate(order)])

def play():
    c = calibration(True)
    profile = read('profile.json')
    if (profile['source'] != 'bench' or profile['approved'] is not True
            or profile['device'] != c['device'] or profile['setup'] != c['setup']
            or profile['calibration'] != [c['A'],c['B']]):
        raise ValueError('requires a matching reviewed bench profile')
    events = []
    for t,k in read('phrase.json')['events']:
        row = profile['levels'][k]
        lag = bounded(row['latency_ms'], 0, 320)
        events.append((bounded(t,0,180000)-lag, row['sweep_ms']))
    start = events[0][0]
    run(c, [(t-start,d) for t,d in events])
