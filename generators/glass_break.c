// Poińt Physics #8: "1 ball vs the glass". Every wall hit splits the ball (on every SPLITK-th hit
// of that ball) and chips 1 HP off a ring of 24 stained-glass panes. Deterministic.
// usage: glass_break <out.bin|-> <cap> <speed> <a0> <hp> <dur> [seed]
// A hit on a GOLD pane (every 4th pane) splits the ball; every hit costs 1 HP.
// out: per frame: int n, int hitsThisFrame, int totalHits, int broken, 24 ints paneHits, n*(float x,float y)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define NP 24
static unsigned long long rs = 0x9E3779B97F4A7C15ULL;
static double rnd(){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  const char*out=argv[1]; int cap=atoi(argv[2]); double sp=atof(argv[3]); double a0=atof(argv[4]); if(argc>7) rs^=strtoull(argv[7],0,10)*0x2545F4914F6CDD1DULL;
  long hp=atol(argv[5]); double dur=atof(argv[6]);
  const double R=330-10, FPS=30; const int SUB=8;
  float *x=malloc(sizeof(float)*cap*2),*y=malloc(sizeof(float)*cap*2),*vx=malloc(sizeof(float)*cap*2),*vy=malloc(sizeof(float)*cap*2);
  int *hc=calloc(cap*2,sizeof(int));
  int n=1; x[0]=0; y[0]=0; vx[0]=sp*cos(a0); vy[0]=sp*sin(a0);
  long total=0; int broken=0; double tbreak=-1; int pane[NP]={0};
  FILE*f= out[0]=='-'?NULL:fopen(out,"wb");
  int nf=(int)(dur*FPS+0.5); int milestones[]={2,4,8,16,32,64,128,256,512,1000,2000,4000,0}; int mi=0;
  for(int fr=0;fr<nf;fr++){
    int hits=0; double dt=1.0/FPS/SUB;
    for(int s=0;s<SUB;s++){
      int nn=n;
      for(int i=0;i<nn;i++){
        x[i]+=vx[i]*dt; y[i]+=vy[i]*dt;
        if(broken){ vy[i]+=900*dt; continue; }
        double d2=x[i]*x[i]+y[i]*y[i];
        if(d2>R*R){
          double d=sqrt(d2), nx=x[i]/d, ny=y[i]/d, dot=vx[i]*nx+vy[i]*ny;
          if(dot>0){
            vx[i]-=2*dot*nx; vy[i]-=2*dot*ny; x[i]=nx*R; y[i]=ny*R;
            { // jitter + keep the bounce at least ~30 deg away from the tangent (mixes orbits)
              double ang=atan2(vy[i],vx[i])+(rnd()-0.5)*0.5, in=atan2(-ny,-nx), dd=remainder(ang-in,2*M_PI);
              if(dd>1.05) dd=1.05; if(dd<-1.05) dd=-1.05; ang=in+dd; double v=sqrt(vx[i]*vx[i]+vy[i]*vy[i]);
              vx[i]=v*cos(ang); vy[i]=v*sin(ang); }
            hits++; total++; hc[i]++;
            double ang=atan2(ny,nx); if(ang<0) ang+=2*M_PI; int pi_=(int)(ang/(2*M_PI)*NP)%NP; pane[pi_]++;
            if(n<cap && pi_%4==0){
              double r=(rnd()-0.5)*0.9, c=cos(r), sn=sin(r);
              x[n]=x[i]; y[n]=y[i]; vx[n]=vx[i]*c-vy[i]*sn; vy[n]=vx[i]*sn+vy[i]*c; hc[n]=0; n++;
              double r2=-r*0.5; c=cos(r2); sn=sin(r2); double ax=vx[i]*c-vy[i]*sn; vy[i]=vx[i]*sn+vy[i]*c; vx[i]=ax;
            }
            if(total>=hp && !broken){ broken=1; tbreak=(fr+(s+1.0)/SUB)/FPS;
              for(int k=0;k<n;k++){ double dd=sqrt(x[k]*x[k]+y[k]*y[k])+1; double boost=1.2+0.8*rnd(); vx[k]=x[k]/dd*sp*boost+(rnd()-.5)*300; vy[k]=y[k]/dd*sp*boost-500*rnd(); } }
          }
        }
      }
    }
    while(milestones[mi] && n>=milestones[mi]){ fprintf(stderr,"n>=%d at %.2fs\n",milestones[mi],fr/FPS); mi++; }
    if(fr%30==0) fprintf(stderr,"t=%4.1f n=%5d hits/f=%5d total=%7ld\n",fr/FPS,n,hits,total);
    if(f){ int hdr[4]={n,hits,(int)total,broken}; fwrite(hdr,4,4,f); fwrite(pane,4,NP,f);
      for(int i=0;i<n;i++){ float p[2]={x[i],y[i]}; fwrite(p,4,2,f);} }
  }
  fprintf(stderr,"BREAK at %.3f s, total %ld, n %d\n",tbreak,total,n);
  if(f) fclose(f); return 0;
}
