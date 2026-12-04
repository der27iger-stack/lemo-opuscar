import json, math, os, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt, sosfiltfilt
from scipy.ndimage import gaussian_filter1d
p=Path(__file__).parent; out=p/'out'; out.mkdir(exist_ok=True)
sr=48000; dur=30; n=sr*dur; voice=np.zeros(n); rng=np.random.default_rng(42)
model=os.environ['PIPER_MODEL']
def call(args,**kw): subprocess.run(args,check=True,**kw)
for i,c in enumerate(json.loads((p/'timeline.json').read_text(encoding='utf-8'))):
    wav=out/f'voice{i}.wav'
    call([sys.executable,'-m','piper','--model',model,'--output_file',str(wav)],input=c['say']+'\n',text=True)
    a,rate=sf.read(wav,dtype='float64'); a=a.mean(axis=1) if a.ndim>1 else a
    active=np.flatnonzero(np.abs(a)>.006)
    if active.size:a=a[max(0,active[0]-int(rate*.04)):min(len(a),active[-1]+int(rate*.10))]
    a=resample_poly(a,sr//math.gcd(sr,rate),rate//math.gcd(sr,rate))
    room=c['t1']-c['t0']-.35
    if len(a)>room*sr:
        ratio=len(a)/(room*sr)
        if ratio>1.8: raise RuntimeError(f'Spoken line too long: {i}')
        temp=out/f'voice{i}-trim.wav';sf.write(temp,a,sr)
        fitted=out/f'voice{i}-fit.wav'
        call(['ffmpeg','-v','error','-y','-i',str(temp),'-af',f'atempo={ratio:.6f}',str(fitted)])
        a,_=sf.read(fitted)
    a=a[:int(room*sr)]
    if not len(a):raise RuntimeError('Empty speech')
    a=a/(np.max(np.abs(a))+1e-8)*.70
    a=np.tanh(a*1.4)/1.4
    start=round((c['t0']+.12)*sr);voice[start:start+len(a)]+=a
t=np.arange(n)/sr
fade=np.minimum(1,np.minimum(t/.75,(dur-t)/1.3))
score=np.zeros(n)
for f,amp,phase in [(82.41,.016,0),(123.47,.009,1),(164.81,.008,2),(246.94,.004,3),(329.63,.003,4)]:
    score+=amp*np.sin(2*np.pi*f*t+.22*np.sin(2*np.pi*.16*t+phase))*(.6+.4*np.sin(2*np.pi*.055*t+phase)**2)
for start in [0,4.5,10,15.5,20,25.5]:
    j=int(start*sr);length=min(n-j,int(sr*1.7));tt=np.arange(length)/sr
    score[j:j+length]+=.035*np.sin(2*np.pi*(62*tt-10*tt**2))*np.exp(-tt*4)+.011*np.sin(2*np.pi*659.25*tt)*np.exp(-tt*3.4)
voice=sosfilt(butter(2,75,btype='highpass',fs=sr,output='sos'),voice)
env=gaussian_filter1d(np.abs(voice)[::480],sigma=4)
duck=1-.63*np.minimum(1,np.interp(t,np.arange(len(env))*.01,env)*12)
score*=fade*duck
# Low-level stereo cinematic texture, original and deterministic.
noise=sosfilt(butter(2,[300,1800],btype='bandpass',fs=sr,output='sos'),rng.normal(0,1,n))
score+=noise*.003*fade*duck
mix=np.column_stack([voice+score,voice+np.roll(score,300)*.91])
sf.write(out/'mix.wav',np.clip(mix,-.97,.97),sr,subtype='PCM_24')
