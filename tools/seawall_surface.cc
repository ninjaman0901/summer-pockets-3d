// Offline exact projection against the assembled, indexed Godot terrain.
// 4 m coarse bins; only project triangles referenced by each GLB index buffer.
// No compiled code in the exported game. See tools/seawall_surface.py.
#include <cmath>
#include <algorithm>
#include <vector>
#include <array>
using namespace std;
constexpr int M=256,H=212;
struct Patch { double x,y,z,dx,dy,dz,ex,ey,ez,r; int id; };
struct Field {
  vector<Patch> tri;
  vector<array<int,1>> buckets[M*H];
};
int ix(double x){return clamp((int)floor((x+824)*.25),0,M-1);}
int iz(double z){return clamp((int)floor((z+400)*.25),0,H-1);}
extern "C" Field* make_grid(){return new Field;}
extern "C" void dispose(Field*f){delete f;}
extern "C" void layer(Field*f,int id,int n,const float*a){
  for(int i=0;i<n;i++,a+=9){
    double dx=a[3]-a[0],dy=a[4]-a[1],dz=a[5]-a[2];
    double ex=a[6]-a[0],ey=a[7]-a[1],ez=a[8]-a[2];
    double det=dx*ez-dz*ex; if(fabs(det)<1.e-9)continue;
    int no=f->tri.size();
    f->tri.push_back({a[0],a[1],a[2],dx,dy,dz,ex,ey,ez,1/det,id});
    int x0=ix(min({a[0],a[3],a[6]})),x1=ix(max({a[0],a[3],a[6]}));
    int z0=iz(min({a[2],a[5],a[8]})),z1=iz(max({a[2],a[5],a[8]}));
    for(int k=z0;k<=z1;++k)for(int j=x0;j<=x1;++j)f->buckets[k*M+j].push_back({no});
  }
}
extern "C" void gather(Field*f,int n,double*p,double*out,int*ids){
 for(int i=0;i<n;++i){
   double x=*p++,z=*p++; double y=-99.; int id=0;
   for(auto j:f->buckets[iz(z)*M+ix(x)]){
     const auto&t=f->tri[j[0]]; double a=x-t.x,b=z-t.z;
     double u=(a*t.ez-b*t.ex)*t.r;
     if(u<-.000002||u>1.000002)continue;
     double v=(b*t.dx-a*t.dz)*t.r;
     if(v<-.000002||u+v>1.000002)continue;
     double h=t.y+u*t.dy+v*t.ey;
     if(h>y){y=h;id=t.id;}
   }
   *out++=y;*ids++=id;
 }
}
