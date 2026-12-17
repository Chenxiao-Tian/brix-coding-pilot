// Dense GF(3) echelon form for bank-sum equations. Each trit is encoded
// by two disjoint bit planes, representing +1 and -1 respectively.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <memory>
#include <utility>
#include <vector>
namespace tri {
using Word=std::uint64_t;
constexpr int N=32766, W=(N+63)/64, Block=5, Combos=243;
struct alignas(64) Row {
    Word p[W],n[W];
    int get(int j) const{
        return int((p[j>>6]>>(j&63))&1)-int((n[j>>6]>>(j&63))&1);
    }
    void set(int j,int sign){
        (sign==1?p:n)[j>>6]|=Word(1)<<(j&63);
    }
    void negate(int w){
        for(int i=w;i<W;++i)std::swap(p[i],n[i]);
    }
};
// out may alias a, b, or neither.
inline void sum(Row &out,const Row &a,const Row &b,int sign,int w){
    const Word *bp=sign==1?b.p:b.n,*bn=sign==1?b.n:b.p;
    for(int i=w;i<W;++i){
        Word x=a.p[i],y=a.n[i],u=bp[i],v=bn[i];
        Word z=~(x|y),t=~(u|v);
        out.p[i]=(z&u)|(x&t)|(y&v);
        out.n[i]=(z&v)|(y&t)|(x&u);
    }
}
inline int dot(const Row &a,const Row &b,int w){
    int v=0;
    for(int i=w;i<W;i++){
        v+=__builtin_popcountll((a.p[i]&b.p[i])|(a.n[i]&b.n[i]));
        v-=__builtin_popcountll((a.p[i]&b.n[i])|(a.n[i]&b.p[i]));
    }
    return (v%3+3)%3;
}
struct System {
    std::vector<Row> rows;
    int n;
    explicit System(int m,int cols):rows(m),n(cols){assert(n<=N);}
    std::vector<Row> kernel(){
        std::vector<Row> table(Combos);
        std::vector<Row*> a;
        for(auto &r:rows)a.push_back(&r);
        int m=(int)a.size(),rank=0;
        std::vector<int> piv,free;
        // Build a reduced panel of at most five pivots in one machine word.
        for(int col=0;col<n;){
            int w=col>>6,stop=std::min({n,col+Block,64*(w+1)});
            int start=rank;
            for(int j=col;j<stop;j++){
                int found=-1;
                for(int i=rank;i<m;i++){
                    auto &x=*a[i];
                    for(int b=start;b<rank;b++){
                        int d=x.get(piv[b]);
                        if(d)sum(x,x,*a[b],-d,w);
                    }
                    int d=x.get(j);
                    if(d){if(d<0)x.negate(w);found=i;break;}
                }
                if(found<0){free.push_back(j);continue;}
                std::swap(a[rank],a[found]);
                for(int k=start;k<rank;k++){
                    int d=a[k]->get(j);
                    if(d)sum(*a[k],*a[k],*a[rank],-d,w);
                }
                piv.push_back(j); ++rank;
            }
            // table[index] is the negative combination needed to clear
            // every pivot in this panel, at the cost of one row addition.
            int count=1;
            for(int j=start;j<rank;j++){
                for(int k=0;k<count;++k){
                    sum(table[k+count],table[k],*a[j],-1,w);
                    sum(table[k+2*count],table[k],*a[j],1,w);
                }
                count*=3;
            }
            for(int i=rank;i<m;++i){
                auto &x=*a[i];
                int index=0;
                for(int k=rank-1;k>=start;k--){
                    int v=x.get(piv[k]);index=3*index+(v<0?2:v);
                }
                if(index)sum(x,x,table[index],1,w);
            }
            col=stop;
        }
        if(free.size()>32)throw std::runtime_error("unexpected ternary nullity");
        std::vector<Row> basis(free.size());
        for(size_t j=0;j<free.size();j++){
            auto &x=basis[j];
            x.set(free[j],1);
            for(int i=rank-1;i>=0;i--){
                int d=dot(*a[i],x,piv[i]>>6);
                if(d)x.set(piv[i],d==1?-1:1);
            }
        }
        return basis;
    }
};
}
