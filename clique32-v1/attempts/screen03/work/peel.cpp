#define main first_main
#include "search.cpp"
#undef main
#include <immintrin.h>
#include <cstring>
uint64_t SIGNS[256],BITS[256];int DEGREES[N];
inline int degin(int v,const uint64_t*c){uint64_t s=0;for(int w=0;w<W;w++)s+=__builtin_popcountll(G[v][w]&c[w]);return s;}
vector<int> globalrepair(const vector<int>&base,RNG&r){
 alignas(64) uint64_t packed[N/8]={};for(int v:base){auto row=(const unsigned char*)G[v];for(int j=0;j<N/8;j++)packed[j]+=BITS[row[j]];}
 auto d=(const unsigned char*)packed;vector<int>ord(N);iota(ord.begin(),ord.end(),0);vector<uint64_t>score(N);for(int i=0;i<N;i++)score[i]=((uint64_t)d[i]<<32)|(r()&0xffffffff);
 partial_sort(ord.begin(),ord.begin()+256,ord.end(),[&](int a,int b){return score[a]>score[b];});vector<int>best=base;
 for(int L:{32,64,128,256}){vector<int>v(ord.begin(),ord.begin()+L),deg(L,0);
  for(int i=0;i<L;i++)for(int j=0;j<i;j++)if(G[v[i]][v[j]/64]>>(v[j]%64)&1){deg[i]++;deg[j]++;}
  int len=L;while(len){int mn=0;for(int i=1;i<len;i++)if(deg[i]<deg[mn])mn=i;if(deg[mn]==len-1)break;int u=v[mn];v[mn]=v[len-1];deg[mn]=deg[len-1];len--;for(int i=0;i<len;i++)deg[i]-=(G[u][v[i]/64]>>(v[i]%64))&1;}
  v.resize(len);uint64_t z[W];zeros(v,z);grow(v,r,z);if(v.size()>best.size())best=v;if(best.size()>=32)break;
 }return best;
}
struct AMP{
 RNG rng;vector<int>cand,seed;uint64_t mask[W];vector<int8_t>matrix;vector<float>x,f,prev,next;vector<int>indices;vector<uint64_t>shifts;int m,stride,depth;double buildtime=0,amptime=0;
 AMP(uint64_t s,int dp=3):rng(s),depth(dp){}
 void select(int samples){
  cand.resize(N);iota(cand.begin(),cand.end(),0);seed.clear();for(int w=0;w<W;w++)mask[w]=~0ULL;
  for(int level=0;level<depth;level++){
   int v=-1,bs=-1,tie=0;for(int j=0;j<(samples<<level);j++){int u=cand[rng.range(cand.size())];int d=level?degin(u,mask):DEGREES[u];if(d>bs){bs=d;v=u;tie=1;}else if(d==bs&&rng.range(++tie)==0)v=u;}
   seed.push_back(v);cand.clear();for(int w=0;w<W;w++){mask[w]&=G[v][w];uint64_t z=mask[w];while(z){cand.push_back(w*64+__builtin_ctzll(z));z&=z-1;}}
  }
 }
 void forced(vector<int>s){seed=s;depth=s.size();for(int w=0;w<W;w++){mask[w]=~0ULL;for(int v:seed)mask[w]&=G[v][w];}cand.clear();for(int w=0;w<W;w++){uint64_t z=mask[w];while(z){cand.push_back(w*64+__builtin_ctzll(z));z&=z-1;}}}
 void build(){
  double t0=elapsed();m=cand.size();stride=(m+63)&~63;indices.resize(stride);shifts.resize(stride);
  for(int j=0;j<stride;j++){int v=j<m?cand[j]:0;indices[j]=v/64;shifts[j]=v%64;}
  matrix.resize((size_t)m*stride);
  vector<uint64_t> packed(stride/64,0);int cnts[W];for(int w=0;w<W;w++)cnts[w]=__builtin_popcountll(mask[w]);
  for(int i=0;i<m;i++){
   int8_t*row=matrix.data()+(size_t)i*stride;const uint64_t*g=G[cand[i]];uint64_t acc=0;int bits=0,pos=0;
   for(int w=0;w<W;w++)if(cnts[w]){
    uint64_t val=_pext_u64(g[w],mask[w]);int ct=cnts[w];
    acc|=val<<bits;
    if(bits+ct>=64){packed[pos++]=acc;int left=bits+ct-64;acc=left?val>>(ct-left):0;bits=left;}else bits+=ct;
   }
   if(bits)packed[pos++]=acc;
   while(pos<(int)packed.size())packed[pos++]=0;
   const unsigned char*bytes=(const unsigned char*)packed.data();
   for(int j=0;j<stride;j+=8)memcpy(row+j,SIGNS+bytes[j/8],8);
   row[i]=0;memset(row+m,0,stride-m);
  }
  x.assign(stride,0);f.assign(stride,0);prev.assign(stride,0);next.assign(stride,0);buildtime+=elapsed()-t0;
 }
 void multiply(float b){
  float scale=1.0f/sqrtf(m);
  for(int i=0;i<m;i++){
   const int8_t*row=matrix.data()+(size_t)i*stride;__m512 a0=_mm512_setzero_ps(),a1=a0,a2=a0,a3=a0;
   for(int j=0;j<stride;j+=64){
    __m512i r=_mm512_loadu_si512((void*)(row+j));
    __m512 v0=_mm512_cvtepi32_ps(_mm512_cvtepi8_epi32(_mm512_extracti32x4_epi32(r,0)));
    __m512 v1=_mm512_cvtepi32_ps(_mm512_cvtepi8_epi32(_mm512_extracti32x4_epi32(r,1)));
    __m512 v2=_mm512_cvtepi32_ps(_mm512_cvtepi8_epi32(_mm512_extracti32x4_epi32(r,2)));
    __m512 v3=_mm512_cvtepi32_ps(_mm512_cvtepi8_epi32(_mm512_extracti32x4_epi32(r,3)));
    a0=_mm512_fmadd_ps(v0,_mm512_loadu_ps(f.data()+j),a0);
    a1=_mm512_fmadd_ps(v1,_mm512_loadu_ps(f.data()+j+16),a1);
    a2=_mm512_fmadd_ps(v2,_mm512_loadu_ps(f.data()+j+32),a2);
    a3=_mm512_fmadd_ps(v3,_mm512_loadu_ps(f.data()+j+48),a3);
   }
   next[i]=scale*_mm512_reduce_add_ps(_mm512_add_ps(_mm512_add_ps(a0,a1),_mm512_add_ps(a2,a3)))-b*prev[i];
  }
 }
 vector<int> extract(int limit){
  vector<int>ord(m);iota(ord.begin(),ord.end(),0);int L=min(limit,m);partial_sort(ord.begin(),ord.begin()+L,ord.end(),[&](int a,int b){return x[a]>x[b];});
  vector<int>v(L),d(L,0);for(int i=0;i<L;i++)v[i]=cand[ord[i]];
  for(int i=0;i<L;i++)for(int j=0;j<i;j++)if(G[v[i]][v[j]/64]>>(v[j]%64)&1){d[i]++;d[j]++;}
  int len=L;
  while(len){int mn=0;for(int i=1;i<len;i++)if(d[i]<d[mn])mn=i;if(d[mn]==len-1)break;int u=v[mn];v[mn]=v[len-1];d[mn]=d[len-1];len--;for(int i=0;i<len;i++)d[i]-=(G[u][v[i]/64]>>(v[i]%64))&1;}
  v.resize(len);v.insert(v.end(),seed.begin(),seed.end());uint64_t z[W];zeros(v,z);grow(v,rng,z);return v;
 }
 vector<int> peel(bool dosave,uint64_t nr){
  double t0=elapsed();m=cand.size();vector<int>v=cand,deg(m);int mn=0;
  for(int i=0;i<m;i++){deg[i]=degin(v[i],mask);if(deg[i]<deg[mn])mn=i;}
  int len=m;
  while(len>0&&deg[mn]<len-1){
   int u=v[mn];v[mn]=v[len-1];deg[mn]=deg[len-1];len--;mn=0;
   for(int i=0;i<len;i++){deg[i]-=(G[u][v[i]/64]>>(v[i]%64))&1;if(deg[i]<deg[mn])mn=i;}
  }
  v.resize(len);v.insert(v.end(),seed.begin(),seed.end());uint64_t z[W];zeros(v,z);grow(v,rng,z);
  if(v.size()>=20&&v.size()<32){auto r=globalrepair(v,rng);if(r.size()>v.size())v=r;}
  if(dosave)save(v,"peeling"+to_string(depth),nr);
  amptime+=elapsed()-t0;return v;
 }
 vector<int> cleanup(){
  vector<float> original=x;vector<int>ord(m);iota(ord.begin(),ord.end(),0);int L=min(32,m);
  partial_sort(ord.begin(),ord.begin()+L,ord.end(),[&](int a,int b){return x[a]>x[b];});
  vector<int>chosen(ord.begin(),ord.begin()+L);vector<unsigned char>inside(m,0);vector<int>best;
  for(int it=0;it<8;it++){
   fill(inside.begin(),inside.end(),0);for(int j:chosen)inside[j]=1;
   for(int i=0;i<m;i++){int d=0;int v=cand[i];for(int j:chosen){int u=cand[j];d+=(G[v][u/64]>>(u%64))&1;}x[i]=d+0.25f*inside[i]+0.001f*(rng()%100);}
   iota(ord.begin(),ord.end(),0);partial_sort(ord.begin(),ord.begin()+L,ord.end(),[&](int a,int b){return x[a]>x[b];});chosen.assign(ord.begin(),ord.begin()+L);
   if(it%2==1){auto v=extract(64);if(v.size()>best.size())best=v;if(best.size()>=32)break;}
  }
  x.swap(original);return best;
 }
 vector<int> run(int iterations,bool dosave,uint64_t nr){
  double t0=elapsed();float mu=0;float lambda=(32.0f-depth)/sqrtf(m);vector<int>best;
  for(int it=0;it<iterations;it++){
   double ss=0,sf=0;for(int i=0;i<m;i++){float a=mu*x[i]-mu*mu;a=min(15.f,max(-20.f,a));f[i]=expf(a);ss+=f[i]*f[i];sf+=f[i];}
   float norm=sqrt(ss/m);for(int i=0;i<m;i++)f[i]/=norm;float b=mu*(sf/m)/norm;
   multiply(b);x.swap(next);
   if((it>=7&&it%4==3)||it==iterations-1){
    for(int L:{32,64,96}){auto v=extract(L);if(v.size()>best.size())best=v;if(dosave)save(v,"amp"+to_string(depth),nr);}
    if(best.size()<32&&it==iterations-1){auto v=cleanup();if(v.size()>best.size())best=v;if(dosave)save(v,"amp_cleanup"+to_string(depth),nr);}
    if(best.size()>=32)break;
   }
   prev=f;mu=min(2.0f,lambda*expf(mu*mu/2));
  }
  if(best.size()>=16&&best.size()<32){auto v=globalrepair(best,rng);if(v.size()>best.size())best=v;if(dosave)save(best,"amp_repair"+to_string(depth),nr);}
  amptime+=elapsed()-t0;return best;
 }
};
void threadsearch(int id,double seconds,uint64_t seed,int samples,int its,int depth){
 AMP a(seed,depth);uint64_t nr=0;double report=0;
 while(elapsed()<seconds&&!done){
  a.depth=(nr%2==0?4:5);int qs=(a.depth==4?16:32);a.select(qs);auto v=a.peel(true,++nr);
  if(elapsed()-report>20){lock_guard<mutex>p(printmu);cout<<"STAT PEEL id="<<id<<" depth="<<depth<<" q="<<samples<<" t="<<elapsed()<<" trials="<<nr<<" m="<<a.m<<" best="<<bestsize<<" build="<<a.buildtime<<" amp="<<a.amptime<<endl;report=elapsed();}
 }
}
int main(int argc,char**argv){
 ifstream g("/task/graph.bin",ios::binary);g.read((char*)G,sizeof(G));if(!g)return 1;
 for(int a=0;a<256;a++){uint64_t v=0;for(int j=0;j<8;j++)v|=(uint64_t)((a>>j)&1?1:255)<<(8*j);SIGNS[a]=v;uint64_t b=0;for(int j=0;j<8;j++)b|=(uint64_t)((a>>j)&1)<<(8*j);BITS[a]=b;}
 for(int i=0;i<N;i++)for(int w=0;w<W;w++)DEGREES[i]+=__builtin_popcountll(G[i][w]);
 double secs=argc>1?stod(argv[1]):60;uint64_t sd=argc>2?stoull(argv[2]):93484;int it=argc>3?stoi(argv[3]):12;int depth=argc>4?stoi(argv[4]):3;int depth2=argc>5?stoi(argv[5]):4;
 if(secs<0){
  RNG r(sd);int success=0;
  for(int trial=0;trial<20;trial++){
   vector<int>plant;while(plant.size()<32){int v=r.range(N);if(find(plant.begin(),plant.end(),v)==plant.end())plant.push_back(v);}vector<pair<int,int>>changed;
   for(int i=0;i<32;i++)for(int j=0;j<i;j++){int u=plant[i],v=plant[j];if(!(G[u][v/64]>>(v%64)&1)){changed.emplace_back(u,v);G[u][v/64]|=1ULL<<(v%64);G[v][u/64]|=1ULL<<(u%64);}}
   AMP a(sd+trial);a.forced(vector<int>(plant.begin(),plant.begin()+depth));auto ans=a.peel(false,trial);int ov=0;for(int v:ans)ov+=find(plant.begin(),plant.end(),v)!=plant.end();success+=ov==32;
   cout<<"CALIBRATE trial="<<trial<<" m="<<a.m<<" clique="<<ans.size()<<" overlap="<<ov<<" build="<<a.buildtime<<" amp="<<a.amptime<<endl;
   for(auto [u,v]:changed){G[u][v/64]&=~(1ULL<<(v%64));G[v][u/64]&=~(1ULL<<(u%64));}
  }
  cout<<"CALIBRATION SUCCESS "<<success<<"/20"<<endl;return 0;
 }
 ifstream old("/work/answer.json");if(old){string s((istreambuf_iterator<char>(old)),{});auto p=s.find("[");auto q=s.find("]");if(p!=string::npos&&q!=string::npos){vector<int>v;string a=s.substr(p+1,q-p-1);for(char&c:a)if(c==',')c=' ';istringstream ss(a);int x;while(ss>>x)v.push_back(x);bestsize=v.size();}}
 thread a(threadsearch,0,secs,sd,16,it,depth);if(depth2>0){thread b(threadsearch,1,secs,sd+777,64,it,depth2);a.join();b.join();}else a.join();cout<<"FINISHED "<<elapsed()<<" best="<<bestsize<<endl;
}
