"""German offline preview voice and original synthetic soundtrack."""
import json, math, subprocess, wave, array, sys
from pathlib import Path
p=Path(__file__).parent
out=p/'out'; out.mkdir(exist_ok=True)
sr=24000; duration=30; count=sr*duration
voice=array.array('h',[0])*count
for i,c in enumerate(json.loads((p/'timeline.json').read_text(encoding='utf-8'))):
    words=c['text'].replace('243','zweihundertdreiundvierzig').replace('225','zweihundertfünfundzwanzig').replace('18','achtzehn')
    raw=out/f'line{i}.wav'; pcm=out/f'line{i}.pcm'
    subprocess.run(['espeak-ng','-v','de','-s','165','-w',str(raw),words],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-ar',str(sr),'-ac','1','-f','s16le',str(pcm)],check=True)
    data=array.array('h'); data.frombytes(pcm.read_bytes())
    if sys.byteorder!='little': data.byteswap()
    room=c['t1']-c['t0']-.35
    if len(data)/sr>room:
        speed=len(data)/sr/room
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',f'atempo={speed:.6f}','-ar',str(sr),'-ac','1','-f','s16le',str(pcm)],check=True)
        data=array.array('h');data.frombytes(pcm.read_bytes())
        if sys.byteorder!='little': data.byteswap()
    offset=int((c['t0']+.12)*sr)
    for j,v in enumerate(data[:int(room*sr)]): voice[offset+j]=v
music=array.array('h')
for i,v in enumerate(voice):
    t=i/sr
    pulse=math.exp(-((t%1.5)*3.5))
    fade=min(1,t/.5,(duration-t)/.8)
    pad=(math.sin(2*math.pi*110*t)+.4*math.sin(2*math.pi*164.81*t))*.025
    pluck=math.sin(2*math.pi*440*t)*pulse*.018
    m=v*.8+32767*(pad+pluck)*fade
    music.append(int(max(-32768,min(32767,m))))
if sys.byteorder!='little': music.byteswap()
with wave.open(str(out/'mix.wav'),'wb') as f:
    f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes(music.tobytes())
