import json, math, os, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
p=Path(__file__).parent; out=p/'out'; out.mkdir(exist_ok=True)
sr=48000; dur=32; n=sr*dur; voice=np.zeros(n); rng=np.random.default_rng(42)
model=os.environ['PIPER_MODEL']
scenes=json.loads((p/'timeline.json').read_text(encoding='utf-8'))
def call(args,**kw): subprocess.run(args,check=True,**kw)
def tc(t):
    cs=round(t*100);return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'
def srt(t):
    ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','WrapStyle: 2','[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding','Style: Caption,DejaVu Sans,55,&H00F5F5F5,&H00F5F5F5,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,80,170,400,1','Style: Label,DejaVu Sans,32,&H00D5E4F7,&H00D5E4F7,&H00000000,&H50000000,-1,0,0,0,100,100,0,0,1,2,1,7,88,90,220,1','Style: Number,DejaVu Sans,142,&H0080C4F4,&H0080C4F4,&H00101010,&H60000000,-1,0,0,0,100,100,0,0,1,4,2,7,88,90,1050,1','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
subs=[];k=0
for i,c in enumerate(scenes):
    wav=out/f'voice{i}.wav'
    call([sys.executable,'-m','piper','--model',model,'--output_file',str(wav)],input=c['say']+'\n',text=True)
    a,rate=sf.read(wav,dtype='float64'); a=a.mean(axis=1) if a.ndim>1 else a
    active=np.flatnonzero(np.abs(a)>.007)
    if active.size:a=a[max(0,active[0]-int(rate*.04)):min(len(a),active[-1]+int(rate*.09))]
    a=resample_poly(a,sr//math.gcd(sr,rate),rate//math.gcd(sr,rate))
    room=3.72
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
    a=np.tanh(a*1.35)/1.35
    start=round((c['t0']+.12)*sr);voice[start:start+len(a)]+=a
    # Phrase timing based on measured spoken line length; exact word timings not claimed.
    begin=c['t0']+.10; end=min(c['t1']-.03,begin+len(a)/sr+.2)
    weights=[max(1,len(x)) for x in c['caps']]; total=sum(weights); acc=0
    for j,cap in enumerate(c['caps']):
        b=begin+(end-begin)*acc/total;acc+=weights[j];e=begin+(end-begin)*acc/total
        if j==len(weights)-1:e=c['t1']-.03
        ass.append(f'Dialogue: 2,{tc(b)},{tc(e)},Caption,,0,0,0,,{cap}')
        k+=1;subs.extend([str(k),f'{srt(b)} --> {srt(e)}',cap,''])
for a,b,label,number in [(12,16,'VENUS-TRANSIT 2012 / NASA · SDO','225'),(20,24,'SONNE / NASA · SDO',''),(24,28,'VENUS-OBERFLÄCHE / NASA · GSFC / VISUALISIERUNG','117')]:
    ass.append(f'Dialogue: 1,{tc(a)},{tc(b)},Label,,0,0,0,,{label}')
    if number:ass.append(f'Dialogue: 1,{tc(a+.15)},{tc(b)},Number,,0,0,0,,{number}')
(out/'captions.ass').write_text('\n'.join(ass)+'\n',encoding='utf-8')
(out/'subtitles_de.srt').write_text('\n'.join(subs),encoding='utf-8')
t=np.arange(n)/sr; fade=np.minimum(1,np.minimum(t/.75,(dur-t)/.8)); score=np.zeros(n)
for f,amp,phase in [(55,.016,0),(82.41,.016,1),(110,.008,2),(164.81,.008,3),(220,.004,4),(329.63,.002,5)]:
    score+=amp*np.sin(2*np.pi*f*t+.22*np.sin(2*np.pi*.16*t+phase))*(.5+.5*np.sin(2*np.pi*.075*t+phase)**2)
for start in range(0,32,4):
    j=start*sr;length=min(n-j,int(sr*1.7));tt=np.arange(length)/sr
    score[j:j+length]+=.06*np.sin(2*np.pi*(62*tt-10*tt**2))*np.exp(-tt*4)+.012*np.sin(2*np.pi*659.25*tt)*np.exp(-tt*3.4)
duck=1-.30*np.minimum(1,np.abs(voice)*4)
score*=fade*duck
mix=np.column_stack([voice+score,voice+score*.94]);sf.write(out/'mix.wav',np.clip(mix,-.97,.97),sr,subtype='PCM_24')
