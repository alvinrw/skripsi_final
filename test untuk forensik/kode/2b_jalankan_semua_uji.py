import sys;sys.path.insert(0,'/tmp/w/s')
from uji import *
import pickle,os
w=int(sys.argv[1]);X,y=data('train','csv');g=model('xgb').fit(X.values,y)
urut=[c for _,c in sorted(zip(-g.feature_importances_,X.columns))]
if w==0:print(urut,flush=True)
J=[('Semua 22 (skripsi)',RES+MOD),('Residual saja',RES),('Modulasi saja',MOD),
 ('Rata-rata saja + modulasi',RES[:5]+MOD),('Rata-rata & simpangan baku + modulasi',RES[:10]+MOD),('Rata-rata & median + modulasi',RES[:5]+RES[10:]+MOD),
 ('Tanpa 4 pita modulasi',RES+MOD[4:]),('Tanpa centroid, entropi, kedalaman',RES+MOD[:4])]
J+=[(f'Tanpa residual {c}',[a for a in RES if not a.startswith(f'res_{c}_')]+MOD) for c in C5]
J+=[(f'{k} fitur teratas',urut[:k]) for k in(3,5,8,10,12,15,18,20)]
T=[('fitur',n,c,'csv',m) for n,c in J for m in('svm','rf','xgb')]+[('orde',n,c,int(o),m) for o in ORD for n,c in(('Residual + modulasi',RES+MOD),('Residual saja',RES)) for m in('svm','rf','xgb')]
T.sort(key=lambda t:('rf','svm','xgb').index(t[4]))
for j,(u,n,c,o,m) in enumerate(T):
    if j%4!=w:continue
    r,Q=jalan(n,c,m,o);r['uji']=u;pickle.dump((r,Q),open(f'/tmp/w/h/{j:03d}.pkl','wb'))
