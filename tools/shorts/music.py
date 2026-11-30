import numpy as np, wave, sys
SR=44100; BPM=84; beat=60/BPM; dur=float(sys.argv[2]); seed=int(sys.argv[3])
rng=np.random.default_rng(seed)
n=int(SR*dur); t=np.arange(n)/SR; out=np.zeros(n)
progs=[[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]]  # Am7 Fmaj7 Cmaj7 G7
progs=progs[seed%4:]+progs[:seed%4]
bar=4*beat
def hz(m): return 440*2**((m-69)/12)
for i in range(int(dur/bar)+1):
    s=int(i*bar*SR); e=min(n,int((i+1)*bar*SR))
    if s>=n: break
    tt=np.arange(e-s)/SR; env=np.minimum(1,tt/0.6)*np.exp(-tt/5)
    for m in progs[i%4]:
        f=hz(m); out[s:e]+=0.05*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.5))*(1+0.1*np.sin(2*np.pi*0.3*tt))
    bm=progs[i%4][0]-24; out[s:e]+=0.12*env*np.sin(2*np.pi*hz(bm)*tt)
# drums
for k in range(int(dur/beat)):
    s=int(k*beat*SR)
    if k%2==0:
        L=int(0.25*SR); tt=np.arange(min(L,n-s))/SR
        out[s:s+len(tt)]+=0.35*np.sin(2*np.pi*(50+90*np.exp(-tt*30))*tt)*np.exp(-tt*12)
    else:
        L=int(0.2*SR); tt=np.arange(min(L,n-s))/SR
        out[s:s+len(tt)]+=0.12*rng.normal(size=len(tt))*np.exp(-tt*25)
    for h in (0,0.5):
        hs=s+int(h*beat*SR); L=int(0.05*SR); tt=np.arange(min(L,max(0,n-hs)))/SR
        if len(tt): out[hs:hs+len(tt)]+=0.04*rng.normal(size=len(tt))*np.exp(-tt*80)
# soft lowpass
k=np.ones(6)/6; out=np.convolve(out,k,'same')
fade=np.minimum(1,np.minimum(t/1.0,(dur-t)/1.5)); out*=fade
out=out/np.max(np.abs(out))*0.5
st=np.stack([out,np.roll(out,int(0.012*SR))],1)
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
