"""Uji isi fitur: 15 kombinasi statistik MFCC dan varian LFCC (20 koefisien). Setelan model sama dengan configs/baseline.yaml.
Jalankan: python 4_uji_isi_fitur.py <fitur_40_koefisien.npz> <fitur_lfcc_delta_kuartil.npz> <folder results> <keluaran.csv>
Hanya membaca data; tidak menyimpan model dan tidak mengubah folder results.
Angka di Excel memakai SVC dari scikit-learn-intelex (jauh lebih cepat);
SVC scikit-learn biasa bisa berbeda sampai sekitar 0,001 pada AUC."""
import sys,numpy as np,pandas as pd
try:
    from sklearnex.svm import SVC
except ImportError:
    from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,roc_curve,accuracy_score
from xgboost import XGBClassifier
ST=['mean','std','q25','q75']
from itertools import combinations
mf=lambda st,n=20:[f'{o}_{s}_{i:02d}' for o in('mfcc','mfcc_d1','mfcc_d2') for s in st for i in range(n)]
lf=lambda o,st:[f'L{a}_{s}_{i:02d}' for a in o for s in st for i in range(20)]
z,q=np.load(sys.argv[1]),np.load(sys.argv[2])
F=pd.concat([pd.DataFrame(z['mfcc'],columns=mf(ST,40),index=z['utterance_id']),pd.DataFrame(q['lfcc'],columns=lf((0,1,2),ST),index=q['utterance_id'])],axis=1)
D={}
for s in('train','validation','test'):
    d=pd.read_csv(f'{sys.argv[3]}/features_{s}.csv',usecols=['utterance_id','label']);D[s]=(F.loc[d.utterance_id],d.label.values)
A=['mean','std']
V={'MFCC '+'+'.join(c):mf(c) for n in(4,3,2,1) for c in combinations(ST,n)}
V|={'LFCC skripsi':lf([0],A),'LFCC + delta':lf([0,1],A),'LFCC + delta + delta2':lf([0,1,2],A),'LFCC hanya delta + delta2':lf([1,2],A),'LFCC + kuartil':lf([0],ST),'LFCC lengkap':lf([0,1,2],ST),'LFCC mean':lf([0],['mean']),'LFCC std':lf([0],['std'])}
V|={'MFCC + '+k:mf(ST)+V[k] for k in('LFCC skripsi','LFCC + delta + delta2','LFCC lengkap')}
R=[]
for g,c in V.items():
    for m in('svm','xgb'):
        clf=SVC(C=10,kernel='rbf',class_weight='balanced',cache_size=2000) if m=='svm' else XGBClassifier(n_estimators=200,max_depth=6,learning_rate=.05,eval_metric='logloss',random_state=42)
        p=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),clf).fit(D['train'][0][c].values,D['train'][1])
        r=dict(fitur=g,jumlah_fitur=len(c),model=m)
        for s in('validation','test'):
            X,y=D[s];q=p.decision_function(X[c].values) if m=='svm' else p.predict_proba(X[c].values)[:,1]
            if s=='validation':a,b,t=roc_curve(y,q);h=t[np.argmin(abs(1-b-a))]
            r[s+'_auc']=roc_auc_score(y,q);r[s+'_akurasi']=accuracy_score(y,q>=h)
        print(r,flush=True);R.append(r)
pd.DataFrame(R).to_csv(sys.argv[4],sep=';',decimal=',',index=False)
