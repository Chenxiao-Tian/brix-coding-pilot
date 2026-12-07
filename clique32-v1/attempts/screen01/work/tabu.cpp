#include <bits/stdc++.h>
using namespace std;
const int N=16384,W=256;
static uint64_t a[N][W];static uint8_t adj[N][N];static int16_t miss[N];static int tabu[N];static int pos[N];static uint64_t rs;
static int bestsize=0;static string outfile;static vector<int> bestclique;
static chrono::steady_clock::time_point started;
inline uint64_t rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
inline bool edge(int u,int v){return adj[u][v];}
void save(vector<int> c){for(int i=0;i<c.size();i++)for(int j=0;j<i;j++)if(!edge(c[i],c[j]))abort();if(c.size()<=bestsize)return;bestsize=c.size();bestclique=c;cerr<<"BEST "<<bestsize<<" time "<<chrono::duration<double>(chrono::steady_clock::now()-started).count()<<" : ";for(int v:c)cerr<<v<<" ";cerr<<endl;ofstream f(outfile);f<<"{\"vertices\":[";for(int i=0;i<c.size();i++)f<<(i?",":"")<<c[i];f<<"],\"index_base\":0}\n";}
void extract(vector<int> c){while(true){int md=0,mi=-1;for(int i=0;i<c.size();i++){int d=0;for(int j=0;j<c.size();j++)if(i!=j&&!edge(c[i],c[j]))d++;if(d>md){md=d;mi=i;}}if(mi<0)break;c[mi]=c.back();c.pop_back();}save(c);}
vector<int> greedy(int size){vector<int>p(N),c;iota(p.begin(),p.end(),0);while(p.size()&&c.size()<size){int v=p[rnd()%p.size()];c.push_back(v);int nm=0;for(int u:p)if(edge(u,v))p[nm++]=u;p.resize(nm);}while(c.size()<size){int v=rnd()%N;if(find(c.begin(),c.end(),v)==c.end())c.push_back(v);}return c;}
int main(int argc,char**argv){int sec=argc>1?atoi(argv[1]):300;int K=argc>2?atoi(argv[2]):21;rs=argc>3?strtoull(argv[3],0,10):1;outfile=argc>4?argv[4]:"/work/answer_tabu.json";ifstream f("/task/graph.bin",ios::binary);f.read((char*)a,sizeof(a));for(int i=0;i<N;i++)for(int j=0;j<N;j++)adj[i][j]=a[i][j>>6]>>(j&63)&1;
 started=chrono::steady_clock::now();uint64_t moves=0,restarts=0;int globalenergy=100000;int tt=1;vector<int>c;
 while(chrono::duration<double>(chrono::steady_clock::now()-started).count()<sec){c=greedy(K);fill(pos,pos+N,-1);fill(miss,miss+N,0);for(int i=0;i<K;i++)pos[c[i]]=i;for(int u:c)for(int v=0;v<N;v++)miss[v]+=!adj[u][v];int energy=0;for(int u:c)energy+=miss[u]-1;energy/=2;int bestenergy=energy;int noimp=0;extract(c);restarts++;
 for(int it=0;it<20000;it++){moves++;tt++;if(energy<globalenergy){globalenergy=energy;cerr<<"ENERGY "<<K<<" "<<energy<<" moves "<<moves<<endl;extract(c);}if(energy==0){save(c);K++;break;}if(noimp>2000)break;int maxmiss=-1;int us[64],nu=0;for(int u:c){int m=miss[u];if(m>maxmiss){maxmiss=m;nu=0;}if(m==maxmiss)us[nu++]=u;}int u=us[rnd()%nu];int base=energy-(miss[u]-1);int mincost=10000,vbest=-1,ties=0;for(int v=0;v<N;v++){if(pos[v]>=0)continue;int cost=miss[v]-!adj[u][v];if(tabu[v]>tt&&base+cost>=bestenergy)continue;if(cost<mincost){mincost=cost;vbest=v;ties=1;}else if(cost==mincost&&rnd()%++ties==0)vbest=v;}if(vbest<0)break;int v=vbest,idx=pos[u];energy=base+mincost;c[idx]=v;pos[u]=-1;pos[v]=idx;tabu[u]=tt+7+rnd()%10+(int)(0.6*energy);for(int w=0;w<N;w++)miss[w]+=(int)adj[u][w]-(int)adj[v][w];if(energy<bestenergy){bestenergy=energy;noimp=0;}else noimp++;if(moves%100000==0)cerr<<"moves "<<moves<<" restarts "<<restarts<<" energy "<<energy<<" global "<<globalenergy<<" best "<<bestsize<<endl;if((moves&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-started).count()>sec)break;}
 }
 cerr<<"DONE moves "<<moves<<" restarts "<<restarts<<" K "<<K<<" globalenergy "<<globalenergy<<" best "<<bestsize<<endl;
}
