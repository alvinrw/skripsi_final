import sys,glob,os,numpy as np,warnings;warnings.filterwarnings('ignore')
sys.path.insert(0,'/tmp/w/src')
from audio_io import load_and_segment
from residual_features import residual_feature_vector as rf
from modulation_features import modulation_features as mf
from multiprocessing import Pool
O=[8,10,12,14,16,18,20,24,30]
def f(p):
    s,_=load_and_segment(p);r=[np.nanmean([rf(a,order=o) for a in s],0) for o in O]
    return np.concatenate(r+[np.nanmean([mf(a) for a in s],0)]),len(s)
if __name__=='__main__':
    F=sorted(p for p in glob.glob('/tmp/w/x/[0-9]*.*'));assert len(F)==272
    with Pool(4) as q:R=q.map(f,F,chunksize=4)
    np.savez('/tmp/w/ext.npz',X=np.stack([a for a,_ in R]),n=[b for _,b in R],orde=O)
