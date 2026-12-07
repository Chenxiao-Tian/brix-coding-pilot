#define main first_main
#include "search.cpp"
#undef main
#include <immintrin.h>
#include <deque>
#include <cstring>
uint64_t EXPAND[256];
struct SmallClique{
 vector<int> vv,best,cur;uint64_t adj[40];
 SmallClique(const vector<int>&v):vv(v){int n=v.size();for(int i=0;i<n;i++){adj[i]=0;for(int j=0;j<n;j++)if(G[v[i]][v[j]/64]>>(v[j]%64)&1)adj[i]|=1ULL<<j;}dfs((1ULL<<n)-1);}
 void dfs(uint64_t p){if(cur.size()+__builtin_popcountll(p)<=best.size())return;if(!p){if(cur.size()>best.size())best=cur;return;}while(p){if(cur.size()+__builtin_popcountll(p)<=best.size())return;int v=__builtin_ctzll(p);p&=p-1;cur.push_back(vv[v]);dfs(p&adj[v]);if(cur.size()>best.size())best=cur;cur.pop_back();}}
};
void dense(int id,double seconds,uint64_t seed,int K,int ten){
 RNG r(seed);alignas(64) uint64_t scores[N/8];auto d=(uint8_t*)scores;alignas(64) uint64_t eligible[W],selected[W],cand[W];bool in[N]={};vector<int>c;deque<pair<uint64_t,int>>q;uint64_t expires[N]={},steps=0,restarts=0;int e=0,bestE=-1,localE=-1,stagn=0;double report=0;
 auto update=[&](int v,int sign){const unsigned char*a=(const unsigned char*)G[v];if(sign>0){for(int i=0;i<N/8;i++)scores[i]+=EXPAND[a[i]];}else{for(int i=0;i<N/8;i++)scores[i]-=EXPAND[a[i]];}};
 auto init=[&](){memset(scores,0,sizeof(scores));memset(in,0,sizeof(in));memset(expires,0,sizeof(expires));for(int w=0;w<W;w++){eligible[w]=~0ULL;selected[w]=0;}c.clear();q.clear();e=0;while((int)c.size()<K){int v=r.range(N);if(in[v])continue;e+=d[v];update(v,1);in[v]=true;c.push_back(v);eligible[v/64]&=~(1ULL<<(v%64));selected[v/64]|=1ULL<<(v%64);}localE=e;stagn=0;restarts++;};
 init();
 while(elapsed()<seconds&&!done){
  steps++;
  while(!q.empty()&&q.front().first<=steps){auto x=q.front();q.pop_front();if(expires[x.second]==x.first&&!in[x.second])eligible[x.second/64]|=1ULL<<(x.second%64);}
  int mind=100;for(int u:c)mind=min(mind,(int)d[u]);uint64_t common[W],allowed[W];for(int w=0;w<W;w++)common[w]=~0ULL;
  for(int u:c)if(d[u]==mind)for(int w=0;w<W;w++)common[w]&=G[u][w];
  __m512i one=_mm512_set1_epi8(1),vmax=_mm512_setzero_si512();
  for(int w=0;w<W;w++){__m512i z=_mm512_load_si512((void*)(d+w*64));z=_mm512_mask_sub_epi8(z,common[w],z,one);int threshold=max(0,bestE-e+mind);allowed[w]=eligible[w]|(_mm512_cmpgt_epu8_mask(z,_mm512_set1_epi8(threshold))&~selected[w]);z=_mm512_maskz_mov_epi8(allowed[w],z);vmax=_mm512_max_epu8(vmax,z);}
  alignas(64) uint8_t amax[64];_mm512_store_si512((void*)amax,vmax);int md=0;for(int j=0;j<64;j++)md=max(md,(int)amax[j]);int chosen=md;
  if(stagn>100&&r.range(100)<10)chosen=max(0,md-1);
  __m512i vmd=_mm512_set1_epi8(chosen);uint64_t any=0;
  for(int w=0;w<W;w++){__m512i z=_mm512_load_si512((void*)(d+w*64));z=_mm512_mask_sub_epi8(z,common[w],z,one);cand[w]=_mm512_cmpeq_epi8_mask(z,vmd)&allowed[w];any|=cand[w];}
  if(!any){vmd=_mm512_set1_epi8(md);for(int w=0;w<W;w++){__m512i z=_mm512_load_si512((void*)(d+w*64));z=_mm512_mask_sub_epi8(z,common[w],z,one);cand[w]=_mm512_cmpeq_epi8_mask(z,vmd)&allowed[w];}}
  int v=randomBit(cand,r),pos=-1,bestcost=100,tie=0;
  if(v<0)abort();
  for(int j=0;j<K;j++){int cost=d[c[j]]+((G[v][c[j]/64]>>(c[j]%64))&1);if(cost<bestcost){bestcost=cost;pos=j;tie=1;}else if(cost==bestcost&&r.range(++tie)==0)pos=j;}
  int u=c[pos];e+=d[v]-bestcost;
  const unsigned char*au=(const unsigned char*)G[u];const unsigned char*av=(const unsigned char*)G[v];for(int i=0;i<N/8;i++)scores[i]+=EXPAND[av[i]]-EXPAND[au[i]];
  in[u]=false;selected[u/64]&=~(1ULL<<(u%64));uint64_t expiry=steps+ten;expires[u]=expiry;q.emplace_back(expiry,u);
  c[pos]=v;in[v]=true;selected[v/64]|=1ULL<<(v%64);eligible[v/64]&=~(1ULL<<(v%64));
  int missing=K*(K-1)/2-e;
  if(K==22&&missing>0&&missing<8&&bestsize<21){
   int center=-1;for(int u:c)if(K-1-d[u]==missing)center=u;
   if(center>=0){vector<int>found;for(int u:c)if(u!=center)found.push_back(u);uint64_t z[W];zeros(found,z);grow(found,r,z);save(found,"joint_star",steps);}
  }
  if(e>bestE){
   bestE=e;SmallClique cl(c);uint64_t z[W];vector<int>found=cl.best;zeros(found,z);grow(found,r,z);save(found,"joint"+to_string(K),steps);
   {lock_guard<mutex>p(printmu);cout<<"JOINT_RECORD K="<<K<<" missing="<<K*(K-1)/2-e<<" t="<<elapsed()<<" step="<<steps<<" extracted="<<found.size()<<endl;}
  }
  if(e>localE){localE=e;stagn=0;}else stagn++;
  while(e==K*(K-1)/2&&K<32){save(c,"joint_complete",steps);int v=-1,md=-1;for(int u=0;u<N;u++)if(!in[u]&&(int)d[u]>md){md=d[u];v=u;}e+=d[v];update(v,1);in[v]=true;c.push_back(v);eligible[v/64]&=~(1ULL<<(v%64));selected[v/64]|=1ULL<<(v%64);K++;bestE=e-1;localE=e;stagn=0;}
  if(stagn>=20000){init();}
  if(elapsed()-report>20){lock_guard<mutex>p(printmu);cout<<"STAT joint K="<<K<<" t="<<elapsed()<<" steps="<<steps<<" restarts="<<restarts<<" missing="<<K*(K-1)/2-e<<" best_missing="<<K*(K-1)/2-bestE<<" clique="<<bestsize<<endl;report=elapsed();}
 }
}
int main(int argc,char**argv){
 ifstream f("/task/graph.bin",ios::binary);f.read((char*)G,sizeof(G));if(!f)return 1;
 for(int a=0;a<256;a++){uint64_t v=0;for(int j=0;j<8;j++)v|=(uint64_t)((a>>j)&1)<<(8*j);EXPAND[a]=v;}
 ifstream old("/work/answer.json");if(old){string s((istreambuf_iterator<char>(old)),{});auto p=s.find("[");auto q=s.find("]");if(p!=string::npos&&q!=string::npos){vector<int>v;string a=s.substr(p+1,q-p-1);for(char&c:a)if(c==',')c=' ';istringstream ss(a);int x;while(ss>>x)v.push_back(x);bestsize=v.size();}}
 double secs=argc>1?stod(argv[1]):60;uint64_t seed=argc>2?stoull(argv[2]):782872;int k1=argc>3?stoi(argv[3]):22,k2=argc>4?stoi(argv[4]):28;
 int ten=argc>5?stoi(argv[5]):7;thread a(dense,0,secs,seed,k1,ten);if(k2>0){thread b(dense,1,secs,seed+777,k2,ten+4);a.join();b.join();}else a.join();cout<<"FINISHED "<<elapsed()<<" best="<<bestsize<<endl;
}
