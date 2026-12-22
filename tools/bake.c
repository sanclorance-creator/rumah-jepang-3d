// Penghitung cahaya global (radiosity lewat ray tracing) untuk lightmap siang & malam.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
#include <stdint.h>
#include <time.h>
#include <embree4/rtcore.h>
typedef struct{float x,y,z;}V; static inline V v3(float a,float b,float c){V r={a,b,c};return r;} static inline V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);} static inline V mul(V a,float s){return v3(a.x*s,a.y*s,a.z*s);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static inline V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));}
static int NT,NM,NL,NX; static float*uv1; static int*tm; static float*alb; static int*mt; static V*gn; static int AW[2],AH[2];
static float *Edir[2],*Eind[2],*Enew[2]; // tiap texel: KC float (siang rgb, malam rgb, arah siang xyz, arah malam xyz); Edir = matahari / lampu langsung
#define KC 12
#define KB (KC*4)
static float*lampv,*Elam; static V SUN; static V SUNC;
static inline uint32_t rn(uint32_t*s){uint32_t x=*s;x^=x<<13;x^=x>>17;x^=x<<5;return *s=x;} static inline float rf(uint32_t*s){return (rn(s)>>8)*(1.f/16777216.f);}
// mt: 0 padat, 1 tembus (kaca/lampu), 2 washi, 3 daun, 4 air
static RTCScene SC_; static int*gm[3]; typedef struct{struct RTCRayQueryContext c;uint32_t*rs;}Ctx;
static void saring(const struct RTCFilterFunctionNArguments*a){Ctx*c=(Ctx*)a->context;if(rf(c->rs)>.5f)a->valid[0]=0;}
static int trace(V o,V d,float tmax,int any,uint32_t*rs,float*tt,float*bu,float*bv){Ctx c;rtcInitRayQueryContext(&c.c);c.rs=rs;
 if(any){struct RTCRay __attribute__((aligned(16))) r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=1e-5f;r.tfar=tmax;r.time=0;r.mask=1;r.id=0;r.flags=0;struct RTCOccludedArguments q;rtcInitOccludedArguments(&q);q.context=&c.c;rtcOccluded1(SC_,&r,&q);return r.tfar<0?0:-1;}
 struct RTCRayHit __attribute__((aligned(16))) r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=1e-5f;r.ray.tfar=tmax;r.ray.time=0;r.ray.mask=3;r.ray.id=0;r.ray.flags=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;struct RTCIntersectArguments q;rtcInitIntersectArguments(&q);q.context=&c.c;rtcIntersect1(SC_,&r,&q);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return -1;*tt=r.ray.tfar;*bu=r.hit.u;*bv=r.hit.v;return gm[r.hit.geomID][r.hit.primID];}
