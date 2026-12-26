// Offline contact check against the assembled terrain. The maximum vertical
// difference between two planar faces over their XZ overlap must occur at a
// vertex of the overlap polygon. Clip the full polygon, not just sample the
// deck vertices. Deliberately ignores zero-area verticals and zero-area touch.
#include "seawall_surface.cc"
namespace {
struct Vtx{
    double x,y,z,u,v;
    Vtx operator-(const Vtx&b)const{return {x-b.x,y-b.y,z-b.z,u-b.u,v-b.v};}
    Vtx operator+(const Vtx&b)const{return {x+b.x,y+b.y,z+b.z,u+b.u,v+b.v};}
    Vtx operator*(double t)const{return {x*t,y*t,z*t,u*t,v*t};}
    double edge(int k)const{return k==0?u:k==1?v:1.-u-v;}
};
inline void inspect_pair(const double*w,const Patch&t,double*out){
    Vtx a[12],b[12];
    for(int j=0;j<3;j++){
        double x=w[j*3]-t.x,z=w[2+j*3]-t.z;
        a[j]={w[j*3],w[1+j*3],w[2+j*3],(x*t.ez-z*t.ex)*t.r,(z*t.dx-x*t.dz)*t.r};
    }
    int k=3;
    Vtx *src=a,*dst=b;
    for(int s=0;s<3;s++){
        int m=0;
        auto last=src[k-1]; double prev=last.edge(s);
        for(int j=0;j<k;j++){
            const auto curr=src[j];
            double v=curr.edge(s);
            if ((v<0)!=(prev<0))dst[m++]=last+(curr-last)*(prev/(prev-v));
            if(v>=0.)dst[m++]=curr;
            last=curr;prev=v;
        }
        if(m<3)return;
        swap(src,dst);k=m;
    }
    double area=0.;
    for(int j=1;j+1<k;j++){
        auto p=src[j]-src[0], q=src[j+1]-src[0];
        area+=p.x*q.z-p.z*q.x;
    }
    if(abs(area)<1.e-9)return;
    for(int j=0;j<k;j++){
        const auto&p=src[j];
        double err=t.y+t.dy*p.u+t.ey*p.v-p.y;
        if(err>out[0]){
            out[0]=err;out[1]=p.x;out[2]=p.y;out[3]=p.z;out[4]=t.id;
        }
    }
}
}
extern "C" void inspect_contact(Field*f,int n,const double*q,double*out){
    for(int i=0;i<n;i++,q+=9,out+=5){
        out[0]=-99.;
        int x0=ix(min({q[0],q[3],q[6]})),x1=ix(max({q[0],q[3],q[6]}));
        int z0=iz(min({q[2],q[5],q[8]})),z1=iz(max({q[2],q[5],q[8]}));
        for(int z=z0;z<=z1;z++)for(int x=x0;x<=x1;x++)
            for(auto j:f->buckets[z*M+x])inspect_pair(q,f->tri[j[0]],out);
    }
}
