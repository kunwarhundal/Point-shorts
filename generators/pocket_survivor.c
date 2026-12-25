// Poin't Physics #9: "12 balls, 1 spinning pocket — last ball on the table wins". Deterministic.
// Top-down round billiard table. A pocket slides around the rail; a ball that hits the rail inside
// the pocket's mouth sinks. The pocket widens and speeds up as balls go (escalation).
// usage: pocket_survivor <out.bin|-> <seed> [events.txt|-] [halfwidth0 growth stall]
// out per frame: float pocketAngle, float pocketHalfWidth, 12 x (float x, float y, float sink)
//   sink: 0 = on table, (0,1] = sinking progress, >1 gone. x,y are table coords (centre 0,0).
// events: "t kind i j strength" kind: W wall, B ball-ball, S sink
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define N 12
static unsigned long long rs = 0x9E3779B97F4A7C15ULL;
static double rnd(){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  const char*out=argv[1]; unsigned long long seed=strtoull(argv[2],0,10);
  rs ^= seed*0x2545F4914F6CDD1DULL; for(int i=0;i<20;i++) rnd();
  FILE*ev = (argc>3 && argv[3][0]!='-')? fopen(argv[3],"w"):NULL;
  double HB=argc>4?atof(argv[4]):0.09, HG=argc>5?atof(argv[5]):0.012, ST=argc>6?atof(argv[6]):2.5;
  const double R=400, r=34, FPS=30, V0=720; const int SUB=12; const double MAXT=40;
  double x[N],y[N],vx[N],vy[N],sink[N],sx[N],sy[N];
  // start: ring of 11 + 1 centre, random headings (all moving on frame 0)
  for(int i=0;i<N;i++){
    double a=i*2*M_PI/(N-1)+0.3, rr=(i==N-1)?0:230+rnd()*60;
    x[i]=rr*cos(a); y[i]=rr*sin(a); double h=rnd()*2*M_PI; vx[i]=V0*cos(h); vy[i]=V0*sin(h); sink[i]=0;
  }
  double phi=rnd()*2*M_PI, lastSink=0; int alive=N; double elim[N]; int ne=0; int winner=-1; double tend=-1;
  FILE*f= out[0]=='-'?NULL:fopen(out,"wb");
  int nf=(int)(MAXT*FPS);
  for(int fr=0;fr<nf;fr++){
    double t=fr/FPS, dt=1.0/FPS/SUB;
    for(int s=0;s<SUB;s++){
      double tt=t+s*dt;
      int gone=N-alive; double stall=tt-lastSink;
      double hw=HB+HG*gone+(stall>ST?0.07*(stall-ST):0);      // half-width of mouth (rad)
      double om=1.1+0.13*gone;                                         // rad/s
      phi+=om*dt;
      for(int i=0;i<N;i++){
        if(sink[i]>0){ if(sink[i]<=1.5) sink[i]+=dt/0.35; continue; }
        x[i]+=vx[i]*dt; y[i]+=vy[i]*dt;
        double d=sqrt(x[i]*x[i]+y[i]*y[i]);
        if(d>R-r){
          double nx=x[i]/d, ny=y[i]/d, dot=vx[i]*nx+vy[i]*ny;
          if(dot>0){
            double a=atan2(ny,nx), da=remainder(a-phi,2*M_PI);
            if(fabs(da)<hw && alive>1){
              sink[i]=1e-6; sx[i]=x[i]; sy[i]=y[i]; alive--; lastSink=tt; elim[ne++]=tt;
              if(ev) fprintf(ev,"%.4f S %d %d %d\n",tt,i,alive,0);
              if(alive==1){ for(int k=0;k<N;k++) if(sink[k]==0) winner=k; tend=tt; }
              continue;
            }
            vx[i]-=2*dot*nx; vy[i]-=2*dot*ny; x[i]=nx*(R-r); y[i]=ny*(R-r);
            double ang=atan2(vy[i],vx[i])+(rnd()-0.5)*0.35, in=atan2(-ny,-nx), dd=remainder(ang-in,2*M_PI);
            if(dd>1.2) dd=1.2; if(dd<-1.2) dd=-1.2; ang=in+dd; double v=sqrt(vx[i]*vx[i]+vy[i]*vy[i]);
            vx[i]=v*cos(ang); vy[i]=v*sin(ang);
            if(ev) fprintf(ev,"%.4f W %d %d %.0f\n",tt,i,0,dot);
          }
        }
      }
      for(int i=0;i<N;i++) if(sink[i]==0) for(int j=i+1;j<N;j++) if(sink[j]==0){
        double dx=x[j]-x[i], dy=y[j]-y[i], d2=dx*dx+dy*dy;
        if(d2<4*r*r && d2>1e-9){
          double d=sqrt(d2), nx=dx/d, ny=dy/d, rv=(vx[j]-vx[i])*nx+(vy[j]-vy[i])*ny;
          double ov=(2*r-d)/2; x[i]-=nx*ov; y[i]-=ny*ov; x[j]+=nx*ov; y[j]+=ny*ov;
          if(rv<0){ vx[i]+=rv*nx; vy[i]+=rv*ny; vx[j]-=rv*nx; vy[j]-=rv*ny;
            if(ev) fprintf(ev,"%.4f B %d %d %.0f\n",tt,i,j,-rv); }
        }
      }
      // keep everyone lively: relax speed toward V0 (rising slightly with escalation)
      double vt=V0*(1+0.03*(N-alive));
      for(int i=0;i<N;i++) if(sink[i]==0){ double v=sqrt(vx[i]*vx[i]+vy[i]*vy[i])+1e-9, k=1+(vt/v-1)*0.02; vx[i]*=k; vy[i]*=k; }
    }
    if(f){ float hdr[2]={(float)phi,(float)(0.16+0.022*(N-alive))};
      { double stall=t-lastSink; if(stall>2.2) hdr[1]+=0.05*(stall-2.2); }
      fwrite(hdr,4,2,f);
      for(int i=0;i<N;i++){ float p[3]; if(sink[i]>0){ double k=sink[i]>1?1:sink[i];
          // slide into the mouth (pocket point at R+8 along the sink angle)
          double a=atan2(sy[i],sx[i]); p[0]=sx[i]+(cos(a)*(R+6)-sx[i])*k; p[1]=sy[i]+(sin(a)*(R+6)-sy[i])*k; p[2]=sink[i]; }
        else { p[0]=x[i]; p[1]=y[i]; p[2]=0; } fwrite(p,4,3,f);} }
    if(tend>0 && t>tend+4.0) break;
  }
  printf("seed %llu winner %d end %.2f elim:",seed,winner+1,tend);
  for(int i=0;i<ne;i++) printf(" %.1f",elim[i]); printf("\n");
  if(f) fclose(f); if(ev) fclose(ev); return 0;
}
