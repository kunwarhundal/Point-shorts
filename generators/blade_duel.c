// Poińt Physics #11: "SAW vs LANCE". Two balls bounce in a round arena under light gravity.
// SAW (orange) carries spinning teeth: every hit it lands = +1 tooth.  LANCE (cyan) carries one
// spinning lance: every hit it lands = the lance grows longer.  Each starts with 100 HP.
// When two blades cross they CLANG: both spins reverse (a parry).  First to 0 HP shatters.
// Deterministic.  usage: blade_duel <out.bin|-> <seed> [events.txt|-] [dmgSaw dmgLance grow]
// out per frame (floats): ax ay aang ahp ateeth  bx by bang bhp blen  winner(-1/0/1)
// events: "t kind who value"  kind H hit (who = attacker 0 saw / 1 lance, value = victim hp after)
//         C clash, W wall, K ko
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static unsigned long long rs=0x9E3779B97F4A7C15ULL;
static double rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
static double segdist(double px,double py,double x1,double y1,double x2,double y2){
  double dx=x2-x1,dy=y2-y1,l=dx*dx+dy*dy,u=l>0?((px-x1)*dx+(py-y1)*dy)/l:0; if(u<0)u=0; if(u>1)u=1;
  double cx=x1+u*dx-px, cy=y1+u*dy-py; return sqrt(cx*cx+cy*cy); }
static int segx(double a1,double a2,double b1,double b2,double c1,double c2,double d1,double d2){
  double r1=b1-a1,r2=b2-a2,s1=d1-c1,s2=d2-c2,den=r1*s2-r2*s1; if(fabs(den)<1e-9) return 0;
  double u=((c1-a1)*s2-(c2-a2)*s1)/den, v=((c1-a1)*r2-(c2-a2)*r1)/den; return u>=0&&u<=1&&v>=0&&v<=1; }
