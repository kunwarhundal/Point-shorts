// Poińt Physics #12: "Every bounce = bigger. Can the gum bubble fill the whole globe before 0:00?"
// Deterministic. One ball bounces under gravity inside a circular glass globe (radius R). Every wall
// hit with enough normal speed adds R^2/GROW to r^2 (equal area per hit, + a small % of r). Speed is kept lively
// (floor VMIN), and a tiny deterministic angle jitter stops it sliding. Ends when r >= R - GAPEND.
// usage: bubble_fill <frames.txt|-> <events.txt|-> <seed> [grow growpct vmin grav]
// frames.txt: per 30 fps frame "x y r vx vy"  (world: globe centre 0,0, y down)
// events.txt: "t H r" hit (r after growth) ... "t F r" full
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static unsigned long long rs=0x9E3779B97F4A7C15ULL;
static double rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  FILE*fo=argv[1][0]=='-'?NULL:fopen(argv[1],"w");
  FILE*ev=argv[2][0]=='-'?NULL:fopen(argv[2],"w");
  unsigned long long seed=strtoull(argv[3],0,10); rs^=seed*0x2545F4914F6CDD1DULL; for(int i=0;i<30;i++) rnd();
  double GROW=argc>4?atof(argv[4]):3.0, GPCT=argc>5?atof(argv[5]):0.012, VMIN=argc>6?atof(argv[6]):1300, GRAV=argc>7?atof(argv[7]):1800;
  const double R=372, R0=58, GAPEND=4, FPS=30, MAXT=40; const int SUB=40;
  double x=-120, y=-150, r=R0, vx=900, vy=-300, lastHit=-1; int hits=0; double tfull=-1;
  for(int fr=0; fr<(int)(MAXT*FPS); fr++){
    double t=fr/FPS, dt=1.0/FPS/SUB;
    if(fo) fprintf(fo,"%.3f %.3f %.3f %.2f %.2f\n",x,y,r,vx,vy);
    if(tfull>0 && t>tfull+3) break;
    for(int s=0;s<SUB && tfull<0;s++){
      double tt=t+s*dt;
      vy+=GRAV*dt; x+=vx*dt; y+=vy*dt;
      double d=sqrt(x*x+y*y);
      if(d+r>=R){
        double nx=x/d, ny=y/d, vn=vx*nx+vy*ny;
        if(vn>0){
          vx-=2*vn*nx; vy-=2*vn*ny;
          // jitter: rotate by a small angle
          double a=(rnd()-0.5)*0.22, c=cos(a), sn=sin(a), ox=vx; vx=c*vx-sn*vy; vy=sn*ox+c*vy;
          double sp=sqrt(vx*vx+vy*vy); if(sp<VMIN){ vx*=VMIN/sp; vy*=VMIN/sp; }
          if(sp>2600){ vx*=2600/sp; vy*=2600/sp; }
          if(vn>250 && tt-lastHit>0.035){
            r=sqrt(r*r+R*R/GROW)+GPCT*r; lastHit=tt; hits++;
            if(r>=R-GAPEND){ r=R-GAPEND; tfull=tt; }
            if(ev) fprintf(ev,"%.4f %c %.2f\n",tt,tfull>0?'F':'H',r);
          }
        }
        d=sqrt(x*x+y*y); if(d+r>R){ x*= (R-r)/d; y*=(R-r)/d; }
      }
    }
  }
  fprintf(stderr,"hits %d full %.3f\n",hits,tfull);
  if(fo) fclose(fo); if(ev) fclose(ev);
  return 0;
}
