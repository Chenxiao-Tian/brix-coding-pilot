#include <immintrin.h>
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
 vector<int> mapv,core; int sz,words;uint64_t adj[4096][MW];int nodes=0,limit; vector<int> cur,ans;int target;
 void color(uint64_t *p,vector<int>&ord,vector<int>&bound){uint64_t u[MW],q[MW];copy(p,p+words,u);int col=0;bool remain=true;while(remain){col++;copy(u,u+words,q);for(int z=0;z<words;z++)while(q[z]){int v=z*64+__builtin_ctzll(q[z]);ord.push_back(v);bound.push_back(col);u[z]&=~(1ull<<(v&63));q[z]&=~(1ull<<(v&63));for(int t=z;t<words;t++)q[t]&=~adj[v][t];}remain=false;for(int z=0;z<words;z++)remain|=u[z]!=0;}}
 void expand(uint64_t*p){if(++nodes>limit)return;vector<int>ord,bound;ord.reserve(sz);bound.reserve(sz);color(p,ord,bound);for(int i=(int)ord.size()-1;i>=0;i--){if((int)cur.size()+bound[i]<=ans.size())return;int v=ord[i];cur.push_back(v);uint64_t q[MW];bool non=false;for(int z=0;z<words;z++){q[z]=p[z]&adj[v][z];non|=q[z]!=0;}if(non)expand(q);else if(cur.size()>ans.size()){ans=cur;vector<int> cand=core;for(int j:ans)cand.push_back(mapv[j]);save(cand);if(ans.size()>=target)return;}cur.pop_back();p[v>>6]&=~(1ull<<(v&63));if(nodes>limit||ans.size()>=target)return;}}
 vector<int> solve(vector<int> const&p,int lim,int tgt){mapv=p;sz=p.size();words=(sz+63)/64;limit=lim;target=tgt;nodes=0;cur.clear();ans.assign(tgt-1,-1);for(int i=0;i<sz;i++){fill(adj[i],adj[i]+words,0);for(int j=0;j<sz;j++)if(edge(p[i],p[j]))adj[i][j>>6]|=1ull<<(j&63);}uint64_t q[MW];fill(q,q+words,~0ull);if(sz%64)q[words-1]=(1ull<<(sz%64))-1;expand(q);if(ans.size()&&ans[0]<0)return {};vector<int>res;for(int i:ans)res.push_back(p[i]);return res;}
};
static Exact ex;
vector<int> extend(vector<int> c,int limit){uint64_t s[W];fill(s,s+W,~0ull);for(int v:c)for(int z=0;z<W;z++)s[z]&=a[v][z];vector<int>p;for(int z=0;z<W;z++){uint64_t b=s[z];while(b){p.push_back(z*64+__builtin_ctzll(b));b&=b-1;}}while(p.size()>1200){int v=p[rng()%p.size()];c.push_back(v);vector<int>q;for(int u:p)if(edge(u,v))q.push_back(u);p.swap(q);}shuffle(p.begin(),p.end(),rng);ex.core=c;auto r=ex.solve(p,limit,32-c.size());c.insert(c.end(),r.begin(),r.end());save(c);return c;}
static uint16_t bits[4096*256] __attribute__((aligned(64)));static float xx[4096],gg[4096],gp[4096],nx[4096];
static uint64_t amps=0,ampiters=0,amphits=0;static bool normalize_amp=true;
vector<int> common(vector<int> const&seed){uint64_t s[W];fill(s,s+W,~0ull);for(int v:seed)for(int z=0;z<W;z++)s[z]&=a[v][z];vector<int>p;for(int z=0;z<W;z++){uint64_t b=s[z];while(b){p.push_back(z*64+__builtin_ctzll(b));b&=b-1;}}return p;}
vector<int> tops(vector<int>const&p,int take){auto mask=common(p);vector<pair<int,int>>score;score.reserve(mask.size());uint64_t s[W];fill(s,s+W,~0ull);for(int v:p)for(int z=0;z<W;z++)s[z]&=a[v][z];for(int v:mask){int d=0;for(int z=0;z<W;z++)d+=__builtin_popcountll(s[z]&a[v][z]);score.push_back({d,v});}int q=min(take,(int)score.size());partial_sort(score.begin(),score.begin()+q,score.end(),greater<pair<int,int>>());vector<int>res;for(int i=0;i<q;i++)res.push_back(score[i].second);return res;}
int amp(vector<int>const&seed,int sim=0,int variant=0){auto p=common(seed);int n=p.size(),ld=(n+15)/16*16;if(n>4096||n<40)return 0;int kp=32-seed.size();if(sim)shuffle(p.begin(),p.end(),rng);int wd=ld/16;for(int i=0;i<n;i++){uint16_t*row=bits+i*wd;fill(row,row+wd,0);for(int j=0;j<n;j++)row[j>>4]|=(uint16_t)((sim&&i<kp&&j<kp)?i!=j:edge(p[i],p[j]))<<(j&15);}fill(xx,xx+ld,0);fill(gp,gp+ld,0);fill(gg,gg+ld,0);float scale=1/sqrtf(n),mu=0,lambda=kp*scale;int peak=0,peak29=0;amps++;bool hit=false;
 for(int it=0;it<20;it++){float sumg=0,sumg2=0;for(int j=0;j<n;j++){float val=expf(max(-20.f,min(8.f,mu*xx[j]-mu*mu)));gg[j]=val;sumg+=val;sumg2+=val*val;}if(variant!=1){float norm=sqrtf(sumg2/n);for(int j=0;j<n;j++)gg[j]/=norm;sumg/=norm;}float onsager=mu*sumg/n;for(int i=0;i<n;i++){uint16_t*row=bits+i*wd;float sum=0;
#ifdef __AVX512F__
 __m512 z0=_mm512_setzero_ps(),z1=z0,z2=z0,z3=z0;int z=0;for(;z+3<wd;z+=4){z0=_mm512_add_ps(z0,_mm512_maskz_mov_ps(row[z],_mm512_loadu_ps(gg+16*z)));z1=_mm512_add_ps(z1,_mm512_maskz_mov_ps(row[z+1],_mm512_loadu_ps(gg+16*z+16)));z2=_mm512_add_ps(z2,_mm512_maskz_mov_ps(row[z+2],_mm512_loadu_ps(gg+16*z+32)));z3=_mm512_add_ps(z3,_mm512_maskz_mov_ps(row[z+3],_mm512_loadu_ps(gg+16*z+48)));}for(;z<wd;z++)z0=_mm512_add_ps(z0,_mm512_maskz_mov_ps(row[z],_mm512_loadu_ps(gg+16*z)));sum=_mm512_reduce_add_ps(_mm512_add_ps(_mm512_add_ps(z0,z1),_mm512_add_ps(z2,z3)));
#else
 for(int z=0;z<wd;z++){uint16_t b=row[z];while(b){sum+=gg[16*z+__builtin_ctz(b)];b&=b-1;}}
#endif
 nx[i]=(2*sum-sumg+gg[i])*scale-onsager*gp[i];}
 copy(nx,nx+n,xx);copy(gg,gg+ld,gp);mu=variant==0?1.f:min(variant==2?1.2f:2.5f,lambda*expf(mu*mu/2));ampiters++;
 if(it>=6&&(it==8||it==12||it==16||it==19)){vector<int>ind(n);iota(ind.begin(),ind.end(),0);partial_sort(ind.begin(),ind.begin()+128,ind.end(),[](int i,int j){return xx[i]>xx[j];});if(sim){int ov=0,ov29=0;for(int j=0;j<128;j++)ov+=ind[j]<kp;for(int j=0;j<kp;j++)ov29+=ind[j]<kp;peak=max(peak,ov);peak29=max(peak29,ov29);}else{vector<int>q;for(int j=0;j<128;j++)q.push_back(p[ind[j]]);ex.core=seed;auto sol=ex.solve(q,10000,20-seed.size());if(sol.size()>=20-seed.size()){vector<int>c=seed;c.insert(c.end(),sol.begin(),sol.end());c=extend(c,100000);hit=true;if(best>=32)return 1000;}}}
 }
 if(hit)amphits++;if(sim){cerr<<"SIM "<<amps<<" n "<<n<<" lambda "<<lambda<<" peak128 "<<peak<<" peak29 "<<peak29<<endl;}return peak;
}
int main(int argc,char**argv){int sec=argc>1?atoi(argv[1]):40;int mode=argc>2?atoi(argv[2]):0;int sd=argc>3?atoi(argv[3]):7501;int B2=argc>5?atoi(argv[5]):8,B3=argc>6?atoi(argv[6]):4,B4=argc>7?atoi(argv[7]):0;out=argc>4?argv[4]:"/work/answer_amp.json";rng.seed(sd);ifstream f("/task/graph.bin",ios::binary);f.read((char*)a,sizeof(a));start=chrono::steady_clock::now();
#ifdef __AVX512F__
 cerr<<"AVX512 enabled\n";
#endif
 if(mode<=2){int s17=0,s22=0,total=0;while(chrono::duration<double>(chrono::steady_clock::now()-start).count()<sec){vector<int>seed;for(int j=0;j<B2;j++){auto p=common(seed);seed.push_back(p[rng()%p.size()]);}int ov=amp(seed,1,mode);s17+=ov>=17;s22+=ov>=22;total++;}cerr<<"SIMDONE total "<<total<<" >=17 "<<s17<<" >=22 "<<s22<<" iterations "<<ampiters<<endl;}else{vector<int>roots(N);iota(roots.begin(),roots.end(),0);shuffle(roots.begin(),roots.end(),rng);int nr=0;for(int root:roots){auto two=tops({root},B2);for(int v:two){auto three=tops({root,v},B3);for(int w:three){if(B4){auto four=tops({root,v,w},B4);for(int u:four){amp({root,v,w,u},0,mode-3);if(best>=32)return 0;}}else amp({root,v,w},0,mode-3);if(best>=32)return 0;if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>sec)goto done;}}nr++;if(nr%10==0)cerr<<"roots "<<nr<<" amps "<<amps<<" hits "<<amphits<<" best "<<best<<endl;}done:cerr<<"DONE roots "<<nr<<" amps "<<amps<<" hits "<<amphits<<" best "<<best<<" iters "<<ampiters<<endl;}}