static void sky(V d,float*day,float*night){float z=d.z;if(z>0){float q=fmaxf(0.f,1-z),h=q*q*q;float az=(d.x*-.55f+d.y*-.83f)*.5f+.5f;day[0]=.235f+.42f*h;day[1]=.36f+.40f*h;day[2]=.60f+.26f*h;{float g_=day[0]*.3f+day[1]*.55f+day[2]*.15f;for(int j=0;j<3;j++)day[j]=g_+(day[j]-g_)*.55f;}float gl=fmaxf(0.f,dot(d,SUN));gl=gl*gl*gl;gl=gl*gl*.55f;day[0]+=gl;day[1]+=gl*.86f;day[2]+=gl*.62f;night[0]=.012f+.055f*h*az;night[1]=.022f+.040f*h*az;night[2]=.052f+.045f*h;}else{day[0]=.10f;day[1]=.11f;day[2]=.06f;night[0]=.004f;night[1]=.006f;night[2]=.010f;}}
static V onb(V n,float a,float b){float r=sqrtf(a),p=6.2831853f*b;float x=r*cosf(p),y=r*sinf(p),z=sqrtf(fmaxf(0,1-a));V t=fabsf(n.z)<.9f?nrm(cross(v3(0,0,1),n)):nrm(cross(v3(1,0,0),n));V s=cross(n,t);return add(add(mul(t,x),mul(s,y)),mul(n,z));}
// texel
static int NTX; static V*tp,*tn; static int*ti; static uint8_t*ta,*tk; static uint8_t*valid; static float*var; static int*pairt;
static int pass,SPP; static int cursor; static pthread_mutex_t mx=PTHREAD_MUTEX_INITIALIZER;
static inline float*px(float**E,int i){return E[ta[i]]+(size_t)ti[i]*KC;}
static void gather(int i,V n,uint32_t*rs,float*E,float*vr,int*bk){V o=add(tp[i],mul(n,.0035f));float s[KC]={0},l2=0,l1=0;float r0=rf(rs),r1=rf(rs);*bk=0;float*own=px(Eind,i),*od=px(Edir,i);for(int k=0;k<SPP;k++){float a=r0+(k+.5f)*.7548776662f,b=r1+(k+.5f)*.5698402910f;a-=floorf(a);b-=floorf(b);V d=onb(n,a,b);float t,u,v;int h=trace(o,d,1e9f,0,rs,&t,&u,&v);float c[6];
  if(h<0){float dy[3],nt[3];sky(d,dy,nt);for(int j=0;j<3;j++){c[j]=dy[j]*3.14159f;c[3+j]=nt[j]*3.14159f;}}
  else{int m=tm[h];float*al=alb+m*3;int tp_=mt[m];int bf=dot(gn[h],d)>0;if(bf&&tp_==0){for(int j=0;j<6;j++)c[j]=0;if(t<.35f)(*bk)++;}
   else if(uv1[h*7]<0){for(int j=0;j<3;j++){c[j]=al[j]*(own[j]+od[j]*.4f);c[3+j]=al[j]*(own[3+j]+od[3+j]*.4f);}}
   else{int at=(int)uv1[h*7];float w=1-u-v;float x=w*uv1[h*7+1]+u*uv1[h*7+3]+v*uv1[h*7+5],y=w*uv1[h*7+2]+u*uv1[h*7+4]+v*uv1[h*7+6];int X=(int)(x*AW[at]),Y=(int)(y*AH[at]);X=X<0?0:X>=AW[at]?AW[at]-1:X;Y=Y<0?0:Y>=AH[at]?AH[at]-1:Y;size_t q=((size_t)Y*AW[at]+X)*KC;float*e=Edir[at]+q,*g=Eind[at]+q;for(int j=0;j<3;j++){c[j]=al[j]*(e[j]+g[j]);c[3+j]=al[j]*(e[3+j]+g[3+j]);}}}
  for(int j=0;j<6;j++)s[j]+=c[j];{float a_=c[0]*.3f+c[1]*.55f+c[2]*.15f,b_=c[3]*.3f+c[4]*.55f+c[5]*.15f;s[6]+=d.x*a_;s[7]+=d.y*a_;s[8]+=d.z*a_;s[9]+=d.x*b_;s[10]+=d.y*b_;s[11]+=d.z*b_;}float L=c[1]+c[4]*.6f;l1+=L;l2+=L*L;}
 for(int j=0;j<KC;j++)E[j]=s[j]/SPP;float mu=l1/SPP;for(int j=0;j<6;j++)if(!(E[j]>=0.f&&E[j]<1e4f))E[j]=0;*vr=sqrtf(fmaxf(0,l2/SPP-mu*mu)/SPP)/(mu+1e-4f);}
static void direct(int i,V n,uint32_t*rs,float*E){V o=add(tp[i],mul(n,.004f));for(int j=0;j<KC;j++)E[j]=0;float*Q=Elam+(size_t)i*6;float c=dot(n,SUN);if(c>0){int K=12;float s=0;for(int k=0;k<K;k++){V d=nrm(add(SUN,mul(v3(rf(rs)-.5f,rf(rs)-.5f,rf(rs)-.5f),.022f)));float t,u,v;if(trace(o,d,1e9f,1,rs,&t,&u,&v)<0)s++;}s*=c/K;E[0]=SUNC.x*s;E[1]=SUNC.y*s;E[2]=SUNC.z*s;}
 for(int l=0;l<NL;l++){float*q=lampv+l*10;V lp=v3(q[0],q[1],q[2]);V w=sub(lp,o);float d2=dot(w,w),dl=sqrtf(d2);if(d2>150.f||dot(w,n)<-q[3])continue;float I=fmaxf(q[4],q[7]);if(I/d2<.0012f)continue;int K=d2<9?24:d2<30?14:7;float s=0,r0=rf(rs),r1=rf(rs),r2=rf(rs);for(int k=0;k<K;k++){float a=r0+k*.8191725f,b=r1+k*.6710436f,g_=r2+k*.5497004f;a-=floorf(a);b-=floorf(b);g_-=floorf(g_);float z=2*a-1,ph=6.2831853f*b,rr=sqrtf(fmaxf(0,1-z*z)),R=q[3]*cbrtf(g_);V g=sub(add(lp,v3(R*rr*cosf(ph),R*rr*sinf(ph),R*z)),o);float dd=dot(g,g),ds=sqrtf(dd);V dir=mul(g,1/ds);float cs=dot(dir,n);if(cs<=0)continue;float t,u,v;if(trace(o,dir,ds-.001f,1,rs,&t,&u,&v)<0)s+=cs/fmaxf(dd,.02f);}s/=K;V l_=mul(w,1/(dl+1e-6f));float bn=(q[4]*.3f+q[5]*.55f+q[6]*.15f)*s,bd=(q[7]*.3f+q[8]*.55f+q[9]*.15f)*s;for(int j=0;j<3;j++){E[3+j]+=q[4+j]*s;Q[j]+=q[7+j]*s;}E[9]+=l_.x*bn;E[10]+=l_.y*bn;E[11]+=l_.z*bn;Q[3]+=l_.x*bd;Q[4]+=l_.y*bd;Q[5]+=l_.z*bd;}
 for(int j=0;j<3;j++)E[j]+=Q[j];}
