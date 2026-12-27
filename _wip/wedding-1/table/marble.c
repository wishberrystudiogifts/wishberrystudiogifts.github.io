/* Real (mathematical) marbling: drops of ink that push each other, then combs. Usage: marble OUT.ppm W H SEED */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef struct{float x,y,r;int c;}D; static D d[4000]; static int n=0;
static float R(void){return rand()/(float)RAND_MAX;}
static float pal[5][3]={{239,230,210},{84,96,62},{168,96,63},{46,53,36},{184,146,74}};
int main(int c,char**v){int W=atoi(v[2]),H=atoi(v[3]);srand(atoi(v[4]));int S=3;
 /* three rounds on a jittered grid, so no large empty areas; every colour gets an ivory drop inside it (thin rings) */
 for(int g=0;g<3;g++)for(int k=0,G=118,X=(W+360)/G,Y=(H+360)/G;k<X*Y;k++){int p=(k*61)%(X*Y);float x=(p%X+.5f+(R()-.5f)*.9f+g*.33f)*G-190,y=(p/X+.5f+(R()-.5f)*.9f+g*.5f)*G-190,q=R();
  if(q<.34){d[n++]=(D){x,y,34+R()*12,1};d[n++]=(D){x,y,26+R()*12,0};if(R()<.5)d[n++]=(D){x,y,14+R()*8,2};}
  else if(q<.60){d[n++]=(D){x,y,32+R()*12,2};d[n++]=(D){x,y,26+R()*12,0};}
  else if(q<.76){d[n++]=(D){x,y,12+R()*5,4};d[n++]=(D){x,y,38+R()*12,0};}
  else if(q<.92){d[n++]=(D){x,y,20+R()*8,3};d[n++]=(D){x,y,28+R()*10,0};}
  else d[n++]=(D){x,y,34+R()*12,0};}
 float s1=64,z1=70,s2=64,z2=64,s3=52,z3=46; unsigned char*o=malloc(W*H*3);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float a[3]={0,0,0};
  for(int k=0;k<S*S;k++){float x=i+(k%S+.5f)/S,y=j+(k/S+.5f)/S;
   /* inverse order: wave, comb 3 (down), comb 2 (left), comb 1 (up) */
   x-=7*sinf(y*.011f+1)+3*sinf(y*.027f); y-=6*sinf(x*.009f);
   float m=fmodf(x+4000,s3),e=fabsf(m-s3/2)/(s3/2); y-=z3*powf(e,2.2f);
   m=fmodf(y+4000,s2);e=fabsf(m-s2/2)/(s2/2); x+=z2*powf(e,1.8f);
   m=fmodf(x+4021,s1);e=fabsf(m-s1/2)/(s1/2); y+=z1*powf(e,1.8f);
   int col=0; for(int q=n-1;q>=0;q--){float dx=x-d[q].x,dy=y-d[q].y,r2=dx*dx+dy*dy,rr=d[q].r*d[q].r;
    if(r2<rr){col=d[q].c;break;} float f=sqrtf(1-rr/r2);x=d[q].x+dx*f;y=d[q].y+dy*f;}
   for(int t=0;t<3;t++)a[t]+=pal[col][t];}
  for(int t=0;t<3;t++)o[(j*W+i)*3+t]=a[t]/(S*S)+.5f;}
 FILE*f=fopen(v[1],"wb");fprintf(f,"P6 %d %d 255\n",W,H);fwrite(o,1,W*H*3,f);fclose(f);}
