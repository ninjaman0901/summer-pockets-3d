// Numeric lookup for the village's cutout branches. Channels are local leaf
// value and coverage; no art or sampled colour is loaded. Build from project:
// c++ -O2 tools/leaf_ink.cpp -o /tmp/leaf_ink && /tmp/leaf_ink >assets/village/leaf_ink.dat
#include <cmath>
#include <algorithm>
#include <random>
#include <cstdio>
#include <vector>
using namespace std;
constexpr int N=384, W=2*N;
constexpr float TAU=6.2831853f;
static unsigned char table[W][W][2];
static mt19937 gen(73419);
float R(){return float(gen()>>8)/16777216.f;}
float G(){return R()+R()+R()-1.5f;}
unsigned char unit(float f){return int(clamp(f,0.f,1.f)*255+.5f);}
int X,Y;
void stroke(float x,float y,float length,float half,float turn,float value,float crease){
  float c=cosf(turn),s=sinf(turn);
  float w=std::max(half,length);
  for (int j=max(6,int(y-w-1));j<=min(N-6,int(y+w+1));++j) {
    for (int i=max(6,int(x-w-1));i<=min(N-6,int(x+w+1));++i) {
      float a=((i-x)*c+(j-y)*s)/length;
      if (abs(a)>1.f)continue;
      float b=((j-y)*c-(i-x)*s)/half+crease*(a*a-.32f);
      float distance=(1.f-abs(b)-a*a)*half;
      if(distance<-.5f)continue;
      auto &px=table[Y+j][X+i];
      float light=value+crease*.26f*(b-.25f*abs(a))+.026f*a;
      float cov=clamp(distance+.5f,0.f,1.f);
      px[0]=unit(px[1]?light*cov+px[0]*(1.f-cov)/255.f:light);
      px[1]=std::max(unit(cov),px[1]);
    }
  }
}
void bough(float x, float y, float r,float glow,float tilt,int count){
  for(int k=0;k<count;++k){
    float a=TAU*R(),t=sqrtf(R());
    float f=x+t*r*cosf(a),g=y+t*r*.72f*sinf(a);
    float v=glow+.19f*G()-.18f*t*sinf(a);
    float rad=4.f+8.2f*R();
    float theta=tilt+1.28f*G()-(k%2==0?.31f:-.76f);
    stroke(f,g,rad,rad*(.22f+.29f*R()),theta,v,G()*.36f);
  }
}
void build(int q) {
  X=(q%2)*N;Y=(q/2)*N;
  float center=.50f*N;
  float phase=TAU*R();
  struct Swell {float x,y,t,r,v,a;};
  vector<Swell> p;
  for (int i=0;i<118;++i){
    float a=i*2.4f;
    float radius=.375f*N*sqrtf(R())*(1+.068f*sinf(3*a+phase)+.06f*G());
    float x=radius*cosf(a),y=radius*sinf(a);
    float r=N*(.052f+.072f*R());
    float base=.49f-.33f*y/(N*.42f)+.1f*x/(N*.42f)+.26f*G();
    p.push_back({center+x,center+y,radius+.4f*y,r,base,.65f*a+G()});
  }
  sort(p.begin(),p.end(),[](Swell a,Swell b){return a.t>b.t;});
  // The centre has a dense, blue-green penumbra. Peripheral marks extend
  // beyond the mass and feather to isolated leaflets when seen in profile.
  for(int i=0;i<48;++i){
    float a=2.4f*i,r=sqrtf(R())*N*.23f;
    stroke(center+cosf(a)*r,center+sinf(a)*r,N*.15f,N*.10f,a,.36f+.18f*G(),.10f);
  }
  for(auto t:p) {
    stroke(t.x,t.y,t.r*.82f,t.r*.62f,t.a,t.v-.12f,.09f);
    bough(t.x,t.y,t.r,t.v,t.a,42);
    for(int i=0;i<4;++i) {
      float a=TAU*R(),r=t.r*(.50f+.61f*R());
      float xx=t.x+cosf(a)*r,yy=t.y+sinf(a)*r*.72f;
      float v=t.v-.13f*sinf(a)+.09f*G();
      bough(xx,yy,t.r*.36f,v,a,8);
    }
  }
}
int main(){for(int i=0;i<4;++i)build(i);fwrite(table,1,sizeof(table),stdout);}
