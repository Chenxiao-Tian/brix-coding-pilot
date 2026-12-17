// g++ -std=c++17 -O3 -march=native solve.cpp -o solve
// ./solve < planes.txt > answer.txt
#include <array>
#include <bitset>
#include <cstdio>
#include <iostream>
#include <stdexcept>
#include <vector>
#include "labels.hpp"
using namespace std;
constexpr int D=14, Q=1<<D, N=Q-1, M=D*D;
using Plane=array<int,3>;
#include "split.hpp"

// A trit t on a point in orbit k has the form z_k + phase * step.
// The two steps are unknown, since the chosen cycle orientations may
// differ on the input and output sides.
vector<tri::Row> colors(){
    int n=leftset.size+rightset.size;
    tri::System s(N,n+2);
    for(int i=0;i<N;i++){
        int a=0,b=0;
        for(int x:data_in[i].u){
            s.rows[i].set(leftset.id[x],1);a+=leftset.phase[x];
        }
        for(int y:data_in[i].v){
            s.rows[i].set(leftset.size+rightset.id[y],-1);b+=rightset.phase[y];
        }
        if(a%3)s.rows[i].set(n,a%3==1?1:-1);
        if(b%3)s.rows[i].set(n+1,b%3==1?-1:1);
    }
    auto ker=s.kernel();
    cerr<<"ternary nullity "<<ker.size()<<"\n";
    return ker;
}

using Bits=bitset<M>;
struct System {
    Bits row[M]{};
    void insert(Bits a){
        for(int i=0;i<M;i++)if(a[i]){
            if(!row[i][i]){row[i]=a;return;}
            a^=row[i];
        }
    }
    vector<Bits> kernel() const{
        vector<Bits> v;
        for(int f=0;f<M;f++)if(!row[f][f]){
            Bits a;a.set(f);
            for(int i=M-1;i>=0;i--)if(row[i][i])a[i]=(a&row[i]).count()%2;
            v.push_back(a);
        }
        return v;
    }
};
void outer_xor(Bits &r,int z,int u){
    for(int l=z;l;l&=l-1)for(int h=u;h;h&=h-1)
        r.flip(__builtin_ctz(l)*D+__builtin_ctz(h));
}
using Map=array<int,D>;
using Space=array<Map,D>;
// The bilinear forms b(z,u) with b(Ax,y)=b(Ay,x) supply a second
// linear system in the D^2 unknown entries of A.
Space make_space(const System &s){
    auto laws=s.kernel();
    System maps;
    for(auto &b:laws)for(int i=0;i<D;i++)for(int j=0;j<i;j++){
        Bits r;
        for(int k=0;k<D;k++){
            r[i*D+k]=b[k*D+j];r[j*D+k]=b[k*D+i];
        }
        maps.insert(r);
    }
    auto base=maps.kernel();
    cerr<<"bilinear forms "<<laws.size()<<", map space "<<base.size()<<"\n";
    if(base.size()!=D)throw runtime_error("unexpected class dimension");
    Space v{};
    for(int k=0;k<D;k++)for(int i=0;i<D;i++)for(int j=0;j<D;j++)
        if(base[k][i*D+j])v[k][i]|=1<<j;
    return v;
}
// Try the small ternary kernel. A usable coloring has a
// different color on the two ordinary points of at least one triple.
// Reject if the shift determined by the marked points cannot work
// simultaneously on the two remaining points.
array<Space,3> discover(const vector<tri::Row> &basis){
    if(basis.size()>10)throw runtime_error("too many ternary colorings");
    int total=1;
    for(size_t j=0;j<basis.size();j++)total*=3;
    for(int code=1;code<total;code++){
        int digits=code;
        tri::Row v{};
        for(const auto &b:basis){
            int k=digits%3;digits/=3;
            if(k)tri::sum(v,v,b,k==1?1:-1,0);
        }
        int n=leftset.size+rightset.size;
        int pstep=v.get(n),qstep=v.get(n+1);
        if(!pstep || !qstep)continue;
        auto in=[&](int x){return (v.get(leftset.id[x])+leftset.phase[x]*pstep+6)%3;};
        auto out=[&](int y){return (v.get(leftset.size+rightset.id[y])+rightset.phase[y]*qstep+6)%3;};
        System s[3]; int used[3]={},rows[3]={};
        bool good=true;
        for(int i:chosen){
            auto [a,b,c]=data_in[i].u;
            auto [x,y,z]=data_in[i].v;
            int k=(out(x)-in(a)+3)%3;
            rows[k]++;
            int p=(in(b)+k)%3,q=(in(c)+k)%3;
            if(p!=out(y)%3)swap(y,z);
            if(p!=out(y)%3||q!=out(z)%3){good=false;break;}
            if(p==q)continue;
            Bits r;outer_xor(r,x,b);outer_xor(r,y,a);
            s[k].insert(r); ++used[k];
        }
        if(!good || *min_element(used,used+3)<M-D)continue;
        bool valid=true;
        for(auto &sys:s)if(sys.kernel().size()!=D)valid=false;
        if(!valid)continue;
        array<Space,3> result;
        for(int k=0;k<3;k++){
            cerr<<"class "<<k<<", rows "<<rows[k]<<", anchors "<<used[k]<<"\n";
            result[k]=make_space(s[k]);
        }
        return result;
    }
    throw runtime_error("no useful trit assignment");
}

int apply_map(const Map &a,int x){
    int z=0;for(;x;x&=x-1)z^=a[__builtin_ctz(x)];return z;
}
struct Inverse {
    int pivot[D]{},mate[D]{};
    Inverse(const Space &s,int u){
        for(int i=0;i<D;i++){
            int z=apply_map(s[i],u),m=1<<i;
            while(z){
                int j=__builtin_ctz(z);
                if(!pivot[j]){pivot[j]=z;mate[j]=m;break;}
                z^=pivot[j];m^=mate[j];
            }
            if(!z)throw runtime_error("non-bijective evaluation");
        }
    }
    int solve(int z) const{
        int coeff=0;
        while(z){
            int j=__builtin_ctz(z);z^=pivot[j];coeff^=mate[j];
        }
        return coeff;
    }
};
bool fits(const Sample &t,const Map &a){
    auto points=t.u, target=t.v;
    for(int &x:points)x=apply_map(a,x);
    sort(points.begin(),points.end());sort(target.begin(),target.end());
    return points==target;
}
void complete(const array<Space,3> &spaces){
    int unique=0;
    for(auto &t:data_in){
        vector<Map> good;
        for(auto &s:spaces){
            Inverse inv(s,t.u[0]);
            for(int z:t.v){
                Map a{};
                for(int m=inv.solve(z);m;m&=m-1){
                    const auto &add=s[__builtin_ctz(m)];
                    for(int b=0;b<D;b++)a[b]^=add[b];
                }
                if(fits(t,a))good.push_back(a);
            }
        }
        if(good.size()!=1)throw runtime_error("extension not unique in the three spaces");
        ++unique;
        for(int j=0;j<D;j++)printf("%04x%c",good[0][j],j+1==D?'\n':' ');
    }
    cerr<<"unique row extensions in union of spaces "<<unique<<"/"<<N<<"\n";
}
int main(){
    read_tests();
    orbits(leftset,false); orbits(rightset,true);
    roles();
    complete(discover(colors()));
}
