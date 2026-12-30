"""Uji jumlah koefisien. Setelan model sama dengan configs/baseline.yaml.
Jalankan: python 2_uji_koefisien.py <fitur_40_koefisien.npz> <folder results> <keluaran.csv>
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
mf=lambda n:[f'{o}_{s}_{i:02d}' for o in('mfcc','mfcc_d1','mfcc_d2') for s in ST for i in range(n)]
lf=lambda n:[f'lfcc_{s}_{i:02d}' for s in('mean','std') for i in range(n)]
z=np.load(sys.argv[1]);F=pd.DataFrame(np.hstack([z['mfcc'],z['lfcc']]),columns=mf(40)+lf(40),index=z['utterance_id'])
D={}
for s in('train','validation','test'):
    d=pd.read_csv(f'{sys.argv[2]}/features_{s}.csv',usecols=['utterance_id','label']);D[s]=(F.loc[d.utterance_id],d.label.values)
R=[]
for g,fn in{'mfcc':mf,'lfcc':lf,'gabung':lambda n:mf(n)+lf(n)}.items():
    for k in(5,10,13,15,20,25,30,40):
        for m in('svm','xgb'):
            c=fn(k);clf=SVC(C=10,kernel='rbf',class_weight='balanced',cache_size=2000) if m=='svm' else XGBClassifier(n_estimators=200,max_depth=6,learning_rate=.05,eval_metric='logloss',random_state=42)
            p=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),clf).fit(D['train'][0][c].values,D['train'][1])
            r=dict(fitur=g,koefisien=k,jumlah_fitur=len(c),model=m)
            for s in('validation','test'):
                X,y=D[s];q=p.decision_function(X[c].values) if m=='svm' else p.predict_proba(X[c].values)[:,1]
                if s=='validation':a,b,t=roc_curve(y,q);h=t[np.argmin(abs(1-b-a))]
                r[s+'_auc']=roc_auc_score(y,q);r[s+'_akurasi']=accuracy_score(y,q>=h)
            print(r,flush=True);R.append(r)
pd.DataFrame(R).to_csv(sys.argv[3],sep=';',decimal=',',index=False)
