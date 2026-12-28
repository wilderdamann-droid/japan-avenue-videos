/* Tiny cel-shading rasterizer: z-buffer, toon bands, rim light, face texture, ink outlines. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define TS 512
/* v: per vertex x,y,invz, nx,ny,nz, u,v (8 floats), 3 vertices per triangle */
void raster(const float*v,const uint8_t*col,const int*meta,int ntri,const uint8_t*tex,
            uint8_t*img,float*zb,uint16_t*ids,int W,int H){
  const float L[3]={-0.42f,0.62f,0.66f};
  for(int t=0;t<ntri;t++){
    const float*a=v+t*24,*b=a+8,*c=a+16; const uint8_t*base=col+t*3;
    int id=meta[t*3],unlit=meta[t*3+1],tx=meta[t*3+2];
    float area=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
    if(fabsf(area)<1e-4f) continue;
    float mnx=fminf(a[0],fminf(b[0],c[0])),mxx=fmaxf(a[0],fmaxf(b[0],c[0]));
    float mny=fminf(a[1],fminf(b[1],c[1])),mxy=fmaxf(a[1],fmaxf(b[1],c[1]));
    int x0=mnx<0?0:(int)mnx,x1=mxx>W-1?W-1:(int)mxx+1,y0=mny<0?0:(int)mny,y1=mxy>H-1?H-1:(int)mxy+1;
    if(x1>W-1)x1=W-1; if(y1>H-1)y1=H-1;
    float ia=1.f/area;
    for(int y=y0;y<=y1;y++){ float py=y+.5f;
      for(int x=x0;x<=x1;x++){ float px=x+.5f;
        float w0=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*ia;
        float w1=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*ia;
        float w2=1.f-w0-w1;
        if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f) continue;
        float iz=w0*a[2]+w1*b[2]+w2*c[2]; int p=y*W+x;
        if(iz<=zb[p]) continue;
        float q0=w0*a[2]/iz,q1=w1*b[2]/iz,q2=w2*c[2]/iz;
        float r=base[0],g=base[1],bl=base[2];
        if(tx>=0){ float u=q0*a[6]+q1*b[6]+q2*c[6], vv=q0*a[7]+q1*b[7]+q2*c[7];
          if(u>0&&u<1&&vv>0&&vv<1){ const uint8_t*s=tex+((size_t)tx*TS*TS+(int)(vv*TS)*TS+(int)(u*TS))*4;
            float al=s[3]/255.f; r=r*(1-al)+s[0]*al; g=g*(1-al)+s[1]*al; bl=bl*(1-al)+s[2]*al; } }
        if(!unlit){
          float nx=q0*a[3]+q1*b[3]+q2*c[3],ny=q0*a[4]+q1*b[4]+q2*c[4],nz=q0*a[5]+q1*b[5]+q2*c[5];
          float n=sqrtf(nx*nx+ny*ny+nz*nz)+1e-6f; nx/=n;ny/=n;nz/=n;
          float d=nx*L[0]+ny*L[1]+nz*L[2];
          float k=(d-0.08f)/0.08f; k=k<0?0:k>1?1:k;
          r*=0.70f+0.30f*k; g*=0.63f+0.37f*k; bl*=0.76f+0.24f*k;
          if(nz<0.38f&&d>0.25f){ r+=(255-r)*.35f; g+=(255-g)*.35f; bl+=(255-bl)*.35f; }
        }
        zb[p]=iz; ids[p]=(uint16_t)id; img[p*3]=(uint8_t)r; img[p*3+1]=(uint8_t)g; img[p*3+2]=(uint8_t)bl;
      }
    }
  }
}
void outline(uint8_t*img,const float*zb,const uint16_t*ids,int W,int H,int k){
  uint8_t*m=(uint8_t*)calloc((size_t)W*H,1);
  for(int y=k;y<H-k;y++) for(int x=k;x<W-k;x++){
    int p=y*W+x; int nb[4]={p-k,p+k,p-k*W,p+k*W};
    for(int j=0;j<4;j++){ int q=nb[j];
      if(ids[q]!=ids[p] && ids[q] && zb[q]>zb[p]*0.999f){ m[p]=1; break; } }
  }
  for(int p=0;p<W*H;p++) if(m[p]){ img[p*3]=38; img[p*3+1]=24; img[p*3+2]=44; }
  free(m);
}