static void*work(void*arg){uint32_t rs=(uint32_t)(size_t)arg*7919u+pass*104729u+12345u;for(;;){pthread_mutex_lock(&mx);int a=cursor;cursor+=2048;pthread_mutex_unlock(&mx);if(a>=NTX)break;int b=a+2048<NTX?a+2048:NTX;for(int i=a;i<b;i++){rs^=(uint32_t)i*2654435761u;if(!rs)rs=1;for(int z=0;z<3;z++)rn(&rs);float E[KC],F[KC],vr;int bk;
  if(pass==0){direct(i,tn[i],&rs,E);memcpy(px(Edir,i),E,KB);SPP=32;gather(i,tn[i],&rs,F,&vr,&bk);valid[i]=bk<SPP*.42f;}
  else if(!valid[i]){float*d=px(Enew,i);for(int j=0;j<KC;j++)d[j]=0;}
  else{gather(i,tn[i],&rs,E,&vr,&bk);memcpy(px(Enew,i),E,KB);var[i]=vr;}}}return 0;}
static void run(int p,int spp){pass=p;SPP=spp;cursor=0;pthread_t th[2];for(long k=0;k<2;k++)pthread_create(&th[k],0,work,(void*)(k+1));for(int k=0;k<2;k++)pthread_join(th[k],0);}
static void rd(void*p,size_t s,size_t n,FILE*f){if(fread(p,s,n,f)!=n){fprintf(stderr,"baca gagal\n");exit(1);}}
static int NC; static int*ch; // per chart: atlas,start,A,B
static void dilate(float**E){ // isi texel tak valid (tertimbun dinding) dari tetangga valid di chart yang sama
 for(int c=0;c<NC;c++){int s=ch[c*4+1],A=ch[c*4+2],B=ch[c*4+3],bad=0,good=0;for(int k=0;k<A*B;k++)(valid[s+k])?good++:bad++;if(!bad||!good)continue;uint8_t*m=malloc(A*B);memcpy(m,valid+s,A*B);for(int it=0;it<200&&bad;it++){int ch_=0;uint8_t*m2=malloc(A*B);memcpy(m2,m,A*B);for(int y=0;y<B;y++)for(int x=0;x<A;x++){int k=y*A+x;if(m[k])continue;float w=0,e[KC]={0};for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){int X=x+dx,Y=y+dy;if(X<0||Y<0||X>=A||Y>=B||!m[Y*A+X])continue;float*q=px(E,s+Y*A+X);for(int j=0;j<KC;j++)e[j]+=q[j];w++;}if(w>0){float*q=px(E,s+k);for(int j=0;j<KC;j++)q[j]=e[j]/w;m2[k]=1;bad--;ch_=1;}}memcpy(m,m2,A*B);free(m2);if(!ch_)break;}free(m);}}
