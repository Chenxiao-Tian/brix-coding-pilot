#include <algorithm>
#include <sys/file.h>
#include <fcntl.h>
#include <unistd.h>
#include <atomic>
#include <array>
#include <chrono>
#include <cmath>
#include <sstream>
#include <cstdio>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <mutex>
#include <numeric>
#include <random>
#include <string>
#include <thread>
#include <vector>
using namespace std;
constexpr int N=16384,W=N/64;
alignas(64) uint64_t G[N][W];
mutex bestmu,printmu; atomic<int> bestsize(0); atomic<bool> done(false);
auto start=chrono::steady_clock::now();
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
struct RNG{uint64_t x; RNG(uint64_t a):x(a){} uint64_t operator()(){x+=0x9e3779b97f4a7c15ULL;uint64_t z=x;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);} int range(int n){return (*this)()%n;}};
void save(const vector<int>&c, const string&alg, uint64_t step){
 if((int)c.size()<=bestsize.load())return;
 lock_guard<mutex>lk(bestmu);
 if((int)c.size()<=bestsize.load())return;
 int lockfd=open("/work/answer.lock",O_CREAT|O_RDWR,0600);flock(lockfd,LOCK_EX);
 {ifstream existing("/work/answer.json");if(existing){string s((istreambuf_iterator<char>(existing)),{});auto a=s.find("[");auto b=s.find("]");if(a!=string::npos&&b!=string::npos){string t=s.substr(a+1,b-a-1);for(char&ch:t)if(ch==',')ch=' ';istringstream ss(t);int n=0,v;while(ss>>v)n++;if(n>=(int)c.size()){bestsize=max(bestsize.load(),n);if(n>=32)done=true;flock(lockfd,LOCK_UN);close(lockfd);return;}}}}
 for(int i=0;i<(int)c.size();i++)for(int j=0;j<i;j++)if(!(G[c[i]][c[j]/64]>>(c[j]%64)&1)){cerr<<"INVALID"<<endl;abort();}
 bestsize=c.size();
 ofstream f("/work/answer.json");f<<"{\"vertices\":[";for(int i=0;i<(int)c.size();i++)f<<(i?",":"")<<c[i];f<<"],\"index_base\":0}\n";f.close();
 ofstream h("/work/best_history.jsonl",ios::app);h<<"{\"seconds\":"<<elapsed()<<",\"algorithm\":\""<<alg<<"\",\"step\":"<<step<<",\"vertices\":[";for(int i=0;i<(int)c.size();i++)h<<(i?",":"")<<c[i];h<<"]}\n";
 {lock_guard<mutex>p(printmu);cout<<"BEST "<<c.size()<<" "<<alg<<" t="<<elapsed()<<" steps="<<step<<" vertices=";for(int v:c)cout<<v<<",";cout<<endl;}
 if(c.size()>=32)done=true;h.close();flock(lockfd,LOCK_UN);close(lockfd);
}
int randomBit(const uint64_t*b,RNG&r){
 int total=0;for(int i=0;i<W;i++)total+=__builtin_popcountll(b[i]);if(!total)return -1;
 int z=r.range(total);
 for(int i=0;i<W;i++){int ct=__builtin_popcountll(b[i]);if(z<ct){uint64_t x=b[i];while(z--)x&=x-1;return i*64+__builtin_ctzll(x);}z-=ct;}return -1;
}
void masks(const vector<int>&c,uint64_t*z,uint64_t*o){
 for(int i=0;i<W;i++){uint64_t a=~0ULL,b=0;for(int v:c){uint64_t n=G[v][i];b=(b&n)|(a&~n);a&=n;}z[i]=a;o[i]=b;}
 for(int v:c)o[v/64]&=~(1ULL<<(v%64));
}
void zeros(const vector<int>&c,uint64_t*z){for(int i=0;i<W;i++){uint64_t a=~0ULL;for(int v:c)a&=G[v][i];z[i]=a;}}
void grow(vector<int>&c,RNG&r,uint64_t*z){while(true){int v=randomBit(z,r);if(v<0)break;c.push_back(v);for(int w=0;w<W;w++)z[w]&=G[v][w];}}
void dls(int id, double seconds,uint64_t seed,int pd){
 RNG r(seed); vector<int>c;vector<int>pen(N,0),last(N,-1000000);uint64_t z[W],o[W];uint64_t steps=0,restarts=0;int iter=0;double report=0;
 auto choose=[&](uint64_t*b,bool tabu){int best=1e9,ch=-1,tie=0;for(int w=0;w<W;w++){uint64_t x=b[w];while(x){int j=__builtin_ctzll(x),v=w*64+j;x&=x-1;if(tabu&&iter-last[v]<7)continue;int cost=pen[v];if(cost<best){best=cost;ch=v;tie=1;}else if(cost==best&&r.range(++tie)==0)ch=v;}}return ch;};
 c.push_back(r.range(N));
 while(elapsed()<seconds&&!done){
  masks(c,z,o); int noimp=0;
  while(elapsed()<seconds&&!done){
   int v=choose(z,false);
   if(v>=0){c.push_back(v);last[v]=iter;for(int w=0;w<W;w++){o[w]=(o[w]&G[v][w])|(z[w]&~G[v][w]);z[w]&=G[v][w];}for(int a:c)o[a/64]&=~(1ULL<<(a%64));noimp=0;save(c,"dls"+to_string(id),steps);}
   else{v=choose(o,true);if(v<0||noimp++>150)break;int rem=-1;for(int j=0;j<(int)c.size();j++)if(!(G[v][c[j]/64]>>(c[j]%64)&1)){rem=j;break;}if(rem<0)abort();last[c[rem]]=iter;c[rem]=v;masks(c,z,o);}
   iter++;steps++;
  }
  for(int v:c)pen[v]++;
  if(++restarts%pd==0)for(int&v:pen)if(v)v--;
  if(pd>1){int v=c[r.range(c.size())];c.clear();c.push_back(v);}
  else{int v=r.range(N);c.erase(remove_if(c.begin(),c.end(),[&](int a){return !(G[v][a/64]>>(a%64)&1);}),c.end());c.push_back(v);}
  if(elapsed()-report>20){lock_guard<mutex>p(printmu);cout<<"STAT dls"<<id<<" t="<<elapsed()<<" steps="<<steps<<" restarts="<<restarts<<" best="<<bestsize<<endl;report=elapsed();}
 }
}
void ruin(int id,double seconds,uint64_t seed,int lo,int hi){
 RNG r(seed);uint64_t z[W],o[W];vector<int>c;uint64_t steps=0,restarts=0;double report=0;int stagn=0,localbest=0;
 for(int w=0;w<W;w++)z[w]=~0ULL;grow(c,r,z);save(c,"ruin"+to_string(id),steps);
 while(elapsed()<seconds&&!done){
  vector<int>old=c;int rem=lo+r.range(hi-lo+1);rem=min(rem,(int)c.size()-1);
  for(int a=0;a<rem;a++){int j=r.range(c.size());c[j]=c.back();c.pop_back();}
  zeros(c,z);grow(c,r,z);
  for(int s=0;s<8;s++){masks(c,z,o);int v=randomBit(z,r);if(v>=0){c.push_back(v);zeros(c,z);grow(c,r,z);continue;}v=randomBit(o,r);if(v<0)break;int j=0;while(G[v][c[j]/64]>>(c[j]%64)&1)j++;c[j]=v;}
  steps++;save(c,"ruin"+to_string(id),steps);
  if(c.size()<old.size()&&r.range(100)>10)c=move(old);
  if((int)c.size()>localbest){localbest=c.size();stagn=0;}else stagn++;
  if(stagn>2000){c.clear();for(int w=0;w<W;w++)z[w]=~0ULL;grow(c,r,z);localbest=c.size();stagn=0;restarts++;}
  if(elapsed()-report>20){lock_guard<mutex>p(printmu);cout<<"STAT ruin"<<id<<" t="<<elapsed()<<" steps="<<steps<<" restarts="<<restarts<<" current="<<c.size()<<" best="<<bestsize<<endl;report=elapsed();}
 }
}
int main(int argc,char**argv){
 ifstream f("/task/graph.bin",ios::binary);f.read((char*)G,sizeof(G));if(!f){cerr<<"read failed"<<endl;return 1;}
 double seconds=argc>1?stod(argv[1]):500;uint64_t seed=argc>2?stoull(argv[2]):12345;int mode=argc>3?stoi(argv[3]):0;
 ifstream old("/work/answer.json");if(old){string s((istreambuf_iterator<char>(old)),{});auto p=s.find("[");auto q=s.find("]");if(p!=string::npos&&q!=string::npos){vector<int>v;string a=s.substr(p+1,q-p-1);for(char&c:a)if(c==',')c=' ';istringstream ss(a);int x;while(ss>>x)v.push_back(x);bestsize=v.size();}}
 thread a(dls,0,seconds,seed,mode==1?1:7);
 thread b(ruin,1,seconds,seed+77,mode==2?4:6,mode==2?10:12);
 a.join();b.join();cout<<"FINISHED "<<elapsed()<<" best="<<bestsize<<endl;
}
