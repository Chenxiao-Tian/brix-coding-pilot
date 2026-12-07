#define main first_main
#include "search.cpp"
#undef main
int degrees[N];
inline int degreein(int v,const uint64_t*c){uint64_t s=0;for(int w=0;w<W;w++)s+=__builtin_popcountll(G[v][w]&c[w]);return s;}
void sampledgreedy(int id,double seconds,uint64_t seed,int samples){
 RNG r(seed);vector<int>cand(N),clique;uint64_t mask[W];uint64_t runs=0;double report=0;
 while(elapsed()<seconds&&!done){
  cand.resize(N);iota(cand.begin(),cand.end(),0);clique.clear();for(int w=0;w<W;w++)mask[w]=~0ULL;
  while(!cand.empty()){
   int m=cand.size(),v=-1,b=-1,t=0,q=min(samples,m);
   for(int j=0;j<q;j++){
    int u=cand[q==m?j:r.range(m)];int d=0;
    if(clique.empty())d=degrees[u];
    else if(m<64){for(int x:cand)d+=(G[u][x/64]>>(x%64))&1;}
    else d=degreein(u,mask);
    if(d>b){b=d;v=u;t=1;}else if(d==b&&r.range(++t)==0)v=u;
   }
   clique.push_back(v);cand.clear();
   for(int w=0;w<W;w++){mask[w]&=G[v][w];uint64_t x=mask[w];while(x){cand.push_back(w*64+__builtin_ctzll(x));x&=x-1;}}
  }
  runs++;save(clique,"greedy"+to_string(samples),runs);
  if(elapsed()-report>20){lock_guard<mutex>p(printmu);cout<<"STAT greedy"<<samples<<" t="<<elapsed()<<" runs="<<runs<<" last="<<clique.size()<<" best="<<bestsize<<endl;report=elapsed();}
 }
}
int main(int argc,char**argv){
 ifstream f("/task/graph.bin",ios::binary);f.read((char*)G,sizeof(G));if(!f)return 1;
 for(int i=0;i<N;i++)for(int w=0;w<W;w++)degrees[i]+=__builtin_popcountll(G[i][w]);
 double secs=argc>1?stod(argv[1]):45;uint64_t seed=argc>2?stoull(argv[2]):852852;int q1=argc>3?stoi(argv[3]):64,q2=argc>4?stoi(argv[4]):256;
 ifstream old("/work/answer.json");if(old){string s((istreambuf_iterator<char>(old)),{});auto p=s.find("[");auto q=s.find("]");if(p!=string::npos&&q!=string::npos){vector<int>v;string a=s.substr(p+1,q-p-1);for(char&c:a)if(c==',')c=' ';istringstream ss(a);int x;while(ss>>x)v.push_back(x);bestsize=v.size();}}
 cout<<"CPU vpopcnt "<<__builtin_cpu_supports("avx512vpopcntdq")<<endl;
 thread a(sampledgreedy,0,secs,seed,q1);thread b(sampledgreedy,1,secs,seed+777,q2);a.join();b.join();cout<<"FINISHED "<<elapsed()<<" best="<<bestsize<<endl;
}
