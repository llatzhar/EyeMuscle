"""Original 120 BPM music-box phrase. Wrap ringing notes across the loop."""
from array import array
from math import exp, sin, tau
from pathlib import Path
import os
import wave

rate = 48000
mix = [0.] * (8*rate)

def note(beat, midi, gain, decay, bell=False):
    offset = round(beat * rate / 2)
    w = tau * 440 * 2**((midi-69)/12)
    for i in range(round(rate*1.8)):
        t = i/rate
        env = min(1,t/.006) * exp(-decay*t) * min(1,(1.8-t)*10)
        s = sin(w*t) + .24*sin(2*w*t)*exp(-5*t)
        if bell:
            s += .18*exp(-9*t)*sin(3.98*w*t)+.085*exp(-16*t)*sin(6.8*w*t)
        mix[(offset+i)%len(mix)] += gain*env*s

for bar,(bass,fifth,chord) in enumerate([(48,55,[60,64,67]),(45,52,[60,64,69]),(41,48,[57,60,65]),(43,50,[59,62,67])]):
    for j,b in enumerate([bass,fifth,bass+12,fifth]):
        beat = bar*4+j
        note(beat,b,.23 if not j%2 else .14,6)
        for k,n in enumerate(chord):
            note(beat+.5+.025*k,n,.05,8)
for i,n in enumerate([76,79,84,0,83,79,76,0, 72,76,81,0,84,0,79,76,
                      77,81,84,0,88,84,81,0, 79,0,74,76,77,74,71,0]):
    if n:
        note(i/2,n,.135 if i%2 else .17,4.4,True)
with wave.open(str(Path(os.environ.get('STEREO_OUTPUT',Path(__file__).parent))/'bells.wav'),'wb') as out:
    out.setparams((1,2,rate,0,'NONE',''))
    scale = 16000 / max(map(abs, mix))
    out.writeframes(array('h',(round(scale*x) for x in mix)).tobytes())

