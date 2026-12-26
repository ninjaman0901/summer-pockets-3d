// Check REAL live, visible 3D triangles, not tree labels or just the trunk
// centre. Near-model positions are used. Treat the entire alpha-test card as
// solid: thus even uncovered transparent corners are flagged conservatively.
// Input comes from tests/verify_forest_fit.gd via FOREST_SCAN=/.../capture.
//   c++ -O2 -std=c++17 tools/forest_scan.cc -o /.../forest_scan
//   /.../forest_scan /.../capture.mesh
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
struct V{
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float k)const{return {x*k,y*k,z*k};}
    float dot(V v)const{return x*v.x+y*v.y+z*v.z;}
    float mag()const{return dot(*this);}
};
struct Pose{V x,y,z,o; V operator()(V q)const{return o+x*q.x+y*q.y+z*q.z;}};
struct Probe{V p;float offset;};
struct Tube{V p;float edge;int leg;int id;};
int cell(float v){return int(floorf((v+1024.f)*.5f));}
constexpr int ROW=1024;
vector<vector<Tube>> buckets(ROW*875);
vector<string> routes;
ifstream src;
template <class T> T one(){
    T a;src.read((char*)&a,sizeof(T));return a;
}
template <class T> vector<T> many(int n){
    vector<T> a(n);src.read((char*)a.data(),sizeof(T)*n);return a;
}
string name_(){
    int n=one<int>();if(n<0||n>4096)throw runtime_error("malformed length");
    string a(n,' ');if(n)src.read(a.data(),n);return a;
}
// Closest point on an actual triangle including edges.
float d2(V p,V a,V b,V c){
    auto ab=b-a,ac=c-a,ap=p-a;
    float d1=ab.dot(ap),d2=ac.dot(ap);
    if(d1<=0.f&&d2<=0.f)return ap.mag();
    V bp=p-b;
    float d3=ab.dot(bp),d4=ac.dot(bp);
    if(d3>=0&&d4<=d3)return bp.mag();
    float vc=d1*d4-d3*d2;
    if(vc<=0&&d1>=0&&d3<=0)return (ap-ab*(d1/max(1.e-12f,d1-d3))).mag();
    V cp=p-c;float d5=ab.dot(cp),d6=ac.dot(cp);
    if(d6>=0&&d5<=d6)return cp.mag();
    float vb=d5*d2-d1*d6;
    if(vb<=0&&d2>=0&&d6<=0)return (ap-ac*(d2/max(1.e-12f,d2-d6))).mag();
    float va=d3*d6-d5*d4;
    if(va<=0&&d4>=d3&&d5>=d6)return (bp-(c-b)*((d4-d3)/max(1.e-12f,(d4-d3)+(d5-d6)))).mag();
    return (ap-(ab*vb+ac*vc)*(1.f/max(1.e-12f,va+vb+vc))).mag();
}
constexpr float radius=.292f;
constexpr float heights[4]={.511f,.946f,1.356f,1.579f};
long long ntris=0,ninst=0;
int runs=0,nprobes=0;
string model;
int sub=0;
Pose transform_;
set<pair<int,int>> hits,body,center;
map<tuple<string,int,string>,int> count_;
struct Conflict{
    float d;Tube tube;V point;V origin;int level;
};
map<tuple<string,int,string>,Conflict> overlaps;
void detect(V a,V b,V c){
    float x0=min({a.x,b.x,c.x})-radius,z0=min({a.z,b.z,c.z})-radius;
    float x1=max({a.x,b.x,c.x})+radius,z1=max({a.z,b.z,c.z})+radius;
    float y0=min({a.y,b.y,c.y})-radius,y1=max({a.y,b.y,c.y})+radius;
    for(int u=cell(x0);u<=cell(x1);u++)for(int v=cell(z0);v<=cell(z1);v++){
        auto &cell=buckets.at(v*ROW+u);
        for(auto &t:cell){
            if(t.p.y+heights[3]<y0||t.p.y+heights[0]>y1||t.p.x<x0||t.p.x>x1||t.p.z<z0||t.p.z>z1)continue;
            for(int k=3;k>=0;k--){
                V p=t.p;p.y+=heights[k];
                if(p.y>y1||p.y<y0)continue;
                float d=d2(p,a,b,c);
                if(d>=radius*radius)continue;
                auto key=make_tuple(model,sub,routes[t.leg]);
                count_[key]++;
                if(!overlaps.count(key)||overlaps[key].level<k||(overlaps[key].level==k&&overlaps[key].d>d)){
                    overlaps[key]={d,t,(a+b+c)*(1.f/3.f),transform_.o,k};
                }
                if(k==3)hits.emplace(t.leg,t.id);
                if(t.edge==0)center.emplace(t.leg,t.id);
                body.emplace(t.leg,t.id);
                break;
            }
        }
    }
}
int main(int argc,char **argv){
    if(argc!=2)return 2;
    src.exceptions(ios::failbit|ios::badbit);src.open(argv[1],ios::binary);
    for(;;){
        auto key=name_();if(key.empty())break;
        int n=one<int>();
        auto track=many<Probe>(n);
        for(auto &q:track){
            auto &bin=buckets.at(cell(q.p.x)+cell(q.p.z)*ROW);
            bin.push_back({q.p,q.offset,(int)routes.size(),nprobes++});
        }
        routes.push_back(key);
    }
    for(;;){
        model=name_();if(model.empty())break;
        int n=one<int>(),nt=one<int>(),m=one<int>();
        auto pts=many<V>(n);
        auto idx=many<int>(nt);
        auto poses=many<Pose>(m);
        vector<V> g(n);
        runs++;ninst+=m;ntris+=(nt/3)*m;
        for(sub=0;sub<m;sub++){
            transform_=poses[sub];
            for(int j=0;j<n;j++)g[j]=transform_(pts[j]);
            for(int i=0;i<nt;i+=3)detect(g[idx[i]],g[idx[i+1]],g[idx[i+2]]);
        }
    }
    cout<<fixed<<setprecision(3);
    for(auto &[k,hit]:overlaps){
        auto [name,id,route]=k;
        V p=hit.tube.p,a=hit.point,o=hit.origin;
        cout<<"CROSS\t"<<name<<'\t'<<id<<'\t'<<route<<'\t'<<hit.tube.edge<<'\t'<<hit.level<<'\t'
            <<p.x<<'\t'<<p.y<<'\t'<<p.z<<'\t'<<a.x<<'\t'<<a.y<<'\t'<<a.z<<'\t'
            <<o.x<<'\t'<<o.y<<'\t'<<o.z<<'\t'<<sqrt(hit.d)<<'\t'<<count_[k]<<'\n';
    }
    cout<<"TRIANGLE_AUDIT routes="<<routes.size()<<" tracks="<<nprobes<<" batches="<<runs<<" instances="<<ninst<<" triangles="<<ntris
        <<" body_hits="<<body.size()<<" center_hits="<<center.size()<<" eye_hits="<<hits.size()<<" mesh_route_pairs="<<overlaps.size()<<'\n';
    return body.empty()?0:1;
}
