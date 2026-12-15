#!/usr/bin/env python3
"""Repeated-frame + repeated-audio check for a finished video (Dec 15, Skydive v3). usage: python3 tools/rep_check.py FILE. Prints JSON; video_ok and audio_ok must both be true before a video is reported."""
import sys, json, subprocess, numpy as np
f = sys.argv[1]
W, H = 48, 86
def frames(f):
    p = subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True)
    return np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W).astype(np.float32)
def fps_of(f):
    r = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip()
    a,b = r.split('/'); return float(a)/float(b)
fps = fps_of(f); F = frames(f); n = len(F)
flag = np.zeros(n,bool); src = np.zeros(n,int)
for i in range(1,n):
    if np.abs(F[i]-F[i-1]).mean() <= 1.5: continue
    best=1e9; bk=0
    for k in range(4,46):
        if i-k<0: break
        d=np.abs(F[i]-F[i-k]).mean()
        if d<best: best,bk=d,k
    if best<0.8: flag[i]=True; src[i]=i-bk
vruns=[]; i=0
while i<n:
    if flag[i]:
        j=i
        while j+1<n and flag[j+1]: j+=1
        if j-i+1>=3: vruns.append(dict(start=round(i/fps,3),end=round((j+1)/fps,3),frames=[i,j],copy_of=round(src[i]/fps,3)))
        i=j+1
    else: i+=1
# audio
SR=16000
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
win=int(.12*SR); hop=int(.02*SR); lo=int(.1*SR); hi=int(.9*SR)
cs=np.concatenate([[0],np.cumsum(a*a)])
hits=[]
for s in range(hi, len(a)-win, hop):
    w=a[s:s+win]; rms=np.sqrt((w*w).mean())
    if rms < 10**(-35/20): continue
    seg=a[s-hi:s-lo+win]
    L=len(seg)-win+1
    c=np.fft.irfft(np.fft.rfft(seg,len(seg)+win)*np.conj(np.fft.rfft(w,len(seg)+win)))[:L]
    e=cs[s-hi+win:s-hi+win+L]-cs[s-hi:s-hi+L]
    r=c/np.sqrt(np.maximum(e,1e-12)*(w*w).sum())
    k=int(np.argmax(r))
    if r[k]>0.95: hits.append((s/SR, float(r[k]), (hi-k)/SR))
aruns=[]
for t,r,lag in hits:
    if aruns and t-aruns[-1]['end']<=0.06: aruns[-1]['end']=round(t+.12,3); aruns[-1]['maxr']=max(aruns[-1]['maxr'],round(r,3))
    else: aruns.append(dict(start=round(t,3),end=round(t+.12,3),lag=round(lag,3),maxr=round(r,3)))
res=dict(file=f,fps=fps,frames=n,dur=round(n/fps,3),video_repeats=vruns,audio_repeats=aruns,video_ok=not vruns,audio_ok=not aruns)
print(json.dumps(res))
