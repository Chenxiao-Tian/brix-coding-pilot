#define main oldMain
#include "search.cpp"
#undef main
struct SmallClique {
 vector<int>V;vector<U>adj;U result=0;int best=0;
 SmallClique(vector<int>v):V(v),adj(v.size()){for(int i=0;i<(int)V.size();i++)for(int j=0;j<(int)V.size();j++)if(A[V[i]][V[j]>>6]>>(V[j]&63)&1)adj[i]|=1ULL<<j;}
 void dfs(U P,U C,int sz){if(!P){if(sz>best){best=sz;result=C;}return;}int ord[64],cols[64],m=0,col=0;U remain=P;while(remain){col++;U avail=remain;while(avail){int v=__builtin_ctzll(avail);U bit=1ULL<<v;ord[m]=v;cols[m++]=col;remain^=bit;avail&=~bit;avail&=~adj[v];}}
  for(int i=m-1;i>=0;i--){if(sz+cols[i]<=best)return;int v=ord[i];U bit=1ULL<<v;dfs(P&adj[v],C|bit,sz+1);P&=~bit;}
 }
 vector<int>solve(){dfs(V.size()==64?~0ULL:((1ULL<<V.size())-1),0,0);vector<int>r;for(int i=0;i<(int)V.size();i++)if(result>>i&1)r.push_back(V[i]);return r;}
};
struct DenseState {
 vector<int>C;alignas(64)U b[6][W],in[W];int missing=0;
 DenseState(){memset(b,0,sizeof(b));memset(in,0,sizeof(in));}
 int conflicts(int v){int z=0;for(int p=0;p<6;p++)z|=((b[p][v>>6]>>(v&63))&1)<<p;return z;}
 void add(int v){missing+=conflicts(v);C.push_back(v);in[v>>6]|=1ULL<<(v&63);for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=b[p][j]&x;b[p][j]^=x;x=nx;}}}
 int del(int ix){int v=C[ix];missing-=conflicts(v)-1;C[ix]=C.back();C.pop_back();in[v>>6]^=1ULL<<(v&63);for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=~b[p][j]&x;b[p][j]^=x;x=nx;}}return v;}
 int sample(RNG&r,double*weights,int K){alignas(64)U high[8][W];for(int h=0;h<8;h++){U x3=(h&1)?0:~0ULL,x4=(h&2)?0:~0ULL,x5=(h&4)?0:~0ULL;for(int j=0;j<W;j++)high[h][j]=~in[j]&(b[3][j]^x3)&(b[4][j]^x4)&(b[5][j]^x5);}
  int counts[64],minlev=-1;double total=0.,mass[64];for(int l=0;l<K;l++){U x0=(l&1)?0:~0ULL,x1=(l&2)?0:~0ULL,x2=(l&4)?0:~0ULL;int cnt=0;for(int j=0;j<W;j++)cnt+=__builtin_popcountll(high[l>>3][j]&(b[0][j]^x0)&(b[1][j]^x1)&(b[2][j]^x2));counts[l]=cnt;if(cnt&&minlev<0)minlev=l;mass[l]=minlev<0?0.:cnt*weights[l-minlev];total+=mass[l];}
  double pos=r.real()*total;int lev=0;for(;lev<K-1;lev++){if(pos<mass[lev])break;pos-=mass[lev];}if(counts[lev]==0){for(lev=K-1;counts[lev]==0;lev--);}
  int rank=r(counts[lev]);U x0=(lev&1)?0:~0ULL,x1=(lev&2)?0:~0ULL,x2=(lev&4)?0:~0ULL;for(int j=0;j<W;j++){U x=high[lev>>3][j]&(b[0][j]^x0)&(b[1][j]^x1)&(b[2][j]^x2);int cnt=__builtin_popcountll(x);if(rank>=cnt){rank-=cnt;continue;}while(rank--)x&=x-1;return j*64+__builtin_ctzll(x);}abort();
 }
};
struct Gibbs {
 static const int R=16;unique_ptr<DenseState>s[R];RNG rng;int id,K,bestMissing=10000;double beta[R],wt[R][64];long long steps=0,moves=0,rounds=0,exchanges=0;int maxClique=0;
 Gibbs(int id_,int k,U seed):rng(seed),id(id_),K(k){for(int a=0;a<R;a++){s[a]=make_unique<DenseState>();beta[a]=1.+.16*a;for(int l=0;l<64;l++)wt[a][l]=exp(-beta[a]*l);while((int)s[a]->C.size()<K){int v=rng(N);if(!(s[a]->in[v>>6]>>(v&63)&1))s[a]->add(v);}}}
 void record(DenseState&v){if(v.missing<bestMissing){bestMissing=v.missing;vector<int>c=SmallClique(v.C).solve();if((int)c.size()>maxClique){maxClique=c.size();save(c,id,steps);}ofstream f("/work/gibbs_dense_"+to_string(id)+".json");f<<"{\"size\":"<<K<<",\"missing_edges\":"<<bestMissing<<",\"vertices\":[";for(int i=0;i<K;i++)f<<(i?",":"")<<v.C[i];f<<"]}\n";if(bestMissing<80||steps%10000==0){lock_guard<mutex>l(bestMutex);cout<<"GIBBS BEST id="<<id<<" K="<<K<<" missing="<<bestMissing<<" clique="<<maxClique<<" t="<<elapsed()<<" steps="<<steps<<endl;}}}
 void run(int secs){long long next=10000000;while(elapsed()<secs&&globalBest<32){rounds++;for(int a=0;a<R;a++){for(int t=0;t<32;t++){DenseState&v=*s[a];int old=v.del(rng(K));int z=v.sample(rng,wt[a],K);v.add(z);steps++;moves+=z!=old;record(v);}}
  for(int a=rounds%2;a<R-1;a+=2){double x=(beta[a]-beta[a+1])*(s[a]->missing-s[a+1]->missing);if(x>=0||rng.real()<exp(x)){swap(s[a],s[a+1]);exchanges++;}}
  if(steps>=next){lock_guard<mutex>l(bestMutex);cout<<"GIBBS t="<<elapsed()<<" id="<<id<<" K="<<K<<" steps="<<steps<<" moves="<<moves<<" swaps="<<exchanges<<" best_missing="<<bestMissing<<" energies=";for(int a=0;a<R;a++)cout<<s[a]->missing<<char(44);cout<<endl;next+=10000000;}
 }
 lock_guard<mutex>l(bestMutex);cout<<"GIBBS DONE id="<<id<<" K="<<K<<" steps="<<steps<<" moves="<<moves<<" swaps="<<exchanges<<" best_missing="<<bestMissing<<" clique="<<maxClique<<endl;
 }
};
int main(int argc,char**argv){beginTime=chrono::steady_clock::now();ifstream f("/task/graph.bin",ios::binary);f.read((char*)A,sizeof(A));if(!f)return 2;int secs=argc>1?atoi(argv[1]):600;U seed=argc>2?strtoull(argv[2],0,10):836475012;
 {ifstream old("/work/answer.json");string s((istreambuf_iterator<char>(old)),{});if(s.size()){auto p=s.find("[");auto e=s.find("]");if(p!=string::npos&&e!=string::npos)globalBest=count(s.begin()+p,s.begin()+e,char(44))+1;}}
 thread a([=](){Gibbs s(7,36,seed);s.run(secs);}),b([=](){Gibbs s(8,40,seed+0x9e3779b97f4a7c15ULL);s.run(secs);});a.join();b.join();return 0;}
