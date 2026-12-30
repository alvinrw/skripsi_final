// Residual LPC (Burg, sama dengan librosa.lpc) untuk beberapa orde sekaligus.
// Rumus mengikuti src/residual_features.py. Hanya membaca audio.
// Pakai: ekstrak <daftar.txt: id \t path> <keluaran.tsv>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <float.h>
#define FL 400
#define HOP 160
#define SEG 32000
#define PM 30
static const int ORD[]={8,10,12,14,16,18,20,24,30};
#define NO 9
static double ham[FL];
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return (x>y)-(x<y);}
static void feat(const double*w,const double*a,int p,double sig,double*o){
  static float e[FL];
  for(int n=0;n<FL;n++){double s=0;int m=n<p?n:p;for(int k=0;k<=m;k++)s+=a[k]*w[n-k];e[n]=(float)s;}
  double mu=0,en=0,mn=e[0],mx=e[0],df=0;
  for(int n=0;n<FL;n++){mu+=e[n];en+=(double)e[n]*e[n];if(e[n]<mn)mn=e[n];if(e[n]>mx)mx=e[n];if(n)df+=fabs((double)e[n]-e[n-1]);}
  mu/=FL;en/=FL;df/=FL-1;double m2=0,m4=0;
  for(int n=0;n<FL;n++){double d=e[n]-mu;d*=d;m2+=d;m4+=d*d;}m2/=FL;m4/=FL;
  int h[64]={0};for(int n=0;n<FL;n++){int b=(int)((e[n]-mn)/(mx-mn)*64);if(b>63)b=63;if(b<0)b=0;h[b]++;}
  double H=0;for(int i=0;i<64;i++)if(h[i]){double q=h[i]/(double)FL;H-=q*log2(q);}
  double N=FL;
  o[0]=en;o[1]=H;o[2]=en/(sig+1e-9);o[3]=df/(sqrt(m2)+1e-9);
  o[4]=1/(N-2)/(N-3)*((N*N-1)*m4/(m2*m2)-3*(N-1)*(N-1))+3;
}
int main(int c,char**v){
  for(int i=0;i<FL;i++)ham[i]=0.54-0.46*cos(2*M_PI*i/(FL-1));
  FILE*L=fopen(v[1],"r"),*O=fopen(v[2],"w");char ln[4096];
  static double fr[NO][5][400];
  while(fgets(ln,sizeof ln,L)){
    ln[strcspn(ln,"\r\n")]=0;char*pt=strchr(ln,'\t');if(!pt)continue;*pt++=0;
    FILE*f=fopen(pt,"rb");if(!f){fprintf(stderr,"GAGAL %s\n",pt);continue;}
    fseek(f,0,SEEK_END);long z=ftell(f);rewind(f);unsigned char*b=malloc(z);if(fread(b,1,z,f)!=(size_t)z){fprintf(stderr,"BACA %s\n",pt);}fclose(f);
    long q=12,ds=0;int ok=0;int16_t*s=0;
    while(q+8<=z){uint32_t sz=*(uint32_t*)(b+q+4);
      if(!memcmp(b+q,"fmt ",4))ok=*(uint16_t*)(b+q+10)==1&&*(uint32_t*)(b+q+12)==16000&&*(uint16_t*)(b+q+22)==16;
      if(!memcmp(b+q,"data",4)){s=(int16_t*)(b+q+8);ds=sz;if(q+8+ds>z)ds=z-q-8;break;}
      q+=8+sz+(sz&1);}
    if(!ok||!s){fprintf(stderr,"FORMAT %s\n",pt);free(b);continue;}
    long n=ds/2;uint64_t hs=1469598103934665603ULL;for(long i=0;i<ds;i++){hs^=((unsigned char*)s)[i];hs*=1099511628211ULL;}
    float pk=0;for(long i=0;i<n;i++){float x=fabsf(s[i]/32768.f);if(x>pk)pk=x;}if(pk<1e-6f)pk=1e-6f;
    long M=n<SEG?SEG:n;float*x=calloc(M,4);for(long i=0;i<n;i++)x[i]=s[i]/32768.f/pk;
    double A[NO][15]={{0}};int ns=0,nseg=0;
    for(long st=0;st+SEG<=M;st+=SEG){nseg++;int T=0;
      for(long t=st;t+FL<=st+SEG;t+=HOP){
        double w[FL],F[FL],B[FL],a[PM+1]={1},pr[PM+1],g=0,sg=0;
        for(int i=0;i<FL;i++){w[i]=x[t+i]*ham[i];g+=w[i]*w[i];sg+=(double)x[t+i]*x[t+i];}
        if(g/FL<1e-8)continue;sg/=FL;
        int l=FL-1;double den=0;for(int i=0;i<l;i++){F[i]=w[i+1];B[i]=w[i];den+=F[i]*F[i]+B[i]*B[i];}
        double*fp=F;int oi=0;
        for(int i=0;i<PM;i++){double r=0;for(int k=0;k<l;k++)r+=B[k]*fp[k];r=-2*r/(den+DBL_MIN);
          memcpy(pr,a,sizeof a);for(int j=1;j<=i+1;j++)a[j]=pr[j]+r*pr[i-j+1];
          for(int k=0;k<l;k++){double u=fp[k];fp[k]=u+r*B[k];B[k]+=r*u;}
          den=(1-r*r)*den-B[l-1]*B[l-1]-fp[0]*fp[0];fp++;l--;
          if(oi<NO&&ORD[oi]==i+1){double o[5];feat(w,a,i+1,sg,o);for(int k=0;k<5;k++)fr[oi][k][T]=o[k];oi++;}
        }T++;}
      if(!T)continue;ns++;
      for(int o=0;o<NO;o++)for(int k=0;k<5;k++){double*u=fr[o][k],m=0,sd=0;for(int i=0;i<T;i++)m+=u[i];m/=T;for(int i=0;i<T;i++)sd+=(u[i]-m)*(u[i]-m);
        qsort(u,T,8,cmp);A[o][k]+=m;A[o][5+k]+=sqrt(sd/T);A[o][10+k]+=T%2?u[T/2]:(u[T/2-1]+u[T/2])/2;}
    }
    fprintf(O,"%s\t%016llx\t%d",ln,(unsigned long long)hs,nseg);
    for(int o=0;o<NO;o++)for(int k=0;k<15;k++)if(ns)fprintf(O,"\t%.8g",A[o][k]/ns);else fprintf(O,"\tnan");
    fputc('\n',O);free(x);free(b);}
  fclose(O);return 0;}
