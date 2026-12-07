#define main oldMain
#include "search.cpp"
#undef main
atomic<int> anchor(0); atomic<long long> totalRuns(0);
struct Greedy {
 RNG rng;int id,variant,best=0;long long count=0;long long hist[64]={0};
 Greedy(int i,U s,int v):rng(s),id(i),variant(v){}
 vector<int> extend(vector<int> C){alignas(64)U mask[W];for(int j=0;j<W;j++){U x=~0ULL;for(int v:C)x&=A[v][j];mask[j]=x;}
  vector<int>P;P.reserve(N);for(int j=0;j<W;j++){U x=mask[j];while(x){int v=j*64+__builtin_ctzll(x);x&=x-1;P.push_back(v);}}
  while(P.size()){
   int maxd=-1,pick=-1,ntie=0;
   if(P.size()>800){for(int v:P){int d=0;for(int j=0;j<W;j++)d+=__builtin_popcountll(A[v][j]&mask[j]);if(d>maxd){maxd=d;pick=v;ntie=1;}else if(d==maxd&&rng(++ntie)==0)pick=v;}}
   else {for(int v:P){int d=0;for(int z:P)d+=(A[v][z>>6]>>(z&63)&1);if(d>maxd){maxd=d;pick=v;ntie=1;}else if(d==maxd&&rng(++ntie)==0)pick=v;}}
   C.push_back(pick);int t=0;for(int v:P)if(A[pick][v>>6]>>(v&63)&1)P[t++]=v;P.resize(t);for(int j=0;j<W;j++)mask[j]&=A[pick][j];
  }
  hist[C.size()]++;count++;totalRuns++;if((int)C.size()>best){best=C.size();save(C,id,count);}return C;
 }
 void run(int secs){long long next=1000;
  while(elapsed()<secs && globalBest<32){vector<int>C;if(variant==0){int a=anchor.fetch_add(1);if(a>=N)break;C.push_back(a);}else if(variant==1){int a=rng(N),v;do{v=rng(N);}while(!(A[a][v>>6]>>(v&63)&1));C={a,v};}else if(variant==2){int a=rng(N),v,z;do{v=rng(N);}while(!(A[a][v>>6]>>(v&63)&1));do{z=rng(N);}while(!(A[a][z>>6]>>(z&63)&1)||!(A[v][z>>6]>>(z&63)&1));C={a,v,z};}else {C={rng(N)};}
  C=extend(C);
  if(count>=next){cout<<"GREEDY t="<<elapsed()<<" id="<<id<<" mode="<<variant<<" runs="<<count<<" best="<<best<<endl;next+=1000;}
  }
  lock_guard<mutex> l(bestMutex);cout<<"GREEDY DONE id="<<id<<" mode="<<variant<<" runs="<<count<<" best="<<best<<" hist ";for(int j=0;j<64;j++)if(hist[j])cout<<j<<char(58)<<hist[j]<<char(32);cout<<endl;
 }
};
int main(int argc,char**argv){beginTime=chrono::steady_clock::now();ifstream f("/task/graph.bin",ios::binary);f.read((char*)A,sizeof(A));if(!f)return 2;int secs=argc>1?atoi(argv[1]):600;int mode=argc>2?atoi(argv[2]):0;U seed=argc>3?strtoull(argv[3],0,10):84298723;
 {ifstream old("/work/answer.json");string s((istreambuf_iterator<char>(old)),{});if(s.size()){auto p=s.find("[");auto e=s.find("]");if(p!=string::npos&&e!=string::npos)globalBest=count(s.begin()+p,s.begin()+e,char(44))+1;}}
 vector<thread> ts;for(int i=0;i<2;i++)ts.emplace_back([=](){Greedy s(i,seed+i*0x9e3779b97f4a7c15ULL,mode);s.run(secs);});for(auto&t:ts)t.join();return 0;}
