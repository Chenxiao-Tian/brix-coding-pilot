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
struct AugSolver: Solver {
 int threshold;long long calls=0,nodes=0,improved=0;vector<U>seen;U zhash[N];
 AugSolver(int i,U seed,int t):Solver(i,seed,3),threshold(t),seen(1<<18){for(int j=0;j<N;j++)zhash[j]=r.next();}
 void repair(){if((int)C.size()<threshold)return;U h=0;for(int v:C)h^=zhash[v];int ix=h&(seen.size()-1);if(seen[ix]==h)return;seen[ix]=h;vector<int>V=C;
  for(int conf=0;conf<=3;conf++){vector<int>more;for(int j=0;j<W;j++){U x=~in[j];for(int p=0;p<6;p++)x&=(conf>>p&1)?b[p][j]:~b[p][j];while(x){more.push_back(j*64+__builtin_ctzll(x));x&=x-1;}}
   for(int i=more.size()-1;i>0;i--)swap(more[i],more[r(i+1)]);
   for(int v:more){if(V.size()==64)break;V.push_back(v);}if(V.size()==64)break;
  }
  if(V.size()==C.size())return;
  SmallClique solver(V);solver.best=C.size();solver.result=(1ULL<<C.size())-1;auto sol=solver.solve();calls++;nodes+=solver.nodes;if(sol.size()>C.size()){improved++;clear();for(int v:sol)add(v);if((int)C.size()>best){best=C.size();save(C,id,steps);}}
 }
 void runAug(int secs){long long next=10000000;int stagn=0,penCounter=0;long long hist[64]={0};while(elapsed()<secs&&globalBest<32){steps++;hist[C.size()]++;int v=choose(0,true);if(v>=0){add(v);stagn=0;if((int)C.size()>best){best=C.size();save(C,id,steps);}repair();}
 else{v=choose(1,true);if(v>=0&&stagn<1000){int bad=-1;for(int k=0;k<(int)C.size();k++)if(!(A[v][C[k]>>6]>>(C[k]&63)&1)){bad=k;break;}if(bad<0)abort();int old=C[bad];del(bad);taboo[old]=steps+5+r(15);add(v);swaps++;stagn++;repair();}
 else{for(int z:C)pen[z]++;if(++penCounter%50==0)for(int&p:pen)if(p)p--;stagn=0;restarts++;if(C.size()){int ix=r(C.size());taboo[C[ix]]=steps+5+r(15);del(ix);}}}
 if(steps>=next){lock_guard<mutex>l(bestMutex);cout<<"AUG t="<<elapsed()<<" id="<<id<<" steps="<<steps<<" best="<<best<<" calls="<<calls<<" nodes="<<nodes<<" improved="<<improved<<endl;next+=10000000;}
 }
 lock_guard<mutex>l(bestMutex);cout<<"AUG DONE id="<<id<<" threshold="<<threshold<<" steps="<<steps<<" best="<<best<<" calls="<<calls<<" nodes="<<nodes<<" improved="<<improved<<" hist ";for(int j=0;j<64;j++)if(hist[j])cout<<j<<char(58)<<hist[j]<<char(32);cout<<endl;
 }
};
int main(int argc,char**argv){beginTime=chrono::steady_clock::now();ifstream f("/task/graph.bin",ios::binary);f.read((char*)A,sizeof(A));if(!f)return 2;int secs=argc>1?atoi(argv[1]):600;U seed=argc>2?strtoull(argv[2],0,10):91724635;
 {ifstream old("/work/answer.json");string s((istreambuf_iterator<char>(old)),{});if(s.size()){auto p=s.find("[");auto e=s.find("]");if(p!=string::npos&&e!=string::npos)globalBest=count(s.begin()+p,s.begin()+e,char(44))+1;}}
 thread a([=](){AugSolver s(0,seed,19);s.runAug(secs);}),b([=](){AugSolver s(1,seed+0x9e3779b97f4a7c15ULL,18);s.runAug(secs);});a.join();b.join();return 0;}
