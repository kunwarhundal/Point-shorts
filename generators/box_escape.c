// Poin't Physics #10: "Every ball that escapes the box = 2 new balls. The box is closing. Can it reach 500?"
// Deterministic. A square cardboard box spins; its top side has an opening between two flaps that
// slowly close. A ball leaving through the opening falls away (gravity) and 2 new balls spawn in the
// centre. Goal: 500 balls inside before the flaps meet. On reaching the goal the box bursts.
// usage: box_escape <out.bin|-> <seed> [events.txt|-] [speed gap0 tclose goal]
// out per frame: float theta, gapHalf, nin, escaped, burst, nballs, then nballs x (x,y,col,state)
//   world coords: box centre (0,0); state 0 inside, 1 outside/falling
// events: "t kind count" kind E escape (count = balls inside after), W wall hit, G goal
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define MAXB 6000
static unsigned long long rs=0x9E3779B97F4A7C15ULL;
static double rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  const char*out=argv[1]; unsigned long long seed=strtoull(argv[2],0,10);
  rs^=seed*0x2545F4914F6CDD1DULL; for(int i=0;i<20;i++) rnd();
  FILE*ev=(argc>3&&argv[3][0]!='-')?fopen(argv[3],"w"):NULL;
  double V=argc>4?atof(argv[4]):950, G0=argc>5?atof(argv[5]):150, TC=argc>6?atof(argv[6]):26; int GOAL=argc>7?atoi(argv[7]):500;
  const double HS=300, r=11, FPS=30, OM=0.75, GRAV=2400; const int SUB=8; const double MAXT=45;
  static double x[MAXB],y[MAXB],vx[MAXB],vy[MAXB]; static int st[MAXB],col[MAXB];
  int n=1, nin=1, esc=0; double th=0.3, tgoal=-1;
  x[0]=0;y[0]=0; { double a=-M_PI/2+0.25; vx[0]=V*cos(a); vy[0]=V*sin(a);} st[0]=0; col[0]=0;
  FILE*f=out[0]=='-'?NULL:fopen(out,"wb");
  int nf=(int)(MAXT*FPS); double lastW=-1;
  for(int fr=0;fr<nf;fr++){
    double t=fr/FPS, dt=1.0/FPS/SUB;
    double gap=G0*(1-t/TC); if(gap<0) gap=0; if(tgoal>0) gap=G0; 
    for(int s=0;s<SUB;s++){
      double tt=t+s*dt; th+=OM*(1+ (tgoal<0? 0.6*tt/TC:0))*dt;
      double c=cos(th), sn=sin(th);
      int ncur=n;
      for(int i=0;i<ncur;i++){
        if(st[i]==1){ vy[i]+=GRAV*dt; x[i]+=vx[i]*dt; y[i]+=vy[i]*dt; continue; }
        x[i]+=vx[i]*dt; y[i]+=vy[i]*dt;
        double u= c*x[i]+sn*y[i], v=-sn*x[i]+c*y[i];
        double vu= c*vx[i]+sn*vy[i], vv=-sn*vx[i]+c*vy[i];
        int hit=0;
        if(u>HS-r && vu>0){ vu=-vu; u=HS-r; hit=1; }
        if(u<-(HS-r) && vu<0){ vu=-vu; u=-(HS-r); hit=1; }
        if(v>HS-r && vv>0){ vv=-vv; v=HS-r; hit=1; }
        if(v<-(HS-r) && vv<0){
          if(fabs(u)<gap-r*0.5 && tgoal<0){ // through the opening
            if(v<-(HS+r)){
              st[i]=1; nin--; esc++;
              for(int k=0;k<2 && n<MAXB;k++){ double a=rnd()*2*M_PI; x[n]=(rnd()-0.5)*20; y[n]=(rnd()-0.5)*20; vx[n]=V*cos(a); vy[n]=V*sin(a); st[n]=0; col[n]=(col[i]+1+k)%6; n++; nin++; }
              if(ev) fprintf(ev,"%.4f E %d\n",tt,nin);
              if(nin>=GOAL && tgoal<0){ tgoal=tt; if(ev) fprintf(ev,"%.4f G %d\n",tt,nin);
                for(int k=0;k<n;k++) if(st[k]==0){ double d=sqrt(x[k]*x[k]+y[k]*y[k])+1; double sp=900+rnd()*900; vx[k]=x[k]/d*sp+(rnd()-0.5)*300; vy[k]=y[k]/d*sp-700*rnd(); st[k]=1; }
              }
            }
            continue;
          } else { vv=-vv; v=-(HS-r); hit=1; }
        }
        if(hit){ // small deterministic scatter keeps paths from locking
          double a=atan2(vv,vu)+(rnd()-0.5)*0.2; vu=V*cos(a); vv=V*sin(a);
          x[i]=c*u-sn*v; y[i]=sn*u+c*v; vx[i]=c*vu-sn*vv; vy[i]=sn*vu+c*vv;
          if(ev && nin<60 && tt-lastW>0.03){ fprintf(ev,"%.4f W %d\n",tt,nin); lastW=tt; }
        }
      }
    }
    if(f){ int cnt=0; for(int i=0;i<n;i++) if(st[i]==0 || (y[i]<1300 && fabs(x[i])<900)) cnt++;
      float h[6]={(float)th,(float)gap,(float)nin,(float)esc,(float)(tgoal>0?t-tgoal:-1),(float)cnt}; fwrite(h,4,6,f);
      for(int i=0;i<n;i++) if(st[i]==0 || (y[i]<1300 && fabs(x[i])<900)){ float p[4]={(float)x[i],(float)y[i],(float)col[i],(float)st[i]}; fwrite(p,4,4,f);} }
    if(fr%30==0 && !f) fprintf(stderr,"t=%.0f nin=%d gap=%.0f\n",t,nin,gap);
    if(tgoal>0 && t>tgoal+2.6) break;
    if(gap<=0 && t>TC+1.5) break;
  }
  printf("seed %llu goal %.2f nin %d esc %d gapLeftAtGoal %.1f\n",seed,tgoal,nin,esc,tgoal>0?G0*(1-tgoal/TC):0);
  if(f) fclose(f); if(ev) fclose(ev); return 0;
}
