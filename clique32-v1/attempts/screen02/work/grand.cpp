#define main oldMain
#include "search.cpp"
#undef main
struct SmallClique {
 vector<int>V;vector<U>adj;U result=0;int best=0;long long nodes=0;long long limit=30000;
 SmallClique(vector<int>v):V(v),adj(v.size()){for(int i=0;i<(int)V.size();i++)for(int j=0;j<(int)V.size();j++)if(A[V[i]][V[j]>>6]>>(V[j]&63)&1)adj[i]|=1ULL<<j;}
 void dfs(U P,U C,int sz){if(++nodes>limit)return;if(!P){if(sz>best){best=sz;result=C;}return;}int ord[64],cols[64],m=0,col=0;U remain=P;while(remain){col++;U avail=remain;while(avail){int v=__builtin_ctzll(avail);U bit=1ULL<<v;ord[m]=v;cols[m++]=col;remain^=bit;avail&=~bit;avail&=~adj[v];}}
  for(int i=m-1;i>=0;i--){if(sz+cols[i]<=best)return;int v=ord[i];U bit=1ULL<<v;dfs(P&adj[v],C|bit,sz+1);P&=~bit;}
 }
 vector<int>solve(){dfs(V.size()==64?~0ULL:((1ULL<<V.size())-1),0,0);vector<int>r;for(int i=0;i<(int)V.size();i++)if(result>>i&1)r.push_back(V[i]);return r;}
};

