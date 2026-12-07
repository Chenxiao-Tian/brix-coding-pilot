#define main oldMain
#include "search.cpp"
#undef main
struct State {
 vector<int>C;alignas(64)U b[6][W],zero[W];int available;
 State(){memset(b,0,sizeof(b));for(int j=0;j<W;j++)zero[j]=~0ULL;available=N;}
 void add(int v){C.push_back(v);available=0;for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=b[p][j]&x;b[p][j]^=x;x=nx;}U z=~(b[0][j]|b[1][j]|b[2][j]|b[3][j]|b[4][j]|b[5][j]);zero[j]=z;available+=__builtin_popcountll(z);}}
 void del(int ix){int v=C[ix];C[ix]=C.back();C.pop_back();available=0;for(int j=0;j<W;j++){U x=~A[v][j];for(int p=0;p<6;p++){U nx=~b[p][j]&x;b[p][j]^=x;x=nx;}U z=~(b[0][j]|b[1][j]|b[2][j]|b[3][j]|b[4][j]|b[5][j]);zero[j]=z;available+=__builtin_popcountll(z);}}
 int pick(RNG&r){int ix=r(available);for(int j=0;j<W;j++){int cnt=__builtin_popcountll(zero[j]);if(ix>=cnt){ix-=cnt;continue;}U x=zero[j];while(ix--)x&=x-1;return j*64+__builtin_ctzll(x);}abort();}
};
struct PT {
 static const int R=16;
 unique_ptr<State>s[R]; RNG rng;int id,best=0;double beta[R],pa[R][64],pd[R][64],energy[64];long long ev=0,rounds=0,swaps=0,hist[64]={0};
 PT(int i,U seed):rng(seed),id(i){double h=log(double(N-32)/32);for(int z=0;z<64;z++)energy[z]=h*z-log(2.0)*z*(z-1)/2;
  for(int a=0;a<R;a++){s[a]=make_unique<State>();beta[a]=0.45+0.04*a;for(int z=0;z<64;z++){pa[a][z]=min(1.,exp(-beta[a]*(h-z*log(2.))));pd[a][z]=min(1.,exp(beta[a]*(h-(z-1)*log(2.))));}}
 }
 void run(int secs){long long next=10000000;while(elapsed()<secs&&globalBest<32){rounds++;
  for(int a=0;a<R;a++){State&v=*s[a];double t=0.;while(true){int n=v.C.size();double ar=v.available*pa[a][n],dr=n*pd[a][n],rate=ar+dr;t+=-log(max(rng.real(),1e-16))/rate;if(t>=0.5)break;if(rng.real()*rate<ar){v.add(v.pick(rng));}else{v.del(rng(n));}ev++;if((int)v.C.size()>best){best=v.C.size();save(v.C,id,ev);}if(best>=32)break;}
  if(best>=32)break;
  }
  for(int a=rounds%2;a<R-1;a+=2){double x=(beta[a]-beta[a+1])*(energy[s[a]->C.size()]-energy[s[a+1]->C.size()]);if(x>=0||rng.real()<exp(x)){swap(s[a],s[a+1]);swaps++;}}
  hist[s[R-1]->C.size()]++;
  if(ev>=next){lock_guard<mutex>l(bestMutex);cout<<"PT t="<<elapsed()<<" id="<<id<<" events="<<ev<<" rounds="<<rounds<<" swaps="<<swaps<<" best="<<best<<" sizes=";for(int a=0;a<R;a++)cout<<s[a]->C.size()<<char(44);cout<<endl;next+=10000000;}
 }
 lock_guard<mutex>l(bestMutex);cout<<"PT DONE id="<<id<<" events="<<ev<<" rounds="<<rounds<<" swaps="<<swaps<<" best="<<best<<" hist ";for(int j=0;j<64;j++)if(hist[j])cout<<j<<char(58)<<hist[j]<<char(32);cout<<endl;
 }
};
int main(int argc,char**argv){beginTime=chrono::steady_clock::now();ifstream f("/task/graph.bin",ios::binary);f.read((char*)A,sizeof(A));if(!f)return 2;int secs=argc>1?atoi(argv[1]):600;U seed=argc>2?strtoull(argv[2],0,10):968354211;
 {ifstream old("/work/answer.json");string s((istreambuf_iterator<char>(old)),{});if(s.size()){auto p=s.find("[");auto e=s.find("]");if(p!=string::npos&&e!=string::npos)globalBest=count(s.begin()+p,s.begin()+e,char(44))+1;}}
 thread a([=](){PT s(0,seed);s.run(secs);}),b([=](){PT s(1,seed+0x9e3779b97f4a7c15ULL);s.run(secs);});a.join();b.join();return 0;}
