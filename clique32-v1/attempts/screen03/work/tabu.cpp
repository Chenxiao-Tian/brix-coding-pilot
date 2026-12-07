#define main first_main
#include "search.cpp"
#undef main
void masks3(const vector<int>&c,uint64_t* __restrict z,uint64_t* __restrict o,uint64_t* __restrict t){
 for(int w=0;w<W;w++){z[w]=~0ULL;o[w]=0;t[w]=0;}
 for(int v:c){const uint64_t* __restrict a=G[v];for(int w=0;w<W;w++){uint64_t n=a[w];t[w]=(t[w]&n)|(o[w]&~n);o[w]=(o[w]&n)|(z[w]&~n);z[w]&=n;}}
 for(int v:c)o[v/64]&=~(1ULL<<(v%64));
}
void tabu(int id,double seconds,uint64_t seed,int tenure,int style){
 RNG r(seed);vector<int>c;array<int,N>blocked{};array<int,N>used{};uint64_t z[W],o[W],t[W];uint64_t steps=0,restarts=0,counts[40]={};double report=0;int localmax=0,stagn=0;int histbest[40]={};
 c.push_back(r.range(N));
 auto choose=[&](uint64_t*b,int it,int ct){
  int bv=-1,bscore=1000000000,tie=0;
  for(int w=0;w<W;w++){uint64_t x=b[w];while(x){int v=w*64+__builtin_ctzll(x);x&=x-1;if(blocked[v]>it)continue;
   int score=style==0?0:used[v];
   if(score<bscore){bscore=score;bv=v;tie=1;}else if(score==bscore&&r.range(++tie)==0)bv=v;
  }}return bv;
 };
 while(elapsed()<seconds&&!done){
  int it=steps+1;masks3(c,z,o,t);
  int cost=0,v=choose(z,it,0);
  if(v<0){cost=1;v=choose(o,it,1);}
  if(v<0){cost=2;v=choose(t,it,2);}
  if(v<0){
   if(c.size()>2){int j=r.range(c.size());blocked[c[j]]=it+tenure+r.range(tenure);c[j]=c.back();c.pop_back();}
   else{c.clear();c.push_back(r.range(N));}
  }else{
   int k=0;for(int u:c){if(G[v][u/64]>>(u%64)&1)c[k++]=u;else blocked[u]=it+tenure+r.range(tenure);}
   c.resize(k);c.push_back(v);used[v]++;blocked[v]=0;
  }
  steps++;counts[c.size()]++;save(c,"tabu"+to_string(id),steps);
  if((int)c.size()>localmax){localmax=c.size();stagn=0;}else stagn++;
  if(stagn>=10000){
   if(style%2==0){int j=r.range(N);c.erase(remove_if(c.begin(),c.end(),[&](int a){return !(G[j][a/64]>>(a%64)&1);}),c.end());c.push_back(j);}
   else{c.clear();c.push_back(r.range(N));}
   stagn=0;localmax=c.size();restarts++;
  }
  if(steps%1000000==0)for(int&v:used)v/=2;
  if(elapsed()-report>20){lock_guard<mutex>p(printmu);cout<<"STAT tabu"<<id<<" tenure="<<tenure<<" style="<<style<<" t="<<elapsed()<<" steps="<<steps<<" restarts="<<restarts<<" current="<<c.size()<<" best="<<bestsize<<" counts=";for(int j=16;j<33;j++)if(counts[j])cout<<j<<":"<<counts[j]<<",";cout<<endl;report=elapsed();}
 }
}
void readbest(){
 ifstream old("/work/answer.json");if(old){string s((istreambuf_iterator<char>(old)),{});auto p=s.find("[");auto q=s.find("]");if(p!=string::npos&&q!=string::npos){vector<int>v;string a=s.substr(p+1,q-p-1);for(char&c:a)if(c==',')c=' ';istringstream ss(a);int x;while(ss>>x)v.push_back(x);bestsize=v.size();}}
}
int main(int argc,char**argv){
 ifstream f("/task/graph.bin",ios::binary);f.read((char*)G,sizeof(G));if(!f)return 1;readbest();
 double secs=argc>1?stod(argv[1]):45;uint64_t seed=argc>2?stoull(argv[2]):782872;int ten=argc>3?stoi(argv[3]):12;
 thread a(tabu,0,secs,seed,ten,0);thread b(tabu,1,secs,seed+777,ten*2,1);a.join();b.join();cout<<"FINISHED "<<elapsed()<<" best="<<bestsize<<endl;
}
