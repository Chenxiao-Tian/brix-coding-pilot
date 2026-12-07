#include <immintrin.h>
#include <bits/stdc++.h>
using namespace std;
constexpr int N=16384,W=256,MW=64;
static uint64_t a[N][W];
static mt19937_64 rng;
static chrono::steady_clock::time_point start;
static int best=0;static vector<int> bestv;static string out;
bool edge(int u,int v){return a[u][v>>6]>>(v&63)&1;}
void save(vector<int> const& c){if((int)c.size()<=best)return;for(int i=0;i<c.size();i++)for(int j=0;j<i;j++)if(!edge(c[i],c[j]))abort(); best=c.size();bestv=c;double s=chrono::duration<double>(chrono::steady_clock::now()-start).count();cerr<<"BEST "<<best<<" time "<<s<<" : ";for(int v:c)cerr<<v<<" ";cerr<<endl;ofstream f(out);f<<"{\"vertices\":[";for(int i=0;i<c.size();i++)f<<(i?",":"")<<c[i];f<<"],\"index_base\":0}\n";f.flush();if(best>=32){ofstream flag("/work/FOUND");flag<<out<<"\n";}}
struct Exact{
 vector<int> mapv,core; int sz,words;uint64_t adj[4096][MW];int nodes=0,limit; vector<int> cur,ans;int target;
 void color(uint64_t *p,vector<int>&ord,vector<int>&bound){uint64_t u[MW],q[MW];copy(p,p+words,u);int col=0;bool remain=true;while(remain){col++;copy(u,u+words,q);for(int z=0;z<words;z++)while(q[z]){int v=z*64+__builtin_ctzll(q[z]);ord.push_back(v);bound.push_back(col);u[z]&=~(1ull<<(v&63));q[z]&=~(1ull<<(v&63));for(int t=z;t<words;t++)q[t]&=~adj[v][t];}remain=false;for(int z=0;z<words;z++)remain|=u[z]!=0;}}
 void expand(uint64_t*p){if(++nodes>limit)return;vector<int>ord,bound;ord.reserve(sz);bound.reserve(sz);color(p,ord,bound);for(int i=(int)ord.size()-1;i>=0;i--){if((int)cur.size()+bound[i]<=ans.size())return;int v=ord[i];cur.push_back(v);uint64_t q[MW];bool non=false;for(int z=0;z<words;z++){q[z]=p[z]&adj[v][z];non|=q[z]!=0;}if(non)expand(q);else if(cur.size()>ans.size()){ans=cur;vector<int> cand=core;for(int j:ans)cand.push_back(mapv[j]);save(cand);if(ans.size()>=target)return;}cur.pop_back();p[v>>6]&=~(1ull<<(v&63));if(nodes>limit||ans.size()>=target)return;}}
 vector<int> solve(vector<int> const&p,int lim,int tgt){mapv=p;sz=p.size();words=(sz+63)/64;limit=lim;target=tgt;nodes=0;cur.clear();ans.assign(tgt-1,-1);for(int i=0;i<sz;i++){fill(adj[i],adj[i]+words,0);for(int j=0;j<sz;j++)if(edge(p[i],p[j]))adj[i][j>>6]|=1ull<<(j&63);}uint64_t q[MW];fill(q,q+words,~0ull);if(sz%64)q[words-1]=(1ull<<(sz%64))-1;expand(q);if(ans.size()&&ans[0]<0)return {};vector<int>res;for(int i:ans)res.push_back(p[i]);return res;}
};
static Exact ex;
vector<int> extend(vector<int> c,int limit){uint64_t s[W];fill(s,s+W,~0ull);for(int v:c)for(int z=0;z<W;z++)s[z]&=a[v][z];vector<int>p;for(int z=0;z<W;z++){uint64_t b=s[z];while(b){p.push_back(z*64+__builtin_ctzll(b));b&=b-1;}}while(p.size()>1200){int v=p[rng()%p.size()];c.push_back(v);vector<int>q;for(int u:p)if(edge(u,v))q.push_back(u);p.swap(q);}shuffle(p.begin(),p.end(),rng);ex.core=c;auto r=ex.solve(p,limit,32-c.size());c.insert(c.end(),r.begin(),r.end());save(c);return c;}
static vector<int> pc;static bool removed[64],stopped=false;static uint64_t checks=0,trees=0;static int timelimit;
vector<int> cn(vector<int>const&c){uint64_t s[W];fill(s,s+W,~0ull);for(int v:c)for(int z=0;z<W;z++)s[z]&=a[v][z];vector<int>p;for(int z=0;z<W;z++){uint64_t b=s[z];while(b){p.push_back(64*z+__builtin_ctzll(b));b&=b-1;}}return p;}
void inspect(){checks++;if((checks&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>timelimit){stopped=true;return;}vector<int>c;for(int i=0;i<pc.size();i++)if(!removed[i])c.push_back(pc[i]);auto p=cn(c);if(p.size()+c.size()<=best)return;ex.core=c;auto sol=ex.solve(p,50000,best+1-c.size());trees+=ex.nodes;if(sol.empty())return;c.insert(c.end(),sol.begin(),sol.end());p=cn(c);while(p.size()){int v=p[0];c.push_back(v);vector<int>q;for(int u:p)if(edge(u,v))q.push_back(u);p.swap(q);}save(c);if(best>=32){ofstream ff("/work/FOUND");ff<<out<<"\n";stopped=true;}}
void choose(int pos,int left){if(stopped)return;if(!left){inspect();return;}for(int i=pos;i+(left-1)<pc.size();i++){removed[i]=true;choose(i+1,left-1);removed[i]=false;if(stopped)return;}}
int main(int argc,char**argv){timelimit=argc>1?atoi(argv[1]):20;out="/work/answer_polish.json";ifstream f("/task/graph.bin",ios::binary);f.read((char*)a,sizeof(a));start=chrono::steady_clock::now();ifstream in("/work/polish_pool.txt");vector<vector<int>>pool;int m;while(in>>m){vector<int>c(m);for(int&v:c)in>>v;pool.push_back(c);save(c);}for(int r=0;r<=8&&!stopped;r++)for(auto&c:pool){pc=c;fill(removed,removed+64,false);choose(0,r);if(stopped)break;}cerr<<"POLISH DONE checks "<<checks<<" nodes "<<trees<<" best "<<best<<endl;}
