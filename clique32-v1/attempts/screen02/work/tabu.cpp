#define main oldMain
#include "search.cpp"
#undef main
struct Tabu {
 RNG rng;int id,K;vector<int>C; alignas(64) U b[6][W],in[W];vector<long long> tab; vector<int> pen;long long steps=0;int missing=0,bestMiss=1000,bestSize=0;vector<int>bestC;long long lastImprove=0;int tenure, mode;
 Tabu(int id_,int k,U seed,int m):rng(seed),id(id_),K(k),tab(N),pen(N),mode(m){memset(b,0,sizeof(b));memset(in,0,sizeof(in));}
 int conflicts(int v){int z=0;for(int p=0;p<6;p++)z|=((b[p][v>>6]>>(v&63))&1)<<p;return z;}
 void add(int v){missing+=conflicts(v);C.push_back(v);in[v>>6]|=1ULL<<(v&63);for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=b[p][j]&x;b[p][j]^=x;x=nx;}}}
 void del(int ix){int v=C[ix];missing-=conflicts(v)-1;C[ix]=C.back();C.pop_back();in[v>>6]^=1ULL<<(v&63);for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=~b[p][j]&x;b[p][j]^=x;x=nx;}}}
 void partial(){vector<int>S=C;while(S.size()){int bad=0,mx=0;for(int i=0;i<(int)S.size();i++){int cnt=0;for(int v:S)cnt+=!(A[S[i]][v>>6]>>(v&63)&1);if(cnt>mx){mx=cnt;bad=i;}}if(mx==1)break;S[bad]=S.back();S.pop_back();}if((int)S.size()>bestSize){bestSize=S.size();save(S,id,steps);}}
 void record(){if(missing<bestMiss){bestMiss=missing;bestC=C;lastImprove=steps;ofstream f("/work/dense_"+to_string(id)+".json");f<<"{\"size\":"<<K<<",\"missing\":"<<missing<<",\"vertices\":[";for(int i=0;i<K;i++)f<<(i?",":"")<<C[i];f<<"]}\n";cout<<"DENSE id="<<id<<" K="<<K<<" missing="<<missing<<" t="<<elapsed()<<" steps="<<steps<<endl;partial();}if(missing==0){save(C,id,steps);}}
 void fill(){while((int)C.size()<K){U mask[W];int level=0;for(int j=0;j<W;j++)mask[j]=~in[j];for(int p=5;p>=0;p--){bool exists=false;for(int j=0;j<W;j++)exists|=bool(mask[j]&~b[p][j]);if(exists){for(int j=0;j<W;j++)mask[j]&=~b[p][j];}else{level|=1<<p;for(int j=0;j<W;j++)mask[j]&=b[p][j];}}int v=-1,cnt=0;for(int j=0;j<W;j++){U x=mask[j];while(x){int z=j*64+__builtin_ctzll(x);x&=x-1;if(rng(++cnt)==0)v=z;}}add(v);}}
 void run(int secs){fill();record();long long next=5000000;while(elapsed()<secs && globalBest<32){steps++;int maxin=-1;vector<int>outs;for(int i=0;i<K;i++){if(tab[C[i]]>steps)continue;int d=conflicts(C[i])-1;if(d>maxin){maxin=d;outs.clear();outs.push_back(i);}else if(d==maxin)outs.push_back(i);}if(outs.empty()){for(int i=0;i<K;i++)outs.push_back(i);maxin=conflicts(C[0])-1;}
 U masks[6][W],mask[W];for(int j=0;j<W;j++)mask[j]=~in[j];int level=0;for(int p=5;p>=0;p--){bool exists=false;for(int j=0;j<W;j++)exists|=bool(mask[j]&~b[p][j]);if(exists){for(int j=0;j<W;j++)mask[j]&=~b[p][j];}else{level|=1<<p;for(int j=0;j<W;j++)mask[j]&=b[p][j];}}
 int bv=-1,bi=-1,bd=999,bpen=INT_MAX,cnt=0;
 for(int lev=level;lev<=level+1 && bv<0;lev++){
  for(int j=0;j<W;j++){U x=~in[j];for(int p=0;p<6;p++)x&=(lev>>p&1)?b[p][j]:~b[p][j];while(x){int v=j*64+__builtin_ctzll(x);x&=x-1; if(tab[v]>steps)continue;
   for(int ix:outs){int d=lev-maxin-!(A[v][C[ix]>>6]>>(C[ix]&63)&1);int ps=pen[v]-pen[C[ix]];if(d<bd || (d==bd && ps<bpen)){bd=d;bpen=ps;bv=v;bi=ix;cnt=1;}else if(d==bd&&ps==bpen&&rng(++cnt)==0){bv=v;bi=ix;}}
  }}
 }
 if(bv<0){int ix=rng(K),old=C[ix];del(ix);tab[old]=steps+5;fill();}
 else {int old=C[bi];del(bi);add(bv);tab[old]=steps+tenure+rng(5);if(mode==1)tab[bv]=steps+2;}
 record();
 if(steps%100==0){for(int v:C)pen[v]++;if(steps%1000==0)for(int&p:pen)if(p)p--;}
 if(steps%10000==0){tenure=5+rng(20);int rem=(steps%100000==0)?K:(2+rng(6));while(rem-- &&C.size())del(rng(C.size()));fill();}
 if(steps>=next){cout<<"TABU t="<<elapsed()<<" id="<<id<<" K="<<K<<" step="<<steps<<" miss="<<missing<<" best="<<bestMiss<<" clique="<<bestSize<<endl;next+=5000000;}
 }
 cout<<"TABU DONE id="<<id<<" K="<<K<<" steps="<<steps<<" best_missing="<<bestMiss<<endl;
 }
};
int main(int argc,char**argv){beginTime=chrono::steady_clock::now();ifstream f("/task/graph.bin",ios::binary);f.read((char*)A,sizeof(A));if(!f)return 2;int secs=argc>1?atoi(argv[1]):600;int k=argc>2?atoi(argv[2]):32;int mode=argc>3?atoi(argv[3]):0;U seed=argc>4?strtoull(argv[4],0,10):84298723;
 {ifstream old("/work/answer.json");string s((istreambuf_iterator<char>(old)),{});if(s.size()){auto p=s.find("[");auto e=s.find("]");if(p!=string::npos&&e!=string::npos)globalBest=count(s.begin()+p,s.begin()+e,char(44))+1;}}
 vector<thread> ts;for(int i=0;i<2;i++)ts.emplace_back([=](){Tabu s(i,k-i*2,seed+i*0x9e3779b97f4a7c15ULL,mode);s.tenure=10;s.run(secs);});for(auto&t:ts)t.join();}
