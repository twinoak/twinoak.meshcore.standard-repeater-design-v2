/* A* on a two-layer grid with 45-degree moves, a bend penalty and through vias. Used by router.py through ctypes. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float f; float g; int k; } HN;
static HN *H=0; static int hn=0,hcap=0;
static float *G=0; static int *CAME=0; static int *STAMP=0; static uint8_t *DIR=0; static int cap=0, gen=0;
static void hpush(float f,float g,int k){
  if(hn>=hcap){hcap=hcap?hcap*2:1<<16; H=(HN*)realloc(H,hcap*sizeof(HN));}
  int i=hn++;
  while(i>0){int p=(i-1)>>1; if(H[p].f<=f) break; H[i]=H[p]; i=p;}
  H[i].f=f;H[i].g=g;H[i].k=k;
}
static HN hpop(void){
  HN top=H[0]; HN last=H[--hn]; int i=0;
  for(;;){int c=2*i+1; if(c>=hn) break; if(c+1<hn && H[c+1].f<H[c].f) c++; if(H[c].f>=last.f) break; H[i]=H[c]; i=c;}
  H[i]=last; return top;
}
static inline float heur(int ix,int iy,int hx0,int hy0,int hx1,int hy1){
  int dx=ix<hx0?hx0-ix:(ix>hx1?ix-hx1:0), dy=iy<hy0?hy0-iy:(iy>hy1?iy-hy1:0);
  int mn=dx<dy?dx:dy; return (float)(dx+dy)-0.5857864f*mn;
}
int route(int nx,int ny,const uint8_t*f0,const uint8_t*f1,const uint8_t*vok,const int*src,int nsrc,
          const uint8_t*t0,const uint8_t*t1,const uint8_t*p0,const uint8_t*p1,float pen_cost,int hx0,int hy0,int hx1,int hy1,int use_h,
          float via_cost,float bend_cost,int bx0,int by0,int bx1,int by1,int maxexp,int*out,int maxout){
  int N=nx*ny;
  if(cap<2*N){cap=2*N; G=(float*)realloc(G,cap*sizeof(float)); CAME=(int*)realloc(CAME,cap*sizeof(int)); STAMP=(int*)realloc(STAMP,cap*sizeof(int)); DIR=(uint8_t*)realloc(DIR,cap); memset(STAMP,0,cap*sizeof(int)); gen=0;}
  gen++; hn=0;
  const uint8_t*F[2]={f0,f1}; const uint8_t*T[2]={t0,t1}; const uint8_t*P[2]={p0,p1};
  static const int DX[8]={1,-1,0,0,1,1,-1,-1}, DY[8]={0,0,1,-1,1,-1,1,-1};
  static const float DC[8]={1,1,1,1,1.41421356f,1.41421356f,1.41421356f,1.41421356f};
  for(int i=0;i<nsrc;i++){int k=src[i]; int l=k>=N; int r=k-l*N; int iy=r/nx, ix=r-iy*nx;
    STAMP[k]=gen; G[k]=0; CAME[k]=-1; DIR[k]=9; hpush(use_h?heur(ix,iy,hx0,hy0,hx1,hy1):0,0,k);}
  int cnt=0;
  while(hn){
    HN n=hpop(); int k=n.k; if(n.g>G[k]) continue;
    int l=k>=N; int r=k-l*N; int iy=r/nx, ix=r-iy*nx;
    if(T[l][r]){int m=0; int q=k; while(q>=0){ if(m<maxout) out[m]=q; m++; q=CAME[q]; } return m;}
    if(++cnt>maxexp) return -1;
    const uint8_t*fl=F[l]; uint8_t d0=DIR[k];
    for(int d=0;d<8;d++){ int jx=ix+DX[d], jy=iy+DY[d];
      if(jx<bx0||jy<by0||jx>=bx1||jy>=by1) continue;
      int q=jy*nx+jx; if(!fl[q]) continue;
      if(d>=4 && !(fl[iy*nx+jx] && fl[jy*nx+ix])) continue;
      float ng=n.g+DC[d]+((d0<8&&d0!=d)?bend_cost:0)+P[l][q]*pen_cost;
      int kk=l*N+q;
      if(STAMP[kk]!=gen || ng<G[kk]){STAMP[kk]=gen;G[kk]=ng;CAME[kk]=k;DIR[kk]=(uint8_t)d;hpush(ng+(use_h?heur(jx,jy,hx0,hy0,hx1,hy1):0),ng,kk);}
    }
    if(vok[r]){ int kk=(1-l)*N+r; float ng=n.g+via_cost+P[1-l][r]*pen_cost;
      if(STAMP[kk]!=gen||ng<G[kk]){STAMP[kk]=gen;G[kk]=ng;CAME[kk]=k;DIR[kk]=8;hpush(ng+(use_h?heur(ix,iy,hx0,hy0,hx1,hy1):0),ng,kk);} }
  }
  return 0;
}
