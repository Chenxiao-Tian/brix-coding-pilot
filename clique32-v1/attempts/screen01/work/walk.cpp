#include <bits/stdc++.h>
using namespace std;
const int N=16384,W=256;
static uint64_t a[N][W],rs;
inline uint64_t rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
inline bool edge(int u,int v){return (a[u][v>>6]>>(v&63))&1;}
static string outfile;static int best=0;static chrono::steady_clock::time_point started;static uint64_t counts[64];
void save(vector<int>const&c){if(c.size()<=best)return;for(int i=0;i<c.size();i++)for(int j=0;j<i;j++)if(!edge(c[i],c[j]))abort();best=c.size();cerr<<"BEST "<<best<<" time "<<chrono::duration<double>(chrono::steady_clock::now()-started).count()<<" : ";for(int v:c)cerr<<v<<" ";cerr<<endl;ofstream f(outfile);f<<"{\"vertices\":[";for(int i=0;i<c.size();i++)f<<(i?",":"")<<c[i];f<<"],\"index_base\":0}\n";}
int main(int argc,char**argv){int sec=argc>1?atoi(argv[1]):300,mode=argc>2?atoi(argv[2]):0;rs=argc>3?strtoull(argv[3],0,10):1;outfile=argc>4?argv[4]:"/work/answer_walk.json";ifstream f("/task/graph.bin",ios::binary);f.read((char*)a,sizeof(a));started=chrono::steady_clock::now();vector<int>c;uint64_t t=0;int age[N]={},penalty[N]={};uint64_t total=0;uint64_t S0[W],S1[W],S2[W],S3[W],forbid[W]={};vector<int> expire[256];int choices[N];int maxsz=0;uint64_t restarts=0;
 while(chrono::duration<double>(chrono::steady_clock::now()-started).count()<sec){
 for(int loop=0;loop<8192;loop++){t++;for(int v:expire[t%256])if(age[v]<=t)forbid[v>>6]&=~(1ull<<(v&63));expire[t%256].clear();
 fill(S0,S0+W,~0ull);fill(S1,S1+W,0);fill(S2,S2+W,0);fill(S3,S3+W,0);for(int v:c){for(int z=0;z<W;z++){uint64_t av=a[v][z],nv=~av;S3[z]=(S3[z]&av)|(S2[z]&nv);S2[z]=(S2[z]&av)|(S1[z]&nv);S1[z]=(S1[z]&av)|(S0[z]&nv);S0[z]&=av;}}
 for(int v:c)S1[v>>6]&=~(1ull<<(v&63));
 uint64_t *ss[4]={S0,S1,S2,S3};int n=0,miss=0;for(miss=0;miss<4;miss++){n=0;for(int z=0;z<W;z++){uint64_t b=ss[miss][z]&~forbid[z];while(b){choices[n++]=64*z+__builtin_ctzll(b);b&=b-1;}}if(n)break;}
 if(!n){if(c.empty())continue;int r=rnd()%c.size();int v=c[r];c[r]=c.back();c.pop_back();int tenure=mode==0?7:mode;age[v]=t+tenure;forbid[v>>6]|=1ull<<(v&63);expire[age[v]%256].push_back(v);continue;}
 int v=choices[rnd()%n];if(mode<0){int bp=penalty[v],ties=1;for(int i=0;i<n;i++){int q=choices[i];if(penalty[q]<bp){bp=penalty[q];v=q;ties=1;}else if(penalty[q]==bp&&rnd()%++ties==0)v=q;}}
 int j=0;for(int u:c){if(edge(u,v)){c[j++]=u;}else{int tenure=mode<=0?7:mode;age[u]=t+tenure;forbid[u>>6]|=1ull<<(u&63);expire[age[u]%256].push_back(u);}}c.resize(j);c.push_back(v);counts[c.size()]++;save(c);if(best>=32)return 0;if(mode<0)penalty[v]++;
 if(t%1000000==0){cerr<<"moves "<<t<<" best "<<best<<" counts ";for(int s=14;s<=best;s++)cerr<<s<<":"<<counts[s]<<" ";cerr<<endl;}if(t%100000==0){if(mode<0)for(int z=0;z<N;z++)penalty[z]/=2;}
 if(t%10000000==0){c.clear();restarts++;}
 }
 }
 cerr<<"DONE moves "<<t<<" best "<<best<<" counts ";for(int s=14;s<=best;s++)cerr<<s<<":"<<counts[s]<<" ";cerr<<endl;
}