// a-trous berpemandu: pembanding tepi memakai luma yang sudah dihaluskan 3x3, sigma dari ragam rata-rata tetangga
static void denoise(float**E,float str){static const float K[3]={.375f,.25f,.0625f};for(int c=0;c<NC;c++){int s=ch[c*4+1],A=ch[c*4+2],B=ch[c*4+3];if(A<4&&B<4)continue;int n=A*B;int wr=0;if(A>6){V d_=sub(tp[s+(B/2)*A],tp[s+(B/2)*A+A-1]);V e_=sub(tp[s+(B/2)*A],tp[s+(B/2)*A+A/2]);wr=dot(d_,d_)<1e-7f&&dot(e_,e_)>1e-5f;}
#define BX(X) if(wr){X=X%(A-1);if(X<0)X+=A-1;}
  float*a=malloc((size_t)n*KB),*b=malloc((size_t)n*KB),*vr=malloc(n*4),*ga=malloc(n*8);for(int k=0;k<n;k++)memcpy(a+k*KC,px(E,s+k),KB);
  for(int y=0;y<B;y++)for(int x=0;x<A;x++){float w=0,q=0;for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){int X=x+dx,Y=y+dy;BX(X)if(X<0||Y<0||X>=A||Y>=B||!valid[s+Y*A+X])continue;q+=var[s+Y*A+X];w++;}vr[y*A+x]=w>0?q/w:.05f;}
  for(int it=0;it<5;it++){int st=1<<it;
   for(int y=0;y<B;y++)for(int x=0;x<A;x++){float w=0,g0=0,g1=0;for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){int X=x+dx,Y=y+dy;BX(X)if(X<0||Y<0||X>=A||Y>=B)continue;float*q=a+(Y*A+X)*KC;float z=(dx?1.f:2.f)*(dy?1.f:2.f);g0+=z*(q[0]+q[1]+q[2]);g1+=z*(q[3]+q[4]+q[5]);w+=z;}ga[(y*A+x)*2]=g0/w+1e-3f;ga[(y*A+x)*2+1]=g1/w+1e-3f;}
   for(int y=0;y<B;y++)for(int x=0;x<A;x++){int k=y*A+x;float w[2]={0},e[KC]={0};float ld=ga[k*2],ln=ga[k*2+1];float sg=(vr[k]*str+.010f)/(1+it*.9f);for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){int X=x+dx*st,Y=y+dy*st;BX(X)if(X<0||Y<0||X>=A||Y>=B)continue;int kk=Y*A+X;float*q=a+kk*KC;float g=K[abs(dx)]*K[abs(dy)];float d0=(ga[kk*2]-ld)/(ld+ga[kk*2])*2,d1=(ga[kk*2+1]-ln)/(ln+ga[kk*2+1])*2;float w0=g*expf(-fminf(60.f,d0*d0/(2*sg*sg))),w1=g*expf(-fminf(60.f,d1*d1/(2*sg*sg)));w[0]+=w0;w[1]+=w1;for(int j=0;j<3;j++){e[j]+=q[j]*w0;e[6+j]+=q[6+j]*w0;e[3+j]+=q[3+j]*w1;e[9+j]+=q[9+j]*w1;}}for(int j=0;j<3;j++){b[k*KC+j]=e[j]/w[0];b[k*KC+6+j]=e[6+j]/w[0];b[k*KC+3+j]=e[3+j]/w[1];b[k*KC+9+j]=e[9+j]/w[1];}}float*t=a;a=b;b=t;}
  if(wr)for(int y=0;y<B;y++)memcpy(a+(y*A+A-1)*KC,a+(y*A)*KC,KB);for(int k=0;k<n;k++)memcpy(px(E,s+k),a+k*KC,KB);free(a);free(b);free(vr);free(ga);}}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int spp=atoi(v[3]),low=atoi(v[4]);int hd[8];rd(hd,4,8,f);NT=hd[0];NM=hd[1];NL=hd[2];NTX=hd[3];NC=hd[4];float sv[6];rd(sv,4,6,f);SUN=nrm(v3(sv[0],sv[1],sv[2]));SUNC=v3(sv[3],sv[4],sv[5]);rd(AW,4,2,f);rd(AH,4,2,f);
 float*tv=malloc(NT*36L);rd(tv,36,NT,f);uv1=malloc(NT*28L);rd(uv1,28,NT,f);tm=malloc(NT*4L);rd(tm,4,NT,f);alb=malloc(NM*12);rd(alb,12,NM,f);mt=malloc(NM*4);rd(mt,4,NM,f);lampv=malloc(NL*40+4);rd(lampv,40,NL,f);Elam=calloc((size_t)NTX*6,4);tp=malloc(NTX*12L);rd(tp,12,NTX,f);tn=malloc(NTX*12L);rd(tn,12,NTX,f);ti=malloc(NTX*4L);rd(ti,4,NTX,f);ta=malloc(NTX);rd(ta,1,NTX,f);tk=malloc(NTX);rd(tk,1,NTX,f);pairt=malloc(NTX*4L);rd(pairt,4,NTX,f);ch=malloc(NC*16L);rd(ch,16,NC,f);fclose(f);
 gn=malloc(NT*12L);for(int i=0;i<NT;i++){float*p=tv+i*9;V a=v3(p[0],p[1],p[2]);gn[i]=cross(sub(v3(p[3],p[4],p[5]),a),sub(v3(p[6],p[7],p[8]),a));}
 RTCDevice D=rtcNewDevice("threads=2");SC_=rtcNewScene(D);rtcSetSceneBuildQuality(SC_,RTC_BUILD_QUALITY_HIGH);for(int g=0;g<3;g++){int n=0;for(int i=0;i<NT;i++){int m=mt[tm[i]];int k=m==1?-1:m==3?1:m==4?2:0;n+=k==g;}gm[g]=malloc(n*4+4);RTCGeometry G=rtcNewGeometry(D,RTC_GEOMETRY_TYPE_TRIANGLE);float*vb=rtcSetNewGeometryBuffer(G,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,n*3+3);unsigned*ib=rtcSetNewGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,n);int q=0;for(int i=0;i<NT;i++){int m=mt[tm[i]];int k=m==1?-1:m==3?1:m==4?2:0;if(k!=g)continue;memcpy(vb+q*9,tv+i*9L,36);ib[q*3]=q*3;ib[q*3+1]=q*3+1;ib[q*3+2]=q*3+2;gm[g][q++]=i;}if(g==1){rtcSetGeometryIntersectFilterFunction(G,saring);rtcSetGeometryOccludedFilterFunction(G,saring);}rtcSetGeometryMask(G,g==2?2:1);rtcCommitGeometry(G);rtcAttachGeometryByID(SC_,G,g);rtcReleaseGeometry(G);}rtcCommitScene(SC_);fprintf(stderr,"embree siap, %d tri, %d texel\n",NT,NTX);
