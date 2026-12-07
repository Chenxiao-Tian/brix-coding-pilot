#include <bits/stdc++.h>
using namespace std;
constexpr int N=16384,W=256,R=19;
static uint64_t a[N][W],rs;
inline uint64_t rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
inline double uniform(){return ((rnd()>>11)+0.5)*0x1p-53;}
inline bool edge(int u,int v){return (a[u][v>>6]>>(v&63))&1;}
static string outfile;static int best=0;static chrono::steady_clock::time_point started;
void save(vector<int>const&c){if(c.size()<=best)return;for(int i=0;i<c.size();i++)for(int j=0;j<i;j++)if(!edge(c[i],c[j]))abort();best=c.size();cerr<<"BEST "<<best<<" time "<<chrono::duration<double>(chrono::steady_clock::now()-started).count()<<" : ";for(int v:c)cerr<<v<<" ";cerr<<endl;ofstream f(outfile);f<<"{\"vertices\":[";for(int i=0;i<c.size();i++)f<<(i?",":"")<<c[i];f<<"],\"index_base\":0}\n";}
struct State{vector<int>c;uint64_t cn[W];int nc=N;State(){fill(cn,cn+W,~0ull);}void rebuild(){fill(cn,cn+W,~0ull);for(int v:c)for(int z=0;z<W;z++)cn[z]&=a[v][z];nc=0;for(int z=0;z<W;z++)nc+=__builtin_popcountll(cn[z]);}void add(int v){c.push_back(v);nc=0;for(int z=0;z<W;z++){cn[z]&=a[v][z];nc+=__builtin_popcountll(cn[z]);}save(c);}void drop(int i){c[i]=c.back();c.pop_back();rebuild();}int choose(){int j=rnd()%nc;for(int z=0;z<W;z++){int m=__builtin_popcountll(cn[z]);if(j<m){uint64_t b=cn[z];while(j--)b&=b-1;return z*64+__builtin_ctzll(b);}j-=m;}abort();}};

static uint64_t block_nodes=0,blocks=0,block_changes=0;
struct Gibbs{
 vector<int> core,p,cur,chosen; uint64_t adj[64];double weights[64],total=0;int size=0;bool stop=false;
 void dfs(uint64_t mask){int len=core.size()+cur.size();block_nodes++;double w=weights[cur.size()];total+=w;if(uniform()*total<w)chosen=cur;if(len>best){vector<int>x=core;for(int v:cur)x.push_back(p[v]);save(x);if(best>=32){stop=true;return;}}while(mask){int v=__builtin_ctzll(mask);mask&=mask-1;cur.push_back(v);dfs(mask&adj[v]);cur.pop_back();if(stop)return;}}
 bool run(State&st,double beta){if(st.c.size()<16)return false;core.clear();p.clear();cur.clear();chosen.clear();total=0;stop=false;uint64_t incl[W]={};for(int v:st.c){if(rnd()&1){core.push_back(v);}else{p.push_back(v);incl[v>>6]|=1ull<<(v&63);}}uint64_t cn[W];fill(cn,cn+W,~0ull);for(int v:core)for(int z=0;z<W;z++)cn[z]&=a[v][z];for(int z=0;z<W;z++){uint64_t b=cn[z]&~incl[z];while(b){int v=z*64+__builtin_ctzll(b);b&=b-1;if(rnd()&1){p.push_back(v);if(p.size()>52)return false;}}}int m=p.size();if(m>52)return false;blocks++;for(int i=0;i<m;i++){adj[i]=0;for(int j=0;j<m;j++)if(edge(p[i],p[j]))adj[i]|=1ull<<j;}double h0=st.c.size()*log(511.0)-st.c.size()*(st.c.size()-1)*0.5*log(2.0);for(int j=0;j<=m;j++){int s=core.size()+j;double h=s*log(511.0)-s*(s-1)*0.5*log(2.0);weights[j]=exp(min(650.0,beta*(h0-h)));}dfs(m?((1ull<<m)-1):0);vector<int>x=core;for(int v:chosen)x.push_back(p[v]);if(x!=st.c)block_changes++;st.c=x;st.rebuild();return true;}
};
static Gibbs gibbs;

int main(int argc,char**argv){int sec=argc>1?atoi(argv[1]):300;rs=argc>2?strtoull(argv[2],0,10):1;outfile=argc>3?argv[3]:"/work/answer_pt.json";int variant=argc>4?atoi(argv[4]):0;ifstream f("/task/graph.bin",ios::binary);f.read((char*)a,sizeof(a));started=chrono::steady_clock::now();State st[R];double beta[R],ap[R][100],dp[R][100],H[100];uint64_t hist[R][100]={};uint64_t moves=0,cycles=0,swaps=0;double lt=log(511.0);for(int s=0;s<100;s++)H[s]=s*lt-s*(s-1)*0.5*log(2);for(int r=0;r<R;r++){beta[r]=variant==0?1.0-0.05*r:0.5+(R-1-r)*(1.5/(R-1));for(int s=0;s<100;s++){ap[r][s]=min(1.0,exp(-beta[r]*(lt-s*log(2))));dp[r][s]=min(1.0,exp(-beta[r]*(-lt+(s-1)*log(2))));}}
 while(chrono::duration<double>(chrono::steady_clock::now()-started).count()<sec){for(int chunk=0;chunk<1024;chunk++){cycles++;for(int r=0;r<R;r++){double time=0;while(true){int s=st[r].c.size();double ar=st[r].nc*ap[r][s],dr=s*dp[r][s],rate=ar+dr;if(rate<=0)break;time+=-log(uniform())/rate;if(time>1)break;moves++;if(uniform()*rate<ar){st[r].add(st[r].choose());if(best>=32)return 0;}else st[r].drop(rnd()%s);}gibbs.run(st[r],beta[r]);if(best>=32)return 0;hist[r][st[r].c.size()]++;}for(int r=cycles%2;r<R-1;r+=2){double d=(beta[r]-beta[r+1])*(H[st[r].c.size()]-H[st[r+1].c.size()]);if(d>=0||uniform()<exp(d)){swap(st[r],st[r+1]);swaps++;}}if(cycles%10000==0){cerr<<"cycles "<<cycles<<" moves "<<moves<<" swaps "<<swaps<<" blocks "<<blocks<<" block_nodes "<<block_nodes<<" best "<<best<<" sizes ";for(int r=0;r<R;r++)cerr<<st[r].c.size()<<" ";cerr<<endl;}}
 }
 cerr<<"DONE cycles "<<cycles<<" moves "<<moves<<" swaps "<<swaps<<" blocks "<<blocks<<" block_nodes "<<block_nodes<<" best "<<best<<endl;for(int r=0;r<R;r++){cerr<<"hist "<<beta[r]<<" ";for(int s=1;s<=best;s++)if(hist[r][s])cerr<<s<<":"<<hist[r][s]<<" ";cerr<<endl;}
}
