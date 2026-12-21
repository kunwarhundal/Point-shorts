/* Physics #6 "Every bounce adds a side": ball inside a rotating regular polygon;
   each wall hit adds one side (3 -> NMAX). Deterministic; writes frames + events.
   usage: side_adder OUTFILE [vx vy speedmul] */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define FPS 30
#define SUB 80
int main(int argc,char**argv){
  const double CX=520,CY=920,R=400,BR=20,W=0.35; const int NMAX=50;
  double px=CX-40,py=CY-120, vx=argc>2?atof(argv[2]):330, vy=argc>3?atof(argv[3]):620;
  double mul=argc>4?atof(argv[4]):1.03, vmax=2600;
  FILE*f=fopen(argv[1],"w"); int n=3; double t=0,dt=1.0/(FPS*SUB),last=-1,tend=-1;
  for(int fr=0;fr<FPS*60;fr++){
    double th=W*t; fprintf(f,"F %.3f %.3f %d %.5f\n",px,py,n,th);
    if(tend>0 && t>tend+5) break;
    for(int s=0;s<SUB;s++){
      t+=dt; px+=vx*dt; py+=vy*dt; th=W*t;
      if(n>=NMAX){ /* final: circle wall */
        double dx=px-CX,dy=py-CY,d=sqrt(dx*dx+dy*dy);
        if(d>R-BR){double nx=dx/d,ny=dy/d,vn=vx*nx+vy*ny; if(vn>0){vx-=2*vn*nx;vy-=2*vn*ny;} px-=(d-(R-BR))*nx;py-=(d-(R-BR))*ny;}
        continue; }
      double a=R*cos(M_PI/n);
      for(int k=0;k<n;k++){
        double ang=th+2*M_PI*(k+0.5)/n-M_PI/2, nx=cos(ang),ny=sin(ang);
        double d=(px-CX)*nx+(py-CY)*ny;
        if(d>a-BR){ double vn=vx*nx+vy*ny;
          px-=(d-(a-BR))*nx; py-=(d-(a-BR))*ny;
          if(vn>0){ vx-=2*vn*nx; vy-=2*vn*ny;
            if(t-last>0.04){ last=t;
              double sp=sqrt(vx*vx+vy*vy), ns=fmin(vmax,sp*mul); vx*=ns/sp; vy*=ns/sp;
              fprintf(f,"E %.4f %.3f %.3f %d\n",t,px+BR*nx,py+BR*ny,n);
              n++; if(n==NMAX) tend=t; } }
          break; } }
    }
  }
  fprintf(f,"T %.4f\n",tend); fclose(f); fprintf(stderr,"T50=%.2f\n",tend); return 0; }
