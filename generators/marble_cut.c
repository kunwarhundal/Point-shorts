// Poińt Physics #15: "8 marbles, cut lines — the last marble past each line is OUT". Deterministic.
// A long vertical marble run (peg fields, funnels, spinners, ramps, bumpers). Gravity + capsule/circle
// collisions. The cut lines are placed where the 2nd-to-last marble is at the target times, so the
// last marble is OUT at exactly that moment (the lines are drawn from frame 0 by the renderer).
// usage: marble_cut <out.bin|-> <seed> <course.txt|-> <events.txt|-> <T1,T2,...> <Tfinish>
// out per frame: 8 x (float x, float y, float angle, float state)  state 0 alive, t_out>0 = out time
// course.txt: lines "S x1 y1 x2 y2 th kind" segments, "C x y r kind" circles, "R cx cy hl om ph" spinners,
//             "L y k" cut lines, "F y" finish line
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define N 8
#define MAXS 600
#define MAXC 800
#define MAXR 40
static unsigned long long rs = 0x9E3779B97F4A7C15ULL;
static double rnd(){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
typedef struct { double x1,y1,x2,y2,th; int kind; } Seg;      // kind 0 wood wall, 1 ramp, 2 funnel
typedef struct { double x,y,r; int kind; } Cir;               // kind 0 peg, 1 bumper
typedef struct { double cx,cy,hl,om,ph; } Rot;
static Seg S[MAXS]; static int ns=0; static Cir C[MAXC]; static int nc=0; static Rot RT[MAXR]; static int nr=0;
static const double WD=900, RAD=25;
static void seg(double a,double b,double c,double d,double th,int k){ S[ns++] = (Seg){a,b,c,d,th,k}; }
static void cir(double x,double y,double r,int k){ C[nc++] = (Cir){x,y,r,k}; }
static void rot(double x,double y,double hl,double om,double ph){ RT[nr++] = (Rot){x,y,hl,om,ph}; }

static double build(){
  double y=260;
  // start: shallow V tray the marbles are already rolling off
  int sec=0;
  while(y<15000){
    int k = sec%6;
    if(k==0||k==3){ // peg field
      int rows= (k==0)?8:7; double sp=92;
      for(int r=0;r<rows;r++){ double off=(r%2)?sp/2:0;
        for(double x=60+off;x<WD-40;x+=sp*1.05) cir(x,y+r*sp*0.82,10,0); }
      y+=rows*sp*0.82+60;
    } else if(k==1){ // funnel
      seg(0,y,WD/2-70,y+260,9,2); seg(WD,y,WD/2+70,y+260,9,2); y+=330;
    } else if(k==2){ // spinners
      double om = 2.6 + 0.25*(sec/6);
      rot(230,y+150,150,om,0.3); rot(670,y+150,150,-om,1.2);
      rot(450,y+430,170,om*0.9,0.0);
      y+=640;
    } else if(k==4){ // zigzag ramps
      for(int r=0;r<3;r++){
        if(r%2==0) seg(0,y,WD-160,y+170,9,1); else seg(WD,y,160,y+170,9,1);
        y+=250;
      }
      y+=60;
    } else { // bumpers
      cir(250,y+120,46,1); cir(650,y+120,46,1); cir(450,y+300,52,1); cir(160,y+470,40,1); cir(740,y+470,40,1);
      y+=620;
    }
    sec++;
  }
  return y;
}

static int collide_point(double px,double py,double qx,double qy,double rr,double*nx,double*ny,double*pen){
  double dx=px-qx, dy=py-qy, d2=dx*dx+dy*dy;
  if(d2>=rr*rr || d2<1e-12) return 0;
  double d=sqrt(d2); *nx=dx/d; *ny=dy/d; *pen=rr-d; return 1;
}
static void closest(double px,double py,double x1,double y1,double x2,double y2,double*qx,double*qy){
  double ex=x2-x1, ey=y2-y1, L=ex*ex+ey*ey, u=((px-x1)*ex+(py-y1)*ey)/L;
  if(u<0)u=0; if(u>1)u=1; *qx=x1+u*ex; *qy=y1+u*ey;
}

int main(int argc,char**argv){
  const char*out=argv[1]; unsigned long long seed=strtoull(argv[2],0,10);
  rs ^= seed*0x2545F4914F6CDD1DULL; for(int i=0;i<20;i++) rnd();
  FILE*co = (argc>3 && argv[3][0]!='-')? fopen(argv[3],"w"):NULL;
  FILE*ev = (argc>4 && argv[4][0]!='-')? fopen(argv[4],"w"):NULL;
  double T[16]; int nT=0; { char buf[256]; strncpy(buf,argc>5?argv[5]:"2.5,5.5,8.5,11.5,14.5,17.5",255); buf[255]=0;
    for(char*p=strtok(buf,",");p;p=strtok(0,",")) T[nT++]=atof(p); }
  double TF = argc>6?atof(argv[6]):22.5;
  double yend=build();
  const double G=1550, FPS=30; const int SUB=16; const double MAXT=40;
  double x[N],y[N],vx[N],vy[N],ang[N],outt[N],slow[N];
  for(int i=0;i<N;i++){ x[i]=90+i*103+(rnd()-0.5)*20; y[i]=120+(rnd())*90; vx[i]=(rnd()-0.5)*260; vy[i]=150+rnd()*200; ang[i]=rnd()*6.28; outt[i]=0; slow[i]=0; }
  double lineY[16]; int nl=0; double finY=-1; int winner=-1; double tfin=-1; int alive=N;
  double gapAt[16];
  FILE*f= out[0]=='-'?NULL:fopen(out,"wb");
  int nf=(int)(MAXT*FPS);
  double maxyLastBefore[N]; for(int i=0;i<N;i++) maxyLastBefore[i]=0;
  for(int fr=0;fr<nf;fr++){
    double t=fr/FPS, dt=1.0/FPS/SUB;
    for(int s=0;s<SUB;s++){
      double tt=t+s*dt;
      for(int i=0;i<N;i++){ if(outt[i]>0) continue;
        vy[i]+=G*dt;
        double v=sqrt(vx[i]*vx[i]+vy[i]*vy[i]);
        double vmax=820; if(v>vmax){ double k=1-(1-vmax/v)*0.08; vx[i]*=k; vy[i]*=k; }
        x[i]+=vx[i]*dt; y[i]+=vy[i]*dt; ang[i]+=vx[i]/RAD*dt;
        if(y[i]>maxyLastBefore[i]) maxyLastBefore[i]=y[i];
        // side walls
        if(x[i]<RAD){ x[i]=RAD; if(vx[i]<0){ if(ev&&-vx[i]>90) fprintf(ev,"%.4f W %d %.0f\n",tt,i,-vx[i]); vx[i]=-vx[i]*0.5; } }
        if(x[i]>WD-RAD){ x[i]=WD-RAD; if(vx[i]>0){ if(ev&&vx[i]>90) fprintf(ev,"%.4f W %d %.0f\n",tt,i,vx[i]); vx[i]=-vx[i]*0.5; } }
        double nx,ny,pen,qx,qy;
        for(int k=0;k<ns;k++){ Seg*g=&S[k]; if(fabs(y[i]-(g->y1+g->y2)/2)>400) continue;
          closest(x[i],y[i],g->x1,g->y1,g->x2,g->y2,&qx,&qy);
          if(collide_point(x[i],y[i],qx,qy,RAD+g->th,&nx,&ny,&pen)){
            x[i]+=nx*pen; y[i]+=ny*pen; double vn=vx[i]*nx+vy[i]*ny;
            if(vn<0){ double e=0.35; vx[i]-=(1+e)*vn*nx; vy[i]-=(1+e)*vn*ny;
              double tx=-ny, ty=nx, vt=vx[i]*tx+vy[i]*ty; vx[i]-=0.0002*vt*tx; vy[i]-=0.0002*vt*ty;
              if(ev&&-vn>110) fprintf(ev,"%.4f %c %d %.0f\n",tt,g->kind==1?'P':'W',i,-vn); }
          } }
        for(int k=0;k<nc;k++){ Cir*c=&C[k]; if(fabs(y[i]-c->y)>120) continue;
          if(collide_point(x[i],y[i],c->x,c->y,RAD+c->r,&nx,&ny,&pen)){
            x[i]+=nx*pen; y[i]+=ny*pen; double vn=vx[i]*nx+vy[i]*ny;
            if(vn<0){ double e = c->kind==1? 0.0 : 0.55; vx[i]-=(1+e)*vn*nx; vy[i]-=(1+e)*vn*ny;
              if(c->kind==1){ double kick=520; vx[i]+=nx*kick; vy[i]+=ny*kick*(ny<0?0.55:1.0); }
              if(ev&&(-vn>80||c->kind==1)) fprintf(ev,"%.4f %c %d %.0f\n",tt,c->kind==1?'U':'G',i,-vn); }
          } }
        for(int k=0;k<nr;k++){ Rot*r=&RT[k]; if(fabs(y[i]-r->cy)>r->hl+60) continue;
          double a=r->ph+r->om*tt, ex=cos(a)*r->hl, ey=sin(a)*r->hl;
          closest(x[i],y[i],r->cx-ex,r->cy-ey,r->cx+ex,r->cy+ey,&qx,&qy);
          if(collide_point(x[i],y[i],qx,qy,RAD+11,&nx,&ny,&pen)){
            x[i]+=nx*pen; y[i]+=ny*pen;
            double bvx=-r->om*(qy-r->cy), bvy=r->om*(qx-r->cx);
            double rvx=vx[i]-bvx, rvy=vy[i]-bvy, vn=rvx*nx+rvy*ny;
            if(vn<0){ double e=0.45; vx[i]-=(1+e)*vn*nx; vy[i]-=(1+e)*vn*ny;
              if(ev&&-vn>110) fprintf(ev,"%.4f R %d %.0f\n",tt,i,-vn); }
          } }
      }
      for(int i=0;i<N;i++) if(outt[i]==0) for(int j=i+1;j<N;j++) if(outt[j]==0){
        double dx=x[j]-x[i], dy=y[j]-y[i], d2=dx*dx+dy*dy;
        if(d2<4*RAD*RAD && d2>1e-9){
          double d=sqrt(d2), nx=dx/d, ny=dy/d, rv=(vx[j]-vx[i])*nx+(vy[j]-vy[i])*ny;
          double ov=(2*RAD-d)/2; x[i]-=nx*ov; y[i]-=ny*ov; x[j]+=nx*ov; y[j]+=ny*ov;
          if(rv<0){ double e=0.8, jv=(1+e)*rv/2; vx[i]+=jv*nx; vy[i]+=jv*ny; vx[j]-=jv*nx; vy[j]-=jv*ny;
            if(ev&&-rv>120) fprintf(ev,"%.4f B %d %.0f\n",tt,i,-rv); }
        }
      }
      // anti-stall
      for(int i=0;i<N;i++) if(outt[i]==0){ double v=sqrt(vx[i]*vx[i]+vy[i]*vy[i]);
        if(v<40) slow[i]+=dt; else slow[i]=0;
        if(slow[i]>0.5){ vx[i]+=(rnd()-0.5)*300; vy[i]+=-120; slow[i]=0; } }
      // cuts
      if(nl<nT && tt>=T[nl]-0.9 && alive>2){
        int idx[N], m=0; for(int i=0;i<N;i++) if(outt[i]==0) idx[m++]=i;
        // sort by y ascending (smallest y = furthest back)
        for(int a=0;a<m;a++) for(int b=a+1;b<m;b++) if(y[idx[b]]<y[idx[a]]){int q=idx[a];idx[a]=idx[b];idx[b]=q;}
        int last=idx[0], second=idx[1];
        double gp=y[second]-y[last];
        int ok = (tt>=T[nl]+0.9) || (gp<55 && gp>8 && vy[second]>250 && maxyLastBefore[last]<y[second]-4);
        if(ok){
        lineY[nl]=y[second]; gapAt[nl]=y[second]-y[last];
        outt[last]=tt; alive--;
        if(ev) fprintf(ev,"%.4f X %d %d\n",tt,last,alive);
        printf("cut %d t=%.2f y=%.0f out=%d gap=%.0f lastmax=%.0f\n",nl+1,tt,lineY[nl],last,gapAt[nl],maxyLastBefore[last]);
        nl++;
      }}
      if(finY<0 && tt>=TF-1.0 && alive==2){
        int a=-1,b=-1; for(int i=0;i<N;i++) if(outt[i]==0){ if(a<0)a=i; else b=i; }
        int lead = y[a]>y[b]?a:b, lose = lead==a?b:a;
        double gp=y[lead]-y[lose];
        if((gp>10 && gp<60 && vy[lead]>350 && maxyLastBefore[lose]<y[lead]-4) || tt>=TF+1.5){
        finY=y[lead]; winner=lead; tfin=tt; outt[lose]=tt+0.0001;
        if(ev) fprintf(ev,"%.4f F %d %d\n",tt,lead,lose);
        printf("finish t=%.2f y=%.0f winner=%d gap=%.0f\n",tt,finY,lead,y[lead]-y[lose]);
      }}
    }
    if(f){ for(int i=0;i<N;i++){ float p[4]={(float)x[i],(float)y[i],(float)ang[i],(float)outt[i]}; fwrite(p,4,4,f);} }
    if(tfin>0 && t>tfin+4.0) break;
  }
  if(co){
    for(int k=0;k<ns;k++) fprintf(co,"S %.1f %.1f %.1f %.1f %.1f %d\n",S[k].x1,S[k].y1,S[k].x2,S[k].y2,S[k].th,S[k].kind);
    for(int k=0;k<nc;k++) fprintf(co,"C %.1f %.1f %.1f %d\n",C[k].x,C[k].y,C[k].r,C[k].kind);
    for(int k=0;k<nr;k++) fprintf(co,"R %.1f %.1f %.1f %.4f %.4f\n",RT[k].cx,RT[k].cy,RT[k].hl,RT[k].om,RT[k].ph);
    for(int k=0;k<nl;k++) fprintf(co,"L %.1f %d\n",lineY[k],k+1);
    fprintf(co,"F %.1f\n",finY); fclose(co);
  }
  printf("seed %llu winner %d tfin %.2f end %.0f\n",seed,winner,tfin,yend);
  if(f) fclose(f); if(ev) fclose(ev); return 0;
}
