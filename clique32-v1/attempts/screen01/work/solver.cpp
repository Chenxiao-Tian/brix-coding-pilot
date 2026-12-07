#include <bits/stdc++.h>
using namespace std;
constexpr int N=16384,W=256;
static uint64_t a[N][W];
static mt19937_64 rng(2026120701);
static chrono::steady_clock::time_point start;
static int best=0;static vector<int> bestv;
bool edge(int u,int v){return a[u][v>>6]>>(v&63)&1;}
void save(vector<int> const& c){if((int)c.size()<=best)return; for(int i=0;i<c.size();i++)for(int j=0;j<i;j++)if(!edge(c[i],c[j])){cerr<<"INVALID"<<endl;abort();} best=c.size();bestv=c;double s=chrono::duration<double>(chrono::steady_clock::now()-start).count();cerr<<"BEST "<<best<<" time "<<s<<" : ";for(int v:c)cerr<<v<<" ";cerr<<endl;ofstream f("/work/answer.json");f<<"{\"vertices\":[";for(int i=0;i<c.size();i++)f<<(i?",":"")<<c[i];f<<"],\"index_base\":0}\n";}
vector<int> greedy(vector<int> c,int mode=0){
 uint64_t s[W];fill(s,s+W,~0ull);for(int v:c)for(int z=0;z<W;z++)s[z]&=a[v][z];
 int p[N],m=0;
 for(int z=0;z<W;z++){uint64_t b=s[z];while(b){p[m++]=z*64+__builtin_ctzll(b);b&=b-1;}}
 while(m){int id;
 if(m>100||mode==0){id=rng()%m;}else{int maxd=-1;id=0;int samples=min(m,mode==1?8:100);for(int t=0;t<samples;t++){int i= samples==m?t:rng()%m,d=0,v=p[i];for(int j=0;j<m;j++)d+=edge(v,p[j]);if(d>maxd){maxd=d;id=i;}}}
 int v=p[id];c.push_back(v);int nm=0;for(int i=0;i<m;i++)if(edge(v,p[i]))p[nm++]=p[i];m=nm;
 }
 save(c);return c;
}
int main(int argc,char**argv){ifstream f("/task/graph.bin",ios::binary);f.read((char*)a,sizeof(a)); start=chrono::steady_clock::now();int sec=argc>1?atoi(argv[1]):300;int mode=argc>2?atoi(argv[2]):1;int seed=argc>3?atoi(argv[3]):1;rng.seed(seed);vector<int> c;uint64_t rounds=0;
 while(chrono::duration<double>(chrono::steady_clock::now()-start).count()<sec){if(c.size()<5||rng()%100==0)c.clear();else{int keep=mode==3?10+rng()%5:5+rng()%10;shuffle(c.begin(),c.end(),rng);if(c.size()>keep)c.resize(keep);}c=greedy(c,2);rounds++;if(rounds%100000==0)cerr<<"rounds "<<rounds<<" best "<<best<<endl;if(best>=32)break;}
 cerr<<"DONE rounds "<<rounds<<" best "<<best<<endl;
}
