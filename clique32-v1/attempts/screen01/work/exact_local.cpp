#include <bits/stdc++.h>
using namespace std;
constexpr int N=16384,W=256,MW=64;
static uint64_t a[N][W];
static mt19937_64 rng;
static chrono::steady_clock::time_point start;
static int best=0;static vector<int> bestv;static string out;
bool edge(int u,int v){return a[u][v>>6]>>(v&63)&1;}
void save(vector<int> const& c){if((int)c.size()<=best)return;for(int i=0;i<c.size();i++)for(int j=0;j<i;j++)if(!edge(c[i],c[j]))abort(); best=c.size();bestv=c;double s=chrono::duration<double>(chrono::steady_clock::now()-start).count();cerr<<"BEST "<<best<<" time "<<s<<" : ";for(int v:c)cerr<<v<<" ";cerr<<endl;ofstream f(out);f<<"{\"vertices\":[";for(int i=0;i<c.size();i++)f<<(i?",":"")<<c[i];f<<"],\"index_base\":0}\n";}
struct Exact{
 int sz,words;uint64_t adj[4096][MW];int nodes=0,limit; vector<int> cur,ans;int target;
 void color(uint64_t *p,vector<int>&ord,vector<int>&bound){uint64_t u[MW],q[MW];copy(p,p+words,u);int col=0;bool remain=true;while(remain){col++;copy(u,u+words,q);for(int z=0;z<words;z++)while(q[z]){int v=z*64+__builtin_ctzll(q[z]);ord.push_back(v);bound.push_back(col);u[z]&=~(1ull<<(v&63));q[z]&=~(1ull<<(v&63));for(int t=z;t<words;t++)q[t]&=~adj[v][t];}remain=false;for(int z=0;z<words;z++)remain|=u[z]!=0;}}
 void expand(uint64_t*p){if(++nodes>limit)return;vector<int>ord,bound;ord.reserve(sz);bound.reserve(sz);color(p,ord,bound);for(int i=(int)ord.size()-1;i>=0;i--){if((int)cur.size()+bound[i]<=ans.size())return;int v=ord[i];cur.push_back(v);uint64_t q[MW];bool non=false;for(int z=0;z<words;z++){q[z]=p[z]&adj[v][z];non|=q[z]!=0;}if(non)expand(q);else if(cur.size()>ans.size()){ans=cur;if(ans.size()>=target)return;}cur.pop_back();p[v>>6]&=~(1ull<<(v&63));if(nodes>limit||ans.size()>=target)return;}}
 vector<int> solve(vector<int> const&p,int lim,int tgt){sz=p.size();words=(sz+63)/64;limit=lim;target=tgt;nodes=0;cur.clear();ans.clear();for(int i=0;i<sz;i++){fill(adj[i],adj[i]+words,0);for(int j=0;j<sz;j++)if(edge(p[i],p[j]))adj[i][j>>6]|=1ull<<(j&63);}uint64_t q[MW];fill(q,q+words,~0ull);if(sz%64)q[words-1]=(1ull<<(sz%64))-1;expand(q);vector<int>res;for(int i:ans)res.push_back(p[i]);return res;}
};
static Exact ex;
vector<int> extend(vector<int> c,int limit){uint64_t s[W];fill(s,s+W,~0ull);for(int v:c)for(int z=0;z<W;z++)s[z]&=a[v][z];vector<int>p;for(int z=0;z<W;z++){uint64_t b=s[z];while(b){p.push_back(z*64+__builtin_ctzll(b));b&=b-1;}}while(p.size()>180){int v=p[rng()%p.size()];c.push_back(v);vector<int>q;for(int u:p)if(edge(u,v))q.push_back(u);p.swap(q);}shuffle(p.begin(),p.end(),rng);auto r=ex.solve(p,limit,32-c.size());c.insert(c.end(),r.begin(),r.end());save(c);return c;}
int main(int argc,char**argv){ifstream f("/task/graph.bin",ios::binary);f.read((char*)a,sizeof(a));start=chrono::steady_clock::now();int sec=argc>1?atoi(argv[1]):300;int mode=argc>2?atoi(argv[2]):1;int seed=argc>3?atoi(argv[3]):1;out=argc>4?argv[4]:"/work/answer_exact.json";rng.seed(seed);vector<int>c;uint64_t rounds=0,nodes=0;int minsize=100,maxsize=0;while(chrono::duration<double>(chrono::steady_clock::now()-start).count()<sec){if(c.size()<5||rng()%1000==0)c.clear();else{int keep=mode==1?7+rng()%7:mode==2?10+rng()%6:4+rng()%10;shuffle(c.begin(),c.end(),rng);if(c.size()>keep)c.resize(keep);}c=extend(c,mode==3?100000:10000);nodes+=ex.nodes;rounds++;minsize=min(minsize,(int)c.size());maxsize=max(maxsize,(int)c.size());if(rounds%100000==0){cerr<<"rounds "<<rounds<<" nodes "<<nodes<<" best "<<best<<" sizes "<<minsize<<"-"<<maxsize<<endl;minsize=100;maxsize=0;}if(best>=32)break;}cerr<<"DONE rounds "<<rounds<<" nodes "<<nodes<<" best "<<best<<endl;}
