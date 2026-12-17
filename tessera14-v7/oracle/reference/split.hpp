// Combinatorial reduction on the public, unlabeled point sets.
#pragma once
#include <map>
#include <numeric>
struct Sample {Plane u,v;};
static Sample data_in[N];
struct Side {
    int size=0;
    array<int,Q> id{},phase{};
};
static Side leftset,rightset;
static vector<int> chosen;
void read_tests(){
    for(auto &s:data_in)for(Plane *p:{&s.u,&s.v}){
        int &x=(*p)[0],&y=(*p)[1];
        if(!(cin>>hex>>x>>y)||x<1||y<1||x>N||y>N||x==y)
            throw runtime_error("invalid plane");
        (*p)[2]=x^y;
    }
}
// A linear order-three permutation of words can keep every triple
// {x,y,x+y} setwise only if Lx belongs to {y,x+y}. Eliminate the free
// bit by taking the quotient by x, leaving D-1 affine binary equations.
struct Affine {
    using Eq=bitset<M+1>;
    array<Eq,M> row{};
    void enter(Eq a){
        for(int i=0;i<M;i++)if(a[i]){
            if(!row[i][i]){row[i]=a;return;}
            a^=row[i];
        }
        if(a[M])throw runtime_error("incompatible cycles");
    }
    void add(int x,int y){
        int p=__builtin_ctz(x);
        for(int j=0;j<D;j++)if(j!=p){
            Eq a;
            for(int t=x;t;t&=t-1){
                int i=__builtin_ctz(t);
                a[i*D+j]=1;
                a[i*D+p]=(x>>j)&1;
            }
            a[M]=((y>>j)^((x>>j)&(y>>p)))&1;
            enter(a);
        }
    }
    array<int,D> solve() const{
        Eq ans;
        ans[M]=true;
        int free=0;
        for(int b=M-1;b>=0;b--){
            if(row[b][b])ans[b]=(ans&row[b]).count()%2;
            else free++;
        }
        if(free!=1)throw runtime_error("cycle ambiguity");
        array<int,D> m{};
        for(int i=0;i<M;i++)m[i/D]|=int(ans[i])<<(i%D);
        return m;
    }
};
void orbits(Side &side,bool output){
    array<bool,Q> used{};
    for(auto &s:data_in)for(int x:output?s.v:s.u)used[x]=true;
    vector<int> missing;
    for(int x=1;x<Q;x++)if(!used[x])missing.push_back(x);
    cerr<<(output?"output":"input")<<" missing "<<missing.size();
    // Iteratively color the additive triples contained in the complement.
    array<int,Q> tag{};
    Affine sys;
    for(int iter=0;iter<6;iter++){
        map<vector<int>,vector<int>> groups;
        for(int x:missing){
            vector<int> key{tag[x]};
            for(int y:missing)if(y!=x&&!used[x^y])
                key.push_back(tag[y]*Q+tag[x^y]);
            sort(key.begin()+1,key.end());
            groups[key].push_back(x);
        }
        int i=0;
        for(const auto &kv:groups){
            ++i;
            for(int x:kv.second)tag[x]=i;
        }
        if(3*groups.size()==missing.size()){
            for(const auto &kv:groups){
                auto &g=kv.second;
                if(g.size()!=3 || (g[0]^g[1]^g[2]))throw runtime_error("not triples");
                for(int j=0;j<3;j++)sys.add(g[j],g[(j+1)%3]);
            }
            cerr<<", refinement steps "<<iter+1;
            break;
        }
    }
    auto m=sys.solve();
    auto L=[&](int x){
        int y=0;
        for(;x;x&=x-1)y^=m[__builtin_ctz(x)];
        return y;
    };
    side.id.fill(-1);
    for(int x=1;x<Q;x++){
        int y=L(x),z=L(y);
        if(!y||!z||x==y||(x^y^z)||used[x]!=used[y])throw runtime_error("bad cycle");
        if(!used[x] || side.id[x]!=-1)continue;
        int t=x;
        for(int j=0;j<3;j++,t=L(t)){
            side.id[t]=side.size;
            side.phase[t]=j;
        }
        side.size++;
    }
    cerr<<", observed orbits "<<side.size<<"\n";
}
// Match a binary label on the two sides, constant on each orbit.
// The parity equation is necessary. We then require exact counts.
void roles(){
    constexpr int Cap=2*(N/3);
    using Bits=bitset<Cap>;
    int n=leftset.size+rightset.size;
    vector<Bits> row(n);
    for(auto &s:data_in){
        Bits a;
        for(int x:s.u)a.flip(leftset.id[x]);
        for(int y:s.v)a.flip(leftset.size+rightset.id[y]);
        for(int i=0;i<n;i++)if(a[i]){
            if(!row[i][i]){row[i]=a;break;}
            a^=row[i];
        }
    }
    vector<Bits> ker;
    for(int f=0;f<n;f++)if(!row[f][f]){
        Bits v;v[f]=1;
        for(int i=n-1;i>=0;i--)if(row[i][i])v[i]=(row[i]&v).count()%2;
        ker.push_back(v);
    }
    cerr<<"binary nullity "<<ker.size()<<"\n";
    if(ker.size()>10)throw runtime_error("ambiguous roles");
    Bits v;
    for(int j=1;j<(1<<ker.size());j++){
        v^=ker[__builtin_ctz(j)];
        auto input=[&](int x){return bool(v[leftset.id[x]]);};
        auto output=[&](int x){return bool(v[leftset.size+rightset.id[x]]);};
        bool ok=true;vector<int> selected;
        for(int i=0;i<N;i++){
            auto &s=data_in[i];
            int a=0,b=0;
            for(int x:s.u)a+=input(x);
            for(int y:s.v)b+=output(y);
            if(a!=b){ok=false;break;}
            if(a==1||a==2)selected.push_back(i);
        }
        if(!ok || selected.empty())continue;
        chosen.swap(selected);
        for(int i:chosen){
            auto &s=data_in[i];
            if(input(s.u[0])==input(s.u[1]))swap(s.u[0],s.u[2]);
            else if(input(s.u[0])==input(s.u[2]))swap(s.u[0],s.u[1]);
            if(output(s.v[0])==output(s.v[1]))swap(s.v[0],s.v[2]);
            else if(output(s.v[0])==output(s.v[2]))swap(s.v[0],s.v[1]);
        }
        cerr<<"rows with a forced match "<<chosen.size()<<"\n";
        return;
    }
    throw runtime_error("no nontrivial roles");
}
