// Identify degree-30 cyclic quotients with a degree-at-most-3 rank defect.
// All rank comparisons in this prefilter use a prefix. Full checks follow in Python.
#include <array>
#include <vector>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <algorithm>
using namespace std;
constexpr int W=72;                 // first 4608 evaluation points
constexpr int B=8, M=4526;           // 1+30+435+4060
using Word=uint64_t;
using Vec=array<Word,W>;
Vec columns[12][15], R[M], L[256];

// Exclude factors of x^7+1 and x^31+1. Remaining roots have order 217,
// whose Frobenius orbits have size lcm(3,5)=15.
unsigned poly_gcd(unsigned a,unsigned b){
    while(b){
        while(a && __builtin_clz(a)<=__builtin_clz(b)) a^= b<<(__builtin_clz(b)-__builtin_clz(a));
        swap(a,b);
    }
    return a;
}
bool keep(int f){
    unsigned x=1;
    for(int j=0;j<217;j++){
        x<<=1;
        if(x&32768)x^=f;
    }
    return x==1 && poly_gcd((1u<<31)^1,f)==1 && poly_gcd(129,f)==1;
}
int reduce_word(const string& str,int f) {
    unsigned r=0;
    for(char c:str) {
        int x=c>='a'?c-'a'+10:c-'0';
        for(int k=3;k>=0;k--) {
            r=(r<<1)|((x>>k)&1);
            if(r&32768)r^=f;
        }
    }
    return r;
}
// Eliminate eight adjacent columns with a table of all XORs of pivot rows.
int rank_fast() {
    int rank=0;
    for(int j=0;j<64*W && rank<M;j+=B) {
        int w=j/64,off=j%64;
        auto mask=[&](const Vec& a){return int((a[w]>>off)&255);};
        int pivot[8]={},p=0;
        for(int i=rank;i<M && p<8;i++) {
            int m=mask(R[i]);
            for(int k=0;k<p;k++) {
                if(m & pivot[k]) {
                    for(int h=w;h<W;h++)R[i][h]^=R[rank+k][h];
                    m=mask(R[i]);
                }
            }
            if(!m)continue;
            pivot[p++]=m&-m;
            swap(R[rank+p-1],R[i]);
        }
        if(!p)continue;
        // The encountered pivot patterns span the byte for every remaining row.
        int idx[256]={};
        for(int b=0;b<p;b++) {
            auto& u=R[rank+b];
            for(int z=0;z<(1<<b);z++){
                int prev=idx[z];
                int cur=idx[z+(1<<b)]=prev^mask(u);
                for(int h=w;h<W;h++)L[cur][h]=L[prev][h]^u[h];
            }
        }
        rank+=p;
        for(int i=rank;i<M;i++) {
            int m=mask(R[i]);
            if(m)for(int h=w;h<W;h++)R[i][h]^=L[m][h];
        }
    }
    return rank;
}

int main(){
    vector<int> P;
    for(int f=32769;f<65536;f+=2) if(keep(f))P.push_back(f);
    if(P.size()!=12)return 3;
    for(int i=0;i<64*W;i++) {
        string q;
        if(!(cin>>q)||q.size()!=55)return 2;
        for(int r=0;r<12;r++){
            int m=reduce_word(q,P[r]);
            for(int k=0;k<15;k++)columns[r][k][i/64]|=Word((m>>k)&1)<<(i%64);
        }
    }
    int count=0;
    for(int i=0;i<12;i++)for(int j=0;j<i;j++) {
        R[0].fill(~0ULL); int d=1;
        for(int b:{i,j})for(auto& u:columns[b]) R[d++]=u;
        for(int a=1;a<=30;a++)for(int b=a+1;b<=30;b++) {
            int pair=d++;
            for(int h=0;h<W;h++)R[pair][h]=R[a][h]&R[b][h];
            for(int c=b+1;c<=30;c++) {
                for(int h=0;h<W;h++)R[d][h]=R[pair][h]&R[c][h];
                d++;
            }
        }
        if(d!=M)return 4;
        int rank=rank_fast();
        if(rank<M)cout<<P[i]<<" "<<P[j]<<" "<<rank<<endl;
        count++;
    }
    cerr<<"Quotients tested: "<<count<<endl;
}
