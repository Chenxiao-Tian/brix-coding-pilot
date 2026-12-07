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
struct State {
 vector<int>C;alignas(64)U b[6][W],zero[W];int available;
 State(){memset(b,0,sizeof(b));for(int j=0;j<W;j++)zero[j]=~0ULL;available=N;}
 void add(int v){C.push_back(v);available=0;for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=b[p][j]&x;b[p][j]^=x;x=nx;}U z=~(b[0][j]|b[1][j]|b[2][j]|b[3][j]|b[4][j]|b[5][j]);zero[j]=z;available+=__builtin_popcountll(z);}}
 void del(int ix){int v=C[ix];C[ix]=C.back();C.pop_back();available=0;for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=~b[p][j]&x;b[p][j]^=x;x=nx;}U z=~(b[0][j]|b[1][j]|b[2][j]|b[3][j]|b[4][j]|b[5][j]);zero[j]=z;available+=__builtin_popcountll(z);}}
 int pick(RNG&r){int ix=r(available);for(int j=0;j<W;j++){int cnt=__builtin_popcountll(zero[j]);if(ix>=cnt){ix-=cnt;continue;}U x=zero[j];while(ix--)x&=x-1;return j*64+__builtin_ctzll(x);}abort();}
};
struct PT {
 static const int R=16;
 unique_ptr<State>s[R]; RNG rng;int id,best=0;double beta[R],pa[R][64],pd[R][64],energy[64];long long ev=0,rounds=0,swaps=0,hist[64]={0};
 PT(int i,U seed):rng(seed),id(i){double h=log(double(N-32)/32);for(int z=0;z<64;z++)energy[z]=h*z-log(2.0)*z*(z-1)/2;
  for(int a=0;a<R;a++){s[a]=make_unique<State>();beta[a]=0.45+0.04*a;for(int z=0;z<64;z++){pa[a][z]=min(1.,exp(-beta[a]*(h-z*log(2.))));pd[a][z]=min(1.,exp(beta[a]*(h-(z-1)*log(2.))));}}
 }
 void run(int secs){long long next=(ev/10000000+1)*10000000;while(elapsed()<secs&&globalBest<32){rounds++;
  for(int a=0;a<R;a++){State&v=*s[a];double t=0.;while(true){int n=v.C.size();double ar=v.available*pa[a][n],dr=n*pd[a][n],rate=ar+dr;t+=-log(max(rng.real(),1e-16))/rate;if(t>=0.5)break;if(rng.real()*rate<ar){v.add(v.pick(rng));}else{v.del(rng(n));}ev++;if(v.C.size()>=20)enhanceOnce(v.C,id,ev);if((int)v.C.size()>best){best=v.C.size();save(v.C,id,ev);}if(best>=32)break;}
  if(best>=32)break;
  }
  for(int a=rounds%2;a<R-1;a+=2){double x=(beta[a]-beta[a+1])*(energy[s[a]->C.size()]-energy[s[a+1]->C.size()]);if(x>=0||rng.real()<exp(x)){swap(s[a],s[a+1]);swaps++;}}
  hist[s[R-1]->C.size()]++;
  if(ev>=next){lock_guard<mutex>l(bestMutex);cout<<"PT t="<<elapsed()<<" id="<<id<<" events="<<ev<<" rounds="<<rounds<<" swaps="<<swaps<<" best="<<best<<" sizes=";for(int a=0;a<R;a++)cout<<s[a]->C.size()<<char(44);cout<<endl;next+=10000000;}
 }
 lock_guard<mutex>l(bestMutex);cout<<"PT CHECKPOINT id="<<id<<" events="<<ev<<" rounds="<<rounds<<" swaps="<<swaps<<" best="<<best<<" hist ";for(int j=0;j<64;j++)if(hist[j])cout<<j<<char(58)<<hist[j]<<char(32);cout<<endl;
 }
};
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
struct Gibbs {
 static const int R=16;unique_ptr<DenseState>s[R];RNG rng;int id,K,bestMissing=10000;double beta[R],wt[R][32];long long steps=0,moves=0,rounds=0,exchanges=0;int maxClique=0;
 Gibbs(int id_,int k,U seed):rng(seed),id(id_),K(k){for(int a=0;a<R;a++){s[a]=make_unique<DenseState>();beta[a]=1.+(K==22?.25:.16)*a;for(int l=0;l<32;l++)wt[a][l]=exp(-beta[a]*l);while((int)s[a]->C.size()<K){int v=rng(N);if(!(s[a]->in[v>>6]>>(v&63)&1))s[a]->add(v);}}}
 void record(DenseState&v){if(v.missing==0)enhanceOnce(v.C,id,steps);if(v.missing<bestMissing){bestMissing=v.missing;vector<int>c=SmallClique(v.C).solve();if(c.size()>=20)enhanceOnce(c,id,steps);if((int)c.size()>maxClique){maxClique=c.size();save(c,id,steps);}ofstream f("/work/gibbs_dense_"+to_string(id)+".json");f<<"{\"size\":"<<K<<",\"missing_edges\":"<<bestMissing<<",\"vertices\":[";for(int i=0;i<K;i++)f<<(i?",":"")<<v.C[i];f<<"]}\n";if(bestMissing<80||steps%10000==0){lock_guard<mutex>l(bestMutex);cout<<"GIBBS BEST id="<<id<<" K="<<K<<" missing="<<bestMissing<<" clique="<<maxClique<<" t="<<elapsed()<<" steps="<<steps<<endl;}}}
 void run(int secs){long long next=(steps/10000000+1)*10000000;while(elapsed()<secs&&globalBest<32){rounds++;for(int a=0;a<R;a++){for(int t=0;t<32;t++){DenseState&v=*s[a];int old=v.del(rng(K));int z=v.sample(rng,wt[a],K);v.add(z);steps++;moves+=z!=old;record(v);}}
  for(int a=rounds%2;a<R-1;a+=2){double x=(beta[a]-beta[a+1])*(s[a]->missing-s[a+1]->missing);if(x>=0||rng.real()<exp(x)){swap(s[a],s[a+1]);exchanges++;}}
  if(steps>=next){lock_guard<mutex>l(bestMutex);cout<<"GIBBS t="<<elapsed()<<" id="<<id<<" K="<<K<<" steps="<<steps<<" moves="<<moves<<" swaps="<<exchanges<<" best_missing="<<bestMissing<<" energies=";for(int a=0;a<R;a++)cout<<s[a]->missing<<char(44);cout<<endl;next+=10000000;}
 }
 lock_guard<mutex>l(bestMutex);cout<<"GIBBS CHECKPOINT id="<<id<<" K="<<K<<" steps="<<steps<<" moves="<<moves<<" swaps="<<exchanges<<" best_missing="<<bestMissing<<" clique="<<maxClique<<endl;
 }
};

int main(int argc,char**argv){beginTime=chrono::steady_clock::now();ifstream f("/task/graph.bin",ios::binary);f.read((char*)A,sizeof(A));if(!f)return 2;int secs=argc>1?atoi(argv[1]):1000;
 {ifstream old("/work/answer.json");string s((istreambuf_iterator<char>(old)),{});if(s.size()){auto p=s.find("[");auto e=s.find("]");if(p!=string::npos&&e!=string::npos)globalBest=count(s.begin()+p,s.begin()+e,char(44))+1;}}
 thread a([=](){PT pt(2,23165238974ULL);Gibbs g(3,32,2358963564ULL);while(elapsed()<secs&&globalBest<32){pt.run(min(secs,elapsed()+15));g.run(min(secs,elapsed()+15));}});
 thread b([=](){Gibbs g(4,22,129867235968ULL);g.run(secs);});a.join();b.join();return 0;}