#ifdef CEK
#define PERIKSA(E,nm) {long z=0,first=-1;for(int i=0;i<NTX;i++){float*q=px(E,i);for(int j=0;j<KC;j++)if(isnan(q[j])||isinf(q[j])){z++;if(first<0){first=i*100L+j;}}}fprintf(stderr,"  nan %s %ld awal %ld\n",nm,z,first);if(first>=0){int i=first/100;fprintf(stderr,"   p %g %g %g n %g %g %g valid %d\n",tp[i].x,tp[i].y,tp[i].z,tn[i].x,tn[i].y,tn[i].z,valid[i]);}}
#else
#define PERIKSA(E,nm)
#endif
 for(int a=0;a<2;a++){size_t n=(size_t)AW[a]*AH[a]*KC;Edir[a]=calloc(n,4);Eind[a]=calloc(n,4);Enew[a]=calloc(n,4);}valid=calloc(NTX,1);var=calloc(NTX,4);time_t t0=time(0);
 run(0,32);PERIKSA(Edir,"dir")long bad=0;for(int i=0;i<NTX;i++)bad+=!valid[i];dilate(Edir);fprintf(stderr,"langsung selesai %lds, tertimbun %ld\n",(long)(time(0)-t0),bad);
 // kertas washi meneruskan cahaya dari sisi lain
 int P=6;for(int p=1;p<=P;p++){run(p,p==P?spp:low);PERIKSA(Enew,"baru")dilate(Enew);PERIKSA(Enew,"dilate")if(p==P)denoise(Enew,3.0f);PERIKSA(Enew,"denoise")
  float*tmp=malloc(NTX*(long)KB);for(int i=0;i<NTX;i++){float*e=px(Enew,i);memcpy(tmp+i*KC,e,KB);if(tk[i]&&pairt[i]>=0){float*o=px(Enew,pairt[i]),*d=px(Edir,pairt[i]);for(int j=0;j<6;j++)tmp[i*KC+j]=e[j]+.85f*(o[j]+d[j]);}}
  for(int i=0;i<NTX;i++)memcpy(px(Eind,i),tmp+i*KC,KB);free(tmp);fprintf(stderr,"lintasan %d %lds\n",p,(long)(time(0)-t0));}
 for(int i=0;i<NTX;i++){float*g=px(Eind,i),*d=px(Edir,i),*q=Elam+(size_t)i*6;for(int j=0;j<3;j++){g[j]+=q[j];g[6+j]+=q[3+j];g[3+j]+=d[3+j];g[9+j]+=d[9+j];}}dilate(Eind);
 f=fopen(v[2],"wb");for(int a=0;a<2;a++){size_t n=(size_t)AW[a]*AH[a];float*o=malloc(n*KB);for(size_t i=0;i<n;i++){float*g=Eind[a]+i*KC,*q=o+i*KC;for(int j=0;j<6;j++)q[j]=g[j];float a_=g[0]*.3f+g[1]*.55f+g[2]*.15f,b_=g[3]*.3f+g[4]*.55f+g[5]*.15f;for(int j=0;j<3;j++){q[6+j]=g[6+j]/(a_+1e-6f);q[9+j]=g[9+j]/(b_+1e-6f);}}fwrite(o,KB,n,f);free(o);}fclose(f);
 // denoise kecil untuk lampu langsung sudah cukup halus (8 sampel + bilinear)
 return 0;}
