// Poińt Physics #13 (Tick Tock Day): "Light all 60 minutes before MIDNIGHT?"
// Deterministic. A clock face: 60 minute marks sit in a ring (they are the wall). Balls bounce inside
// (no gravity, constant speed). A ball touching an unlit mark lights it. Hour marks (every 5th) are gold:
// lighting one releases a NEW ball. A ticking second hand (jumps 6 deg every second) whacks balls.
// usage: clock_wake <frames.txt|-> <events.txt|-> <seed> [speed hand_len]
// frames.txt per 30 fps frame: "hand_angle n x1 y1 x2 y2 ..."   (world: centre 0,0, y down)
// events.txt: "t L i" lit mark i (by a ball) | "t S i" new ball from hour mark i | "t W i" hit lit mark
//             "t B" ball-ball | "t K" tick | "t H" hand hit | "t F" all 60 lit
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define NM 60
#define MAXB 16
static unsigned long long rs=0x9E3779B97F4A7C15ULL;
static double rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  FILE*fo=argv[1][0]=='-'?NULL:fopen(argv[1],"w");
  FILE*ev=argv[2][0]=='-'?NULL:fopen(argv[2],"w");
  unsigned long long seed=strtoull(argv[3],0,10); rs^=seed*0x2545F4914F6CDD1DULL; for(int i=0;i<30;i++) rnd();
  double VS=argc>4?atof(argv[4]):820, HL=argc>5?atof(argv[5]):250;
  const double RM=345, RB=16, HW=7, HUB=26, FPS=30, MAXT=60; const int SUB=40;
  double mx[NM], my[NM], mr[NM]; int lit[NM]; double lastw[NM];
  for(int i=0;i<NM;i++){ double a=-M_PI/2+i*2*M_PI/NM; mx[i]=RM*cos(a); my[i]=RM*sin(a); mr[i]=(i%5==0)?19:13.5; lit[i]=0; lastw[i]=-1; }
  double bx[MAXB],by[MAXB],vx[MAXB],vy[MAXB]; int nb=1;
  { double a=-0.9+rnd()*0.3; bx[0]=-60; by[0]=-120; vx[0]=VS*cos(a); vy[0]=VS*sin(a); }
  double lastbb=-1; int nlit=0; double tfull=-1;
  double S0=argc>6?atof(argv[6]):38; double ang0=-M_PI/2 + S0*2*M_PI/60; // second hand starts at :S0, reaches 12 at t=60-S0
  int tickn=0; double hlast=-1;
  for(int fr=0; fr<(int)(MAXT*FPS); fr++){
    double t=fr/FPS, dt=1.0/FPS/SUB;
    if(tfull>0 && t>tfull+3) break;
    for(int s=0;s<SUB;s++){
      double tt=t+s*dt;
      // hand angle: jumps at each whole second with a 0.09 s ease
      int k=(int)floor(tt); double ph=tt-k; double e=ph<0.09? (1-pow(1-ph/0.09,3)) : 1.0;
      double ang=ang0+(k+e)*(2*M_PI/60), om= ph<0.09? (2*M_PI/60)*3*pow(1-ph/0.09,2)/0.09 : 0;
      if(k>tickn-1 && s==0 && fr%30==0){ if(ev && tfull<0) fprintf(ev,"%.4f K\n",tt); tickn=k+1; }
      if(s==SUB-1 && fo){
        fprintf(fo,"%.5f %d",ang,nb); for(int b=0;b<nb;b++) fprintf(fo," %.2f %.2f",bx[b],by[b]); fprintf(fo,"\n");
      }
      double hx=cos(ang), hy=sin(ang);
      for(int b=0;b<nb;b++){
        bx[b]+=vx[b]*dt; by[b]+=vy[b]*dt;
        // marks
        for(int i=0;i<NM;i++){
          double dx=bx[b]-mx[i], dy=by[b]-my[i], d=sqrt(dx*dx+dy*dy);
          if(d<RB+mr[i]){
            double nx=dx/d, ny=dy/d, vn=vx[b]*nx+vy[b]*ny;
            if(vn<0){ vx[b]-=2*vn*nx; vy[b]-=2*vn*ny;
              double a=(rnd()-0.5)*0.12, c=cos(a), sn=sin(a), ox=vx[b]; vx[b]=c*vx[b]-sn*vy[b]; vy[b]=sn*ox+c*vy[b];
              if(!lit[i]){ lit[i]=1; nlit++; if(ev) fprintf(ev,"%.4f L %d\n",tt,i);
                if(i%5==0 && nb<MAXB){ double ux=-mx[i]/RM, uy=-my[i]/RM; double a2=(rnd()-0.5)*1.2;
                  double cx=cos(a2)*ux-sin(a2)*uy, cy=sin(a2)*ux+cos(a2)*uy;
                  bx[nb]=mx[i]+ux*(mr[i]+RB+3); by[nb]=my[i]+uy*(mr[i]+RB+3); vx[nb]=VS*cx; vy[nb]=VS*cy; nb++;
                  if(ev) fprintf(ev,"%.4f S %d\n",tt,i); }
                if(nlit==NM && tfull<0){ tfull=tt; if(ev) fprintf(ev,"%.4f F\n",tt); }
              } else if(tt-lastw[i]>0.06){ lastw[i]=tt; if(ev && tfull<0) fprintf(ev,"%.4f W %d\n",tt,i); }
            }
            d=sqrt(dx*dx+dy*dy); bx[b]=mx[i]+dx/d*(RB+mr[i]+0.01); by[b]=my[i]+dy/d*(RB+mr[i]+0.01);
          }
        }
        // safety: keep inside
        { double d=sqrt(bx[b]*bx[b]+by[b]*by[b]); if(d>RM-RB){ double nx=bx[b]/d, ny=by[b]/d, vn=vx[b]*nx+vy[b]*ny; if(vn>0){vx[b]-=2*vn*nx; vy[b]-=2*vn*ny;} bx[b]=nx*(RM-RB-1); by[b]=ny*(RM-RB-1);} }
        // hub
        { double d=sqrt(bx[b]*bx[b]+by[b]*by[b]); if(d<HUB+RB){ double nx=bx[b]/d, ny=by[b]/d, vn=vx[b]*nx+vy[b]*ny; if(vn<0){vx[b]-=2*vn*nx; vy[b]-=2*vn*ny;} bx[b]=nx*(HUB+RB); by[b]=ny*(HUB+RB);} }
        // hand (segment from 0 to HL along (hx,hy)), with a short tail
        { double p=bx[b]*hx+by[b]*hy; if(p<-40) p=-40; if(p>HL) p=HL;
          double cx=p*hx, cy=p*hy, dx=bx[b]-cx, dy=by[b]-cy, d=sqrt(dx*dx+dy*dy);
          if(d<RB+HW && d>1e-6){ double nx=dx/d, ny=dy/d; double hvx=-om*cy, hvy=om*cx;
            double rvn=(vx[b]-hvx)*nx+(vy[b]-hvy)*ny;
            if(rvn<0){ vx[b]-=2*rvn*nx; vy[b]-=2*rvn*ny; if(ev && tfull<0 && tt-hlast>0.08){ fprintf(ev,"%.4f H\n",tt); hlast=tt; } }
            bx[b]=cx+nx*(RB+HW+0.01); by[b]=cy+ny*(RB+HW+0.01); }
        }
      }
      // ball-ball
      for(int a=0;a<nb;a++) for(int b=a+1;b<nb;b++){
        double dx=bx[b]-bx[a], dy=by[b]-by[a], d=sqrt(dx*dx+dy*dy);
        if(d<2*RB && d>1e-6){ double nx=dx/d, ny=dy/d; double rv=(vx[b]-vx[a])*nx+(vy[b]-vy[a])*ny;
          if(rv<0){ vx[a]+=rv*nx; vy[a]+=rv*ny; vx[b]-=rv*nx; vy[b]-=rv*ny; if(ev && tfull<0 && tt-lastbb>0.05){ fprintf(ev,"%.4f B\n",tt); lastbb=tt; } }
          double o=(2*RB-d)/2+0.01; bx[a]-=nx*o; by[a]-=ny*o; bx[b]+=nx*o; by[b]+=ny*o; }
      }
      // relax speeds to VS
      for(int b=0;b<nb;b++){ double sp=sqrt(vx[b]*vx[b]+vy[b]*vy[b]); if(sp<1) {vx[b]=VS; sp=VS;} double tgt=sp+(VS-sp)*0.002; if(tgt>VS*2.2) tgt=VS*2.2; if(tgt<VS*0.8) tgt=VS*0.8; vx[b]*=tgt/sp; vy[b]*=tgt/sp; }
    }
  }
  fprintf(stderr,"seed %llu lit %d balls %d full %.3f\n",seed,nlit,nb,tfull);
  if(fo) fclose(fo); if(ev) fclose(ev);
  return 0;
}
