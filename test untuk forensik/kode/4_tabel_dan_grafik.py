import numpy as np,pandas as pd,shutil,os
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
O='/mnt/project-files/test_forensik/';os.makedirs(O+'kode',exist_ok=True)
D=pd.read_pickle('/tmp/w/rekap.pkl');B=pd.read_pickle('/tmp/w/bv.pkl')
NM={'svm':'SVM','rf':'Random Forest','xgb':'XGBoost'};CO={'svm':'#257de0','rf':'#f47230','xgb':'#00b894'}
C={'nama':'Susunan fitur','orde':'Orde LPC','n':'Jumlah fitur','model':'Model','validation_auc':'AUC validasi','test_auc':'AUC uji','external_auc':'AUC eksternal','validation_akurasi':'Akurasi validasi','test_akurasi':'Akurasi uji','external_akurasi':'Akurasi eksternal','validation_auc_tanpa_kembar':'AUC validasi tanpa kembar','test_auc_tanpa_kembar':'AUC uji tanpa kembar','selisih_ext':'Selisih AUC eksternal dari pembanding','sel_bawah':'Batas bawah 95%','sel_atas':'Batas atas 95%','berarti':'Selisih eksternal berarti?'}
D.rename(columns={'uji':'Uji',**C})[['Uji',*C.values()]].to_csv(O+'hasil_uji_forensik.csv',sep=';',decimal=',',index=False,encoding='utf-8-sig')
wb=Workbook();ws=wb.active;ws.title='Baca dulu'
for a in ['Uji fitur forensik dan orde LPC, 26 Desember 2026 (dibuat sesudah skripsi selesai)','','Pilihan terbaik dibaca dari kolom AUC validasi (hijau). AUC uji dan eksternal hanya untuk mengecek.','Pembanding selisih: 22 fitur (lembar Susunan fitur) atau orde 16 (lembar Orde).','Berarti = rentang 95% selisih AUC eksternal tidak memuat nol, bootstrap 2.000 kali per penutur (17 penutur, 272 file).','Belum dikoreksi untuk banyaknya pembandingan, jadi sebagian bisa muncul kebetulan.','Tanpa kembar = potongan audio identik yang berlabel Real sekaligus Fake tidak ikut dinilai (data latih tetap sama).','Akurasi memakai ambang EER dari validasi, juga untuk data eksternal. Akurasi eksternal di skripsi memakai ambang lain, jadi tidak sama.','N fitur teratas = urutan kepentingan XGBoost dari data latih.','Orde 16 di lembar Orde memakai fitur hasil ekstraksi ulang, sehingga bisa berbeda sedikit dari lembar Susunan fitur.']:ws.append([a])
ws.column_dimensions['A'].width=120;ws['A1'].font=Font(bold=True,size=13)
def lembar(t,d,k):
    w=wb.create_sheet(t);w.append([C[c] for c in k])
    for r in d[k].itertuples(index=False):w.append([NM.get(v,v) if isinstance(v,str) else ('ya' if v is True or v is np.True_ else 'tidak' if v is False or v is np.False_ else float(v) if isinstance(v,(float,np.floating)) else int(v)) for v in r])
    for c in w[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='1757AC');c.alignment=Alignment(wrap_text=True,vertical='center')
    w.row_dimensions[1].height=48;w.freeze_panes='A2';w.auto_filter.ref=w.dimensions
    for i,c in enumerate(k):
        L=w.cell(1,i+1).column_letter;w.column_dimensions[L].width=38 if c=='nama' else 14
        if d[c].dtype==float:
            for x in w[L][1:]:x.number_format='0.000'
    j=k.index('validation_auc')+1;im=k.index('model')+1;inm=k.index('nama')+1;b={}
    for r in range(2,w.max_row+1):
        q=(w.cell(r,im).value,w.cell(r,inm).value if t=='Orde' else '');b.setdefault(q,[]).append((w.cell(r,j).value,r))
    for v in b.values():w.cell(max(v)[1],j).fill=PatternFill('solid',fgColor='C6EFCE')
