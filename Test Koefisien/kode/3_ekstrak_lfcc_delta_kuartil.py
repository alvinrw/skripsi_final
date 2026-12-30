"""Ekstraksi LFCC 20 koefisien + delta + delta-delta x 4 statistik = 240 (hanya numpy).
Rumus disamakan dengan src/spectral_features.py dan src/lfcc.py; 20 koefisien
pertama dicocokkan dengan features_*.csv milik skripsi. Hanya membaca audio."""
import sys,os,time,wave,csv
import numpy as np
SR,NF,HOP,WIN,N=16000,512,160,400,40
w=0.5-0.5*np.cos(2*np.pi*np.arange(WIN)/WIN)
def h2m(f):
    f=np.asarray(f,float);return np.where(f>=1000,15+np.log(np.maximum(f,1e-9)/1000)/(np.log(6.4)/27),f/(200/3))
def m2h(m):
    m=np.asarray(m,float);return np.where(m>=15,1000*np.exp(np.log(6.4)/27*(m-15)),m*200/3)
F=np.arange(NF//2+1)*SR/NF
def melfb(n=128):
    e=m2h(np.linspace(0,h2m(8000.),n+2));d=np.diff(e);r=e[:,None]-F
    return np.maximum(0,np.minimum(-r[:-2]/d[:-1,None],r[2:]/d[1:,None]))*(2/(e[2:]-e[:-2]))[:,None]
def linfb(n=40):
    e=np.linspace(0,8000,n+2);l,c,r=e[:-2,None],e[1:-1,None],e[2:,None]
    return np.maximum(0,np.minimum((F-l)/(c-l+1e-9),(r-F)/(r-c+1e-9)))
def dctm(k,n):
    D=np.sqrt(2/n)*np.cos(np.pi*np.arange(k)[:,None]*(2*np.arange(n)+1)/(2*n));D[0]/=np.sqrt(2);return D
def savgol(T,o,W=9):
    H=W//2;M=np.zeros((T,T));P=np.linalg.pinv(np.vander(np.arange(-H,H+1.),o+1,increasing=True))
    g=P[o]*(1 if o==1 else 2)
    for t in range(H,T-H):M[t,t-H:t+H+1]=g
    for t in range(H):M[t,:W]=g;M[T-1-t,T-W:]=g
    return M
MEL,LIN,DM,DL=melfb(),linfb(),dctm(N,128),dctm(N,40)
def frames(x,pad,off,n):
    y=np.pad(x,pad);i=off+HOP*np.arange(n)[:,None]+np.arange(WIN)
    return np.abs(np.fft.rfft(y[i]*w,NF,axis=1)).T**2
C={}
def stat(m,q=True):
    a=[m.mean(1),m.std(1)]
    if q:a+=[*np.percentile(m,[25,75],axis=1)]
    return np.concatenate(a)
def fitur(x):
    T=1+len(x)//HOP
    if T not in C:C[T]=(savgol(T,1).T,savgol(T,2).T)
    p=frames(x,256,56,T)                      # librosa: center, jendela 400 di tengah 512
    s=10*np.log10(np.maximum(1e-10,MEL@p));s=np.maximum(s,s.max()-80)
    m=DM@s
    T2=1+len(x)//HOP
    q=frames(x,200,0,T2)/w.sum()**2           # scipy.signal.stft: scaling spectrum
    l=DL@np.log(LIN@q+1e-8)
    return np.concatenate([stat(m),stat(m@C[T][0]),stat(m@C[T][1])]),stat(l,False)
def baca(p):
    with wave.open(p) as f:
        assert f.getframerate()==SR and f.getsampwidth()==2 and f.getnchannels()==1,p
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2')/32768.
    x=x/max(np.abs(x).max(),1e-6)
    if len(x)<32000:x=np.pad(x,(0,32000-len(x)))
    return [x[i:i+32000] for i in range(0,len(x)-31999,32000)]
def f(t):
    r=[]
    for x in baca(t[1]):
        T=1+len(x)//HOP
        if T not in C:C[T]=(savgol(T,1).T,savgol(T,2).T)
        l=DL[:20]@np.log(LIN@(frames(x,200,0,T)/w.sum()**2)+1e-8)
        r.append(np.concatenate([stat(l),stat(l@C[T][0]),stat(l@C[T][1])]))
    return t[0],np.mean(r,0)
# Jalankan: python 3_ekstrak_lfcc_delta_kuartil.py <folder skripsi_residual_modulasi> <keluaran.npz>
if __name__=='__main__':
    from multiprocessing import Pool
    P,O=sys.argv[1],sys.argv[2]
    L=[(r['utterance_id'],os.path.join(P,r['file_path'])) for r in csv.DictReader(open(os.path.join(P,'manifests/split_manifest_2s.csv'),encoding='utf-8-sig'))]
    with Pool() as p:r=p.map(f,L,chunksize=50)
    np.savez_compressed(O,utterance_id=np.array([a[0] for a in r]),lfcc=np.stack([a[1] for a in r]).astype('f4'))