int main(int argc,char**argv){
  const char*out=argv[1]; unsigned long long seed=strtoull(argv[2],0,10);
  rs^=seed*0x2545F4914F6CDD1DULL; for(int i=0;i<20;i++) rnd();
  FILE*ev=(argc>3&&argv[3][0]!='-')?fopen(argv[3],"w"):NULL;
  double DS=argc>4?atof(argv[4]):4, DL=argc>5?atof(argv[5]):7, GROW=argc>6?atof(argv[6]):16;
  const double R=430, BR=62, FPS=30, GRAV=900; double SPEED=argc>7?atof(argv[7]):820; const int SUB=10; const double MAXT=60;
  double x[2],y[2],vx[2],vy[2],ang[2],om[2],hp[2]={100,100},cd[2]={0,0};
  int teeth=1; double llen=70; int winner=-1; double tko=-1;
  x[0]=-170;y[0]=-60;x[1]=170;y[1]=60;
  for(int i=0;i<2;i++){ double a=rnd()*2*M_PI; vx[i]=SPEED*cos(a); vy[i]=SPEED*sin(a); ang[i]=rnd()*6.28; }
  om[0]=3.4; om[1]=-2.6;
  FILE*f=out[0]=='-'?NULL:fopen(out,"wb");
  const double TOOTH=46; double clashCd=0, wallCd[2]={0,0};
  int nf=(int)(MAXT*FPS);
  for(int fr=0;fr<nf;fr++){
    double t=fr/FPS, dt=1.0/FPS/SUB;
    if(winner<0) for(int s=0;s<SUB;s++){
      double tt=t+s*dt;
      for(int i=0;i<2;i++){
        vy[i]+=GRAV*dt; x[i]+=vx[i]*dt; y[i]+=vy[i]*dt; ang[i]+=om[i]*dt;
        double d=sqrt(x[i]*x[i]+y[i]*y[i]);
        if(d>R-BR){ double nx=x[i]/d,ny=y[i]/d, vn=vx[i]*nx+vy[i]*ny;
          if(vn>0){ vx[i]-=2*vn*nx; vy[i]-=2*vn*ny;
            // keep energy: renormalise to SPEED-ish at wall
            double sp=sqrt(vx[i]*vx[i]+vy[i]*vy[i]); double tgt=SPEED*(0.9+0.2*rnd()); vx[i]*=tgt/sp; vy[i]*=tgt/sp;
            if(ev&&tt>wallCd[i]){ fprintf(ev,"%.4f W %d 0\n",tt,i); wallCd[i]=tt+0.12; } }
          x[i]=nx*(R-BR); y[i]=ny*(R-BR); }
        if(cd[i]>0) cd[i]-=dt;
      }
      // ball-ball
      { double dx=x[1]-x[0],dy=y[1]-y[0],d=sqrt(dx*dx+dy*dy);
        if(d<2*BR&&d>0){ double nx=dx/d,ny=dy/d, rv=(vx[1]-vx[0])*nx+(vy[1]-vy[0])*ny;
          if(rv<0){ vx[0]+=rv*nx; vy[0]+=rv*ny; vx[1]-=rv*nx; vy[1]-=rv*ny; }
          double o=(2*BR-d)/2; x[0]-=nx*o; y[0]-=ny*o; x[1]+=nx*o; y[1]+=ny*o; } }
      // blades: saw teeth around ball 0, lance on ball 1
      double lx1=x[1]+BR*0.6*cos(ang[1]), ly1=y[1]+BR*0.6*sin(ang[1]);
      double lx2=x[1]+(BR+llen)*cos(ang[1]), ly2=y[1]+(BR+llen)*sin(ang[1]);
      int clash=0, sawhit=0;
      for(int k=0;k<teeth;k++){
        double a=ang[0]+k*2*M_PI/teeth;
        double tx1=x[0]+BR*0.7*cos(a), ty1=y[0]+BR*0.7*sin(a), tx2=x[0]+(BR+TOOTH)*cos(a), ty2=y[0]+(BR+TOOTH)*sin(a);
        if(segx(tx1,ty1,tx2,ty2,lx1,ly1,lx2,ly2)) clash=1;
        if(segdist(x[1],y[1],tx1,ty1,tx2,ty2)<BR) sawhit=1;
      }
      int lancehit = segdist(x[0],y[0],lx1,ly1,lx2,ly2)<BR;
      if(clash){ if(tt>clashCd){ om[0]=-om[0]; om[1]=-om[1]; clashCd=tt+0.25; if(ev) fprintf(ev,"%.4f C 0 0\n",tt);
          // knock balls apart a little
          double dx=x[1]-x[0],dy=y[1]-y[0],d=sqrt(dx*dx+dy*dy)+1e-9; vx[0]-=dx/d*260; vy[0]-=dy/d*260; vx[1]+=dx/d*260; vy[1]+=dy/d*260; } }
      else {
        if(sawhit&&cd[0]<=0){ hp[1]-=DS*(1+0.0*teeth); if(hp[1]<0)hp[1]=0; cd[0]=0.32; teeth++; if(teeth>40)teeth=40;
          om[0]*=1.0; if(ev) fprintf(ev,"%.4f H 0 %.1f\n",tt,hp[1]);
          double dx=x[1]-x[0],dy=y[1]-y[0],d=sqrt(dx*dx+dy*dy)+1e-9; vx[1]+=dx/d*320; vy[1]+=dy/d*320; }
        if(lancehit&&cd[1]<=0){ hp[0]-=DL; if(hp[0]<0)hp[0]=0; cd[1]=0.32; llen+=GROW; if(llen>R*1.6) llen=R*1.6;
          if(ev) fprintf(ev,"%.4f H 1 %.1f\n",tt,hp[0]);
          double dx=x[0]-x[1],dy=y[0]-y[1],d=sqrt(dx*dx+dy*dy)+1e-9; vx[0]+=dx/d*320; vy[0]+=dy/d*320; }
      }
      if(winner<0&&(hp[0]<=0||hp[1]<=0)){ winner=hp[0]<=0?1:0; tko=tt; if(ev) fprintf(ev,"%.4f K %d 0\n",tt,winner); break; }
    }
    float rec[11]={x[0],y[0],ang[0],hp[0],teeth, x[1],y[1],ang[1],hp[1],llen, winner};
    if(f) fwrite(rec,sizeof(float),11,f);
    if(winner>=0 && t>tko+3.0) break;
  }
  if(f) fclose(f); if(ev) fclose(ev);
  printf("seed %llu winner %d tko %.2f hpS %.0f hpL %.0f teeth %d lance %.0f\n",seed,winner,tko,hp[0],hp[1],teeth,llen);
  return 0;
}