k=list(C);f=D[D.uji=='fitur'];o=D[D.uji=='orde'].sort_values(['nama','model','orde'])
lembar('Susunan fitur',f.sort_values(['model','validation_auc'],ascending=[True,False]),k);lembar('Orde',o,k)
w=wb.create_sheet('Selisih internal');H=['Model','Dibandingkan','Orde','Selisih AUC validasi','Batas bawah','Batas atas','Selisih AUC uji','Batas bawah','Batas atas'];w.append(H)
for r in B.itertuples(index=False):w.append([NM[r[0]],r[1]+(' lawan 22 fitur' if r[1]!='Residual + modulasi' else ' lawan orde 16')]+[float(x) if i else int(x) for i,x in enumerate(r[2:])])
for c in w[1]:c.font=Font(bold=True)
for c in 'ABCDEFGHI':w.column_dimensions[c].width=36 if c=='B' else 16
wb.save(O+'Perbandingan_Forensik.xlsx')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#999','text.color':'#191919','axes.labelcolor':'#666','xtick.color':'#666','ytick.color':'#444'})
fig,A=plt.subplots(2,2,figsize=(13,11.5),gridspec_kw=dict(height_ratios=[1,1.35],hspace=.34,wspace=.12))
g=o[o.nama=='Residual + modulasi']
for a,(c,t) in zip(A[0],(('validation_auc','Orde LPC: data validasi'),('external_auc','Orde LPC: data eksternal (272 file)'))):
    for m in NM:
        d=g[g.model==m];a.plot(d.orde,d[c],color=CO[m],lw=2,marker='o',ms=7,mec='white',mew=1.5,label=NM[m]);a.annotate(f'{d[c].iloc[-1]:.3f}'.replace('.',','),(30,d[c].iloc[-1]),xytext=(8,{'svm':2,'xgb':-9}.get(m,-3) if c=='validation_auc' else -3),textcoords='offset points')
    a.axvline(16,color='#999',lw=1,ls=(0,(4,3)));a.text(16.2,.515,'dipakai skripsi',color='#666',fontsize=9);a.set(ylim=(.5,.85),xticks=[8,10,12,14,16,18,20,24,30],xlim=(7,32.5),xlabel='Orde LPC');a.set_title(t,loc='left',fontweight='bold');a.grid(axis='y',color='#e8e8e8');a.set_axisbelow(True)
A[0,0].set_ylabel('ROC-AUC')
S=['Semua 22 (skripsi)','Residual saja','Modulasi saja','Rata-rata saja + modulasi','Rata-rata & median + modulasi','Rata-rata & simpangan baku + modulasi','Tanpa residual energy','Tanpa residual entropy','Tanpa residual pred_error','Tanpa residual irregularity','Tanpa residual kurtosis','5 fitur teratas','12 fitur teratas']
for a,(c,t) in zip(A[1],(('validation_auc','Susunan fitur: data validasi'),('external_auc','Susunan fitur: data eksternal (272 file)'))):
    for i,s in enumerate(S):
        v=f[f.nama==s].set_index('model')[c];a.plot([v.min(),v.max()],[i,i],color='#ddd',lw=2,zorder=1)
        for m in NM:a.scatter(v[m],i,s=75,color=CO[m],ec='white',lw=1.5,zorder=3)
    a.axvline(.5,color='#999',lw=1);a.set(xlim=(.32,.8),ylim=(len(S)-.5,-.5),xlabel='ROC-AUC (0,5 = menebak)');a.set_yticks(range(len(S)),[f"{s} ({f[f.nama==s].n.iloc[0]})" if 'teratas' not in s and not s.startswith('Semua') else s for s in S] if a is A[1,0] else ['']*len(S));a.set_title(t,loc='left',fontweight='bold');a.grid(axis='x',color='#eee');a.set_axisbelow(True)
for a in A.flat:
    ax=a.yaxis if a in A[0] else a.xaxis;ax.set_major_formatter(lambda x,_:f'{x:.2f}'.replace('.',','))
h,l=A[0,0].get_legend_handles_labels();fig.legend(h,l,loc='upper left',bbox_to_anchor=(.12,.945),ncol=3,frameon=False)
fig.suptitle('Uji fitur forensik: orde LPC dan susunan 22 fitur',x=.125,y=.975,ha='left',fontsize=15,fontweight='bold')
fig.savefig(O+'grafik_forensik.png',dpi=140,bbox_inches='tight',facecolor='white')
