"""Uji fitur forensik. Setelan model sama dengan configs/baseline.yaml.
Hanya membaca data; tidak menyimpan model."""
import sys,json,time,numpy as np,pandas as pd
from sklearnex.svm import SVC
from sklearnex.ensemble import RandomForestClassifier as RFx
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,roc_curve,accuracy_score
from xgboost import XGBClassifier
Z=np.load('/tmp/w/orde.npz');Z={k:Z[k] for k in Z};ORD=list(Z['orde']);IX=pd.Index(Z['utterance_id'])
C5=['energy','entropy','pred_error','irregularity','kurtosis'];ST=['mean','std','median']
RES=[f'res_{c}_{s}' for s in ST for c in C5]
MOD=['mod_band_0.5_2','mod_band_2_4','mod_band_4_8','mod_band_8_20','mod_centroid','mod_entropy','mod_depth']
D={}
for s in('train','validation','test'):
    d=pd.read_csv(f'/tmp/w/k_{s}.csv').rename(columns=lambda c:c.replace('_p16',''));D[s]=(d,IX.get_indexer(d.utterance_id))
    assert (D[s][1]>=0).all()
E=np.load('/tmp/w/ext.npz')['X'];P=pd.read_csv('/tmp/w/x/pred.csv');yE=P.label.values
def data(s,o):
    if s=='external':
        j=ORD.index(16 if o=='csv' else o);R,M=E[:,j*15:j*15+15],E[:,135:]
        return pd.DataFrame(np.hstack([R,M]),columns=RES+MOD),yE
    d,i=D[s]
    if o=='csv':return d[RES+MOD],d.label.values
    return pd.concat([pd.DataFrame(Z['residual'][i,ORD.index(o)],columns=RES),d[MOD]],axis=1),d.label.values
# kembar: audio identik yang muncul dengan dua label
A=pd.concat([pd.DataFrame(dict(h=Z['hash_audio'][D[s][1]],y=D[s][0].label)) for s in D]);k=A.groupby('h').y.nunique();KB=set(k[k>1].index)
nk={s:~np.isin(Z['hash_audio'][D[s][1]],list(KB)) for s in D}
def model(m):
    return {'svm':lambda:SVC(C=10,kernel='rbf',class_weight='balanced',cache_size=1500),
     'rf':lambda:RandomForestClassifier(200,class_weight='balanced',random_state=42,n_jobs=1),
     'xgb':lambda:XGBClassifier(n_estimators=200,max_depth=6,learning_rate=.05,eval_metric='logloss',random_state=42,n_jobs=1)}[m]()
def jalan(nama,cols,m,o='csv'):
    t=time.time();X,y=data('train',o);p=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),model(m)).fit(X[cols].values,y)
    r=dict(nama=nama,model=m,orde=16 if o=='csv' else int(o),n=len(cols));Q={}
    for s in('validation','test','external'):
        X,y=data(s,o);q=p.decision_function(X[cols].values) if m=='svm' else p.predict_proba(X[cols].values)[:,1];q=np.ravel(q)
        if s=='validation':a,b,h=roc_curve(y,q);th=h[np.argmin(abs(1-b-a))]
        r[s+'_auc']=roc_auc_score(y,q);r[s+'_akurasi']=accuracy_score(y,q>=th)
        if s!='external':r[s+'_auc_tanpa_kembar']=roc_auc_score(y[nk[s]],q[nk[s]])
        Q[s]=q.astype('f4')
    r['detik']=time.time()-t;return r,Q