U hashVertex(int v){U z=U(v)+0x9e3779b97f4a7c15ULL;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
void enhanceOnce(vector<int>C,int id,long long step){static thread_local vector<U> seen(1<<18);U h=0;for(int v:C)h^=hashVertex(v);int slot=h&(seen.size()-1);if(seen[slot]==h)return;seen[slot]=h;
 for(int iter=0;iter<5 && C.size()<32;iter++){alignas(64)U bits[6][W]={},inside[W]={};for(int v:C){inside[v>>6]|=1ULL<<(v&63);for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=bits[p][j]&x;bits[p][j]^=x;x=nx;}}}
 vector<int>V=C;for(int conf=0;conf<=3&&V.size()<64;conf++)for(int j=0;j<W&&V.size()<64;j++){U x=~inside[j];for(int p=0;p<6;p++)x&=(conf>>p&1)?bits[p][j]:~bits[p][j];while(x&&V.size()<64){V.push_back(j*64+__builtin_ctzll(x));x&=x-1;}}
 if(V.size()==C.size())break;SmallClique exact(V);exact.best=C.size();exact.result=(1ULL<<C.size())-1;auto next=exact.solve();if(next.size()<=C.size())break;C=next;
 }save(C,id,step);
}
struct DenseState {
 vector<int>C;alignas(64)U b[6][W],in[W];int missing=0;
 DenseState(){memset(b,0,sizeof(b));memset(in,0,sizeof(in));}
 int conflicts(int v){int z=0;for(int p=0;p<6;p++)z|=((b[p][v>>6]>>(v&63))&1)<<p;return z;}
 void add(int v){missing+=conflicts(v);C.push_back(v);in[v>>6]|=1ULL<<(v&63);for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=b[p][j]&x;b[p][j]^=x;x=nx;}}}
 int del(int ix){int v=C[ix];missing-=conflicts(v)-1;C[ix]=C.back();C.pop_back();in[v>>6]^=1ULL<<(v&63);for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=~b[p][j]&x;b[p][j]^=x;x=nx;}}return v;}
 int sample(RNG&r,double*weights,int K){alignas(64)U high[4][W];for(int h=0;h<4;h++){U x3=(h&1)?0:~0ULL,x4=(h&2)?0:~0ULL;for(int j=0;j<W;j++)high[h][j]=~in[j]&(b[3][j]^x3)&(b[4][j]^x4)&~b[5][j];}
  int counts[32],minlev=-1;double total=0.,mass[32];for(int l=0;l<K;l++){U x0=(l&1)?0:~0ULL,x1=(l&2)?0:~0ULL,x2=(l&4)?0:~0ULL;int cnt=0;for(int j=0;j<W;j++)cnt+=__builtin_popcountll(high[l>>3][j]&(b[0][j]^x0)&(b[1][j]^x1)&(b[2][j]^x2));counts[l]=cnt;if(cnt&&minlev<0)minlev=l;mass[l]=minlev<0?0.:cnt*weights[l-minlev];total+=mass[l];}
  double pos=r.real()*total;int lev=0;for(;lev<K-1;lev++){if(pos<mass[lev])break;pos-=mass[lev];}if(counts[lev]==0){for(lev=K-1;counts[lev]==0;lev--);}
  int rank=r(counts[lev]);U x0=(lev&1)?0:~0ULL,x1=(lev&2)?0:~0ULL,x2=(lev&4)?0:~0ULL;for(int j=0;j<W;j++){U x=high[lev>>3][j]&(b[0][j]^x0)&(b[1][j]^x1)&(b[2][j]^x2);int cnt=__builtin_popcountll(x);if(rank>=cnt){rank-=cnt;continue;}while(rank--)x&=x-1;return j*64+__builtin_ctzll(x);}abort();
 }
};
struct GrandState: DenseState {
 alignas(64)U high[8][W];int counts[64];
 void histogram(){for(int h=0;h<8;h++){U x3=(h&1)?0:~0ULL,x4=(h&2)?0:~0ULL,x5=(h&4)?0:~0ULL;for(int j=0;j<W;j++)high[h][j]=~in[j]&(b[3][j]^x3)&(b[4][j]^x4)&(b[5][j]^x5);}
 for(int lev=0;lev<=(int)C.size();lev++){U x0=(lev&1)?0:~0ULL,x1=(lev&2)?0:~0ULL,x2=(lev&4)?0:~0ULL;int cnt=0;for(int j=0;j<W;j++)cnt+=__builtin_popcountll(high[lev>>3][j]&(b[0][j]^x0)&(b[1][j]^x1)&(b[2][j]^x2));counts[lev]=cnt;}}
 int pickLevel(RNG&r,int lev){int rank=r(counts[lev]);U x0=(lev&1)?0:~0ULL,x1=(lev&2)?0:~0ULL,x2=(lev&4)?0:~0ULL;for(int j=0;j<W;j++){U x=high[lev>>3][j]&(b[0][j]^x0)&(b[1][j]^x1)&(b[2][j]^x2);int cnt=__builtin_popcountll(x);if(rank>=cnt){rank-=cnt;continue;}while(rank--)x&=x-1;return j*64+__builtin_ctzll(x);}abort();}
 vector<int>greedy(){vector<int>V=C,miss;for(int v:V)miss.push_back(conflicts(v)-1);while(V.size()){int mx=0,ix=-1;for(int i=0;i<(int)V.size();i++)if(miss[i]>mx){mx=miss[i];ix=i;}if(ix<0)break;int old=V[ix];V[ix]=V.back();V.pop_back();miss[ix]=miss.back();miss.pop_back();for(int i=0;i<(int)V.size();i++)if(!(A[old][V[i]>>6]>>(V[i]&63)&1))miss[i]--; }return V;}
};
struct Grand {
 static const int R=12;unique_ptr<GrandState>s[R];RNG rng;int id;double mu,beta[R],pa[R][64],pd[R][64],bestE=1e100;long long ev=0,rounds=0,swaps=0;int bestClique=0;
 Grand(int id_,double m,U seed):rng(seed),id(id_),mu(m){for(int a=0;a<R;a++){s[a]=make_unique<GrandState>();beta[a]=.4+.2*a;for(int z=0;z<64;z++){pa[a][z]=min(1.,exp(-beta[a]*(z-mu)));pd[a][z]=min(1.,exp(-beta[a]*(mu-z)));}}}
 double energy(GrandState&v){return v.missing-mu*v.C.size();}
 void record(GrandState&v){double e=energy(v);if(e<bestE-1e-7){bestE=e;vector<int>c=SmallClique(v.C).solve();if((int)c.size()>bestClique){bestClique=c.size();save(c,id,ev);}if(c.size()>=20)enhanceOnce(c,id,ev);ofstream f("/work/grand_best_"+to_string(id)+".json");f<<"{\"mu\":"<<mu<<",\"energy\":"<<e<<",\"size\":"<<v.C.size()<<",\"missing_edges\":"<<v.missing<<",\"vertices\":[";for(int i=0;i<(int)v.C.size();i++)f<<(i?",":"")<<v.C[i];f<<"]}\n";if(e<-50){lock_guard<mutex>l(bestMutex);cout<<"GRAND BEST t="<<elapsed()<<" id="<<id<<" mu="<<mu<<" energy="<<e<<" n="<<v.C.size()<<" missing="<<v.missing<<" clique="<<bestClique<<" events="<<ev<<endl;}}
 if(ev%128==0){auto c=v.greedy();if(c.size()>=20)enhanceOnce(c,id,ev);if((int)c.size()>bestClique){bestClique=c.size();save(c,id,ev);}}
 }
 void run(int secs){long long next=10000000;while(elapsed()<secs&&globalBest<32){rounds++;for(int a=0;a<R;a++){auto&v=*s[a];double t=0.;while(true){v.histogram();int n=v.C.size();double addr=0,delr=0,del[64];if(n<60)for(int z=0;z<=n;z++)addr+=v.counts[z]*pa[a][z];for(int j=0;j<n;j++){del[j]=pd[a][v.conflicts(v.C[j])-1];delr+=del[j];}double rate=addr+delr;t+=-log(max(rng.real(),1e-16))/rate;if(t>=.5)break;double x=rng.real()*rate;if(x<addr){int z=0;for(;z<n;z++){double mass=v.counts[z]*pa[a][z];if(x<mass)break;x-=mass;}if(v.counts[z]==0)abort();v.add(v.pickLevel(rng,z));}else{x-=addr;int j=0;for(;j<n-1;j++){if(x<del[j])break;x-=del[j];}v.del(j);}ev++;record(v);if(globalBest>=32)break;}if(globalBest>=32)break;}
 for(int a=rounds%2;a<R-1;a+=2){double x=(beta[a]-beta[a+1])*(energy(*s[a])-energy(*s[a+1]));if(x>=0||rng.real()<exp(x)){swap(s[a],s[a+1]);swaps++;}}
 if(ev>=next){lock_guard<mutex>l(bestMutex);cout<<"GRAND t="<<elapsed()<<" id="<<id<<" mu="<<mu<<" ev="<<ev<<" rounds="<<rounds<<" swaps="<<swaps<<" bestE="<<bestE<<" clique="<<bestClique<<" states=";for(int a=0;a<R;a++)cout<<s[a]->C.size()<<char(47)<<s[a]->missing<<char(44);cout<<endl;next+=10000000;}}
 lock_guard<mutex>l(bestMutex);cout<<"GRAND DONE id="<<id<<" mu="<<mu<<" events="<<ev<<" rounds="<<rounds<<" swaps="<<swaps<<" bestE="<<bestE<<" clique="<<bestClique<<endl;
 }
};
int main(int argc,char**argv){beginTime=chrono::steady_clock::now();ifstream f("/task/graph.bin",ios::binary);f.read((char*)A,sizeof(A));if(!f)return 2;int secs=argc>1?atoi(argv[1]):600;U seed=argc>2?strtoull(argv[2],0,10):7263514789;
 {ifstream old("/work/answer.json");string s((istreambuf_iterator<char>(old)),{});if(s.size()){auto p=s.find("[");auto e=s.find("]");if(p!=string::npos&&e!=string::npos)globalBest=count(s.begin()+p,s.begin()+e,char(44))+1;}}
 thread a([=](){Grand g(5,3.,seed);g.run(secs);}),b([=](){Grand g(6,6.,seed+0x9e3779b97f4a7c15ULL);g.run(secs);});a.join();b.join();return 0;}
