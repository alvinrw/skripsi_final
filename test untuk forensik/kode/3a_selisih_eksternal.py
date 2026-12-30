import sys;sys.path.insert(0,'/tmp/w/s')
import pickle,glob,numpy as np,pandas as pd
from scipy.stats import rankdata
pd.set_option('display.width',250,'display.max_rows',200,'display.max_columns',30)
P=pd.read_csv('/tmp/w/x/pred.csv');y=P.label.values
V=[pickle.load(open(f,'rb')) for f in sorted(glob.glob('/tmp/w/h/*.pkl'))]
# penutur eksternal = nama folder sebelum nama berkas
sp=P.rel_path.str.split('\\').str[-2].str.lower().values;U=np.unique(sp);print(len(U),U)
def auc(q,ix):
    r=rankdata(q[ix]);t=y[ix];n1=t.sum();n0=len(t)-n1;return (r[t==1].sum()-n1*(n1+1)/2)/(n0*n1)
g=np.random.default_rng(42);G=[np.flatnonzero(sp==u) for u in U]
BS=[np.concatenate([G[i] for i in g.integers(0,len(U),len(U))]) for _ in range(2000)]
dv=pd.read_csv('/tmp/w/k_validation.csv');
R=[]
base={}
for r,Q in V:
    b=np.array([auc(Q['external'],i) for i in BS]);r['_b']=b;r['external_ci_bawah'],r['external_ci_atas']=np.percentile(b,[2.5,97.5])
    k=(r['uji'],r['model'],r['nama'] if r['uji']=='orde' else '')
    if (r['uji']=='orde' and r['orde']==16) or r['nama'].startswith('Semua'):base[k]=(r['external_auc'],b)
for r,Q in V:
    k=(r['uji'],r['model'],r['nama'] if r['uji']=='orde' else '');a,b=base[k];d=r.pop('_b')-b
    r['selisih_ext']=r['external_auc']-a;r['sel_bawah'],r['sel_atas']=np.percentile(d,[2.5,97.5]);r['berarti']=bool(r['sel_bawah']>0 or r['sel_atas']<0);R.append(r)
D=pd.DataFrame(R).drop(columns='detik');D.to_pickle('/tmp/w/rekap.pkl')
c=['nama','orde','n','model','validation_auc','test_auc','validation_auc_tanpa_kembar','test_auc_tanpa_kembar','external_auc','selisih_ext','sel_bawah','sel_atas','berarti']
for u in('fitur','orde'):
    for m in('svm','rf','xgb'):print(D[(D.uji==u)&(D.model==m)][c].sort_values(['nama','orde'] if u=='orde' else 'validation_auc').round(3).to_string(index=False))
