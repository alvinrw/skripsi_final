import sys;sys.path.insert(0,'/tmp/w/s')
from uji import *
import pickle,glob
from scipy.stats import rankdata
V=[pickle.load(open(f,'rb')) for f in sorted(glob.glob('/tmp/w/h/*.pkl'))]
K={(r['uji'],r['nama'],r['orde'],r['model']):Q for r,Q in V}
g=np.random.default_rng(1);B={}
for s in('validation','test'):
    # klaster = penutur/rekaman asal; kembar ikut karena id sumber sama
    h=pd.factorize(D[s][0].utterance_id.str.replace(r'^(real|fake)_','',regex=True).str.replace(r'_[0-9a-f]{6}_chunk\d+$','',regex=True))[0]
    o=np.argsort(h,kind='stable');st=np.r_[0,np.flatnonzero(np.diff(h[o]))+1,len(h)];n=h.max()+1
    print(s,'klaster',n)
    B[s]=[np.concatenate([o[st[i]:st[i+1]] for i in g.integers(0,n,n)]) for _ in range(300)]
def auc(q,y):
    r=rankdata(q);a=y.sum();return (r[y==1].sum()-a*(a+1)/2)/(a*(len(y)-a))
F='Semua 22 (skripsi)';RM='Residual + modulasi';W=[]
for m in('svm','rf','xgb'):
    for a,b in((('fitur','Residual saja',16),('fitur',F,16)),(('fitur','12 fitur teratas',16),('fitur',F,16)),(('orde',RM,20),('orde',RM,16)),(('orde',RM,24),('orde',RM,16)),(('orde',RM,30),('orde',RM,16)),(('orde',RM,12),('orde',RM,16))):
        o=[]
        for s in B:
            y=D[s][0].label.values;p,q=K[(*a,m)][s],K[(*b,m)][s];d=[auc(p[i],y[i])-auc(q[i],y[i]) for i in B[s]];o+=[round(auc(p,y)-auc(q,y),4),*np.percentile(d,[2.5,97.5]).round(4)]
        W.append((m,a[1],a[2],*o));print(*W[-1])
pd.DataFrame(W,columns=['model','susunan','orde','sel_val','val_bawah','val_atas','sel_uji','uji_bawah','uji_atas']).to_pickle('bv.pkl')
