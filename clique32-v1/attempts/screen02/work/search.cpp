#include <bits/stdc++.h>
#include <thread>
using namespace std;
static const int N=16384,W=N/64;
using U=uint64_t;
alignas(64) U A[N][W];
mutex bestMutex; int globalBest=0;
chrono::steady_clock::time_point beginTime;
int elapsed(){return chrono::duration_cast<chrono::seconds>(chrono::steady_clock::now()-beginTime).count();}
struct RNG { U x; RNG(U seed):x(seed){} U next(){x^=x<<13;x^=x>>7;x^=x<<17;return x;} int operator()(int n){return next()%n;} double real(){return (next()>>11)*0x1.0p-53;} };
void save(vector<int> c,int id, long long steps){
 lock_guard<mutex> l(bestMutex); if((int)c.size()<=globalBest)return;
 for(int i=0;i<(int)c.size();i++)for(int j=0;j<i;j++)if(!(A[c[i]][c[j]>>6]>>(c[j]&63)&1)){cerr<<"INVALID"<<endl;abort();}
 globalBest=c.size(); sort(c.begin(),c.end()); ofstream f("/work/answer.json");f<<"{\"vertices\":[";for(int i=0;i<(int)c.size();i++)f<<(i?",":"")<<c[i];f<<"],\"index_base\":0}\n";
 ofstream log("/work/best.log",ios::app); log<<"time="<<elapsed()<<" id="<<id<<" step="<<steps<<" size="<<c.size()<<" vertices="; for(auto v:c)log<<v<<",";log<<endl;
 cout<<"BEST "<<c.size()<<" time="<<elapsed()<<" id="<<id<<" step="<<steps<<" :";for(auto v:c)cout<<" "<<v;cout<<endl;
}
struct Solver {
 RNG r; int id; vector<int>C; alignas(64) U b[6][W]; alignas(64) U in[W];
 vector<int> pen; vector<long long> taboo; long long steps=0; int best=0;long long adds=0,swaps=0,restarts=0;int method;
 Solver(int id_,U seed,int m):r(seed),id(id_),pen(N),taboo(N),method(m){memset(b,0,sizeof(b));memset(in,0,sizeof(in));}
 inline void add(int v){ C.push_back(v);in[v>>6]|=1ULL<<(v&63); for(int j=0;j<W;j++){U carry=~A[v][j];for(int p=0;p<6;p++){U nc=b[p][j]&carry;b[p][j]^=carry;carry=nc;}} adds++;}
 inline void del(int ix){int v=C[ix];C[ix]=C.back();C.pop_back();in[v>>6]^=1ULL<<(v&63);for(int j=0;j<W;j++){U carry=~A[v][j];for(int p=0;p<6;p++){U nc=~b[p][j]&carry;b[p][j]^=carry;carry=nc;}}}
 int choose(int conf,bool penalty){int pick=-1,count=0,minp=INT_MAX;for(int j=0;j<W;j++){U high=b[1][j]|b[2][j]|b[3][j]|b[4][j]|b[5][j];U x=(conf?b[0][j]:~b[0][j])&~high&~in[j];while(x){int v=j*64+__builtin_ctzll(x);x&=x-1;if(taboo[v]>steps)continue;int p=penalty?pen[v]:0;if(p<minp){minp=p;count=1;pick=v;}else if(p==minp){if(r(++count)==0)pick=v;}}}return pick;}
 void clear(){C.clear();memset(b,0,sizeof(b));memset(in,0,sizeof(in));}
 void run(int seconds){int stagn=0; long long nextStatus=10000000; int penDelay=method==0?20:(method==1?5:50);int penaltyCounter=0;int lastPenSize=0;vector<int>lastSet; long long hist[64]={0};
  while(elapsed()<seconds && globalBest<32){steps++;hist[C.size()]++;int v=choose(0,true);if(v>=0){add(v);stagn=0;if((int)C.size()>best){best=C.size();save(C,id,steps);} }
  else { v=choose(1,true); if(v>=0 && stagn < (method==1?100:500)){int bad=-1;for(int k=0;k<(int)C.size();k++)if(!(A[v][C[k]>>6]>>(C[k]&63)&1)){bad=k;break;}if(bad<0)abort();int old=C[bad];del(bad);taboo[old]=steps+5+r(15);add(v);swaps++;stagn++;}
  else {for(int z:C)pen[z]++;penaltyCounter++;if(penaltyCounter%penDelay==0)for(int &p:pen)if(p)p--;stagn=0;restarts++;
   if(method==0){int keep=C.empty()?r(N):C[r(C.size())];clear();add(keep);}
   else if(method==1 || method==3){int rem=method==3?1:2+r(4);while(rem--&&C.size()){int ix=r(C.size());taboo[C[ix]]=steps+5+r(15);del(ix);}}
   else {int keep=(int)C.size()/2;while((int)C.size()>keep)del(r(C.size()));}
  }}
  if(steps>=nextStatus){cout<<"STATUS t="<<elapsed()<<" id="<<id<<" steps="<<steps<<" best="<<best<<" C="<<C.size()<<" swaps="<<swaps<<" restarts="<<restarts<<endl;nextStatus+=10000000;}
 }
 cout<<"DONE id="<<id<<" steps="<<steps<<" best="<<best<<" swaps="<<swaps<<" restarts="<<restarts<<endl;for(int j=0;j<64;j++)if(hist[j])cout<<j<<char(58)<<hist[j]<<char(32);cout<<endl;
 }
};
int main(int argc,char**argv){beginTime=chrono::steady_clock::now();ifstream f("/task/graph.bin",ios::binary);f.read((char*)A,sizeof(A));if(!f){cerr<<"read error";return 2;}int secs=argc>1?atoi(argv[1]):600;int threads=argc>2?atoi(argv[2]):2;U seed=argc>3?strtoull(argv[3],0,10):123456789ULL;int mode=argc>4?atoi(argv[4]):0;
 {ifstream old("/work/answer.json");string s((istreambuf_iterator<char>(old)),{});if(s.size()){auto p=s.find("[");auto e=s.find("]");if(p!=string::npos&&e!=string::npos)globalBest=count(s.begin()+p,s.begin()+e,char(44))+1;}}
 vector<thread> ts;for(int i=0;i<threads;i++)ts.emplace_back([=](){Solver sol(i,seed+0x9e3779b97f4a7c15ULL*(i+1),mode<0?i%3:mode);sol.run(secs);});for(auto&t:ts)t.join();}
