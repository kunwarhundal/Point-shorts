// Physics #7: Galton board. Deterministic 2D sim of N marbles falling through a triangular
// peg lattice into 11 bins (marble-peg collisions + walls; marbles in bins stack into slots).
// usage: ./galton N seed > frames.bin   (sim-only stats on stderr)
// Per frame: int32 nActive, then nActive*(float x, float y, int16 colorIdx, int16 pad),
// int32 counts[11], int32 nEvents, events*(int16 type(0=peg,1=land), int16 arg(row or bin)).
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#ifndef REST
#define REST 1.1f
#define JIT 90
#define VXM 120
#endif
#define ROWS 10
#define NB 11
#define S 76.0f
#define CX 500.0f
#define TOP 430.0f
#define VS 64.0f
#define PR 7.0f
#define BR 7.0f
#define BIN_TOP 1060.0f
#define BIN_BOT 1488.0f
#define FPS 30
#define SUB 16
static uint32_t rs=12345; static float rnd(){ rs^=rs<<13; rs^=rs>>17; rs^=rs<<5; return (rs&0xffffff)/16777216.0f; }
typedef struct {float x,y,vx,vy; int state; int bin, slot; float tx,ty; int lastpeg; int col;} B;
int main(int argc,char**argv){
  int N=argc>1?atoi(argv[1]):600; rs=argc>2?atoi(argv[2]):12345; int dump=argc>3?0:1;
  B*b=calloc(N,sizeof(B)); int counts[NB]={0}; int spawned=0;
  float g=1500.0f, dt=1.0f/FPS/SUB; int maxf=FPS*40; int settledframe=-1;
  int per_row=5; float d=2*BR*0.98f;
  for(int f=0; f<maxf; f++){
    float t=(float)f/FPS;
    // spawn schedule: slow start, then ramp
    float rate = t<3.0f? 2.0f : (t<6.0f? 6.0f : (t<9.0f? 18.0f : 45.0f));
    static float acc=0; acc+=rate/FPS;
    while(acc>=1 && spawned<N){ acc-=1; B*p=&b[spawned]; p->x=CX+(rnd()-0.5f)*3.0f; p->y=345; p->vx=(rnd()-0.5f)*20; p->vy=60; p->state=1; p->lastpeg=-1; p->col=spawned; spawned++; }
    int ev[4000][2]; int ne=0;
    for(int s=0;s<SUB;s++){
      for(int i=0;i<spawned;i++){ B*p=&b[i];
        if(p->state==1){
          p->vy+=g*dt; p->x+=p->vx*dt; p->y+=p->vy*dt;
          int r=(int)floorf((p->y-TOP)/VS+0.5f);
          for(int rr=r-1; rr<=r+1; rr++){ if(rr<0||rr>=ROWS) continue;
            float py=TOP+rr*VS;
            for(int j=0;j<=rr+1;j++){ float px=CX+(j-(rr+1)/2.0f)*S;
              float dx=p->x-px, dy=p->y-py, dd=dx*dx+dy*dy, R=PR+BR;
              if(dd<R*R && dd>1e-6f){ float dist=sqrtf(dd), nx=dx/dist, ny=dy/dist;
                p->x=px+nx*R; p->y=py+ny*R; float vn=p->vx*nx+p->vy*ny;
                if(vn<0){ p->vx-=REST*vn*nx; p->vy-=REST*vn*ny; p->vx+= (rnd()-0.5f)*JIT; if(p->vx>VXM)p->vx=VXM; if(p->vx<-VXM)p->vx=-VXM; 
                  int id=rr*100+j; if(id!=p->lastpeg && ne<4000){ ev[ne][0]=0; ev[ne][1]=rr; ne++; } p->lastpeg=id; }
              }}}
          float lw=CX-NB*S/2+BR, rw=CX+NB*S/2-BR;
          if(p->x<lw){p->x=lw; p->vx=fabsf(p->vx)*0.5f;} if(p->x>rw){p->x=rw; p->vx=-fabsf(p->vx)*0.5f;}
          p->vx*=0.9995f;
          if(p->y>=BIN_TOP-30){ int bi=(int)floorf((p->x-(CX-NB*S/2))/S); if(bi<0)bi=0; if(bi>=NB)bi=NB-1;
            p->bin=bi; p->slot=counts[bi]++; p->state=2;
            int row=p->slot/per_row, c=p->slot%per_row; float bx=CX-NB*S/2+bi*S+S/2;
            p->tx=bx+(c-(per_row-1)/2.0f)*13.8f; p->ty=BIN_BOT-BR-1-row*13.1f;
            p->vx=0; }
        } else if(p->state==2){
          p->vy+=g*dt; p->y+=p->vy*dt; p->x+= (p->tx-p->x)*0.02f;
          if(p->y>=p->ty){ p->y=p->ty; p->x=p->tx; p->state=3; if(ne<4000){ev[ne][0]=1; ev[ne][1]=p->bin; ne++;} }
        }
      }
    }
    int na=spawned;
    if(dump){ fwrite(&na,4,1,stdout);
      for(int i=0;i<na;i++){ float xy[2]={b[i].x,b[i].y}; int16_t c[2]={(int16_t)b[i].col,(int16_t)b[i].state}; fwrite(xy,4,2,stdout); fwrite(c,2,2,stdout);} 
      fwrite(counts,4,NB,stdout); fwrite(&ne,4,1,stdout); for(int e=0;e<ne;e++){int16_t q[2]={(int16_t)ev[e][0],(int16_t)ev[e][1]}; fwrite(q,2,2,stdout);} }
    int done=(spawned==N); for(int i=0;i<spawned&&done;i++) if(b[i].state!=3) done=0;
    if(done && settledframe<0){ settledframe=f; maxf=f+1; }
  }
  fprintf(stderr,"settled at %.2fs counts:",settledframe/(float)FPS); int mx=0;
  for(int i=0;i<NB;i++){ fprintf(stderr," %d",counts[i]); if(counts[i]>mx)mx=counts[i]; } fprintf(stderr," max=%d rows=%d\n",mx,(mx+4)/5);
  return 0;
}
