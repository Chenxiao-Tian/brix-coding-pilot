// Exact, answer-independent verifier. C++17. The planes are trusted public input.
#include <array>
#include <fstream>
#include <iostream>
#include <string>
#include <cstdint>
#include <filesystem>
#include <algorithm>
using namespace std;
constexpr int D=14, N=1<<D;
using Row=array<uint16_t,D>;
static Row a[N]; // map 0 is fixed to zero, omitted from the file
static uint16_t columns[D][N], current[N];
static int seen[N];
int bad(const string &err){cout<<"{\"score\":0,\"error\":\""<<err<<"\"}\n";return 1;}
int main(int argc,char**argv){
    if(argc!=3){cerr<<"usage: ./check planes.txt answer.txt\n";return 2;}
    ifstream planes(argv[1]), ans(argv[2],ios::binary);
    if(!planes){cerr<<"cannot read planes\n";return 2;}
    error_code ec;
    if(!ans||!filesystem::is_regular_file(argv[2],ec))return bad("missing answer file");
    if(filesystem::file_size(argv[2],ec)>2097152||ec)return bad("file size");
    string s;
    for(int i=1;i<N;++i)for(int j=0;j<D;++j){
        if(!(ans>>s)||s.size()!=4)return bad("expected a four-digit word");
        int v=0;
        for(char c:s){
            if('0'<=c&&c<='9')v=v*16+c-'0';
            else if('a'<=c&&c<='f')v=v*16+c-'a'+10;
            else return bad("not lowercase hexadecimal");
        }
        if(v>=N)return bad("word out of range");
        a[i][j]=columns[j][i]=v;
    }
    if(ans>>s)return bad("extra word");
    int matched=0;
    for(int i=1;i<N;++i){
        using Plane=array<int,3>;
        Plane got{},want{};
        for(int k=0;k<2;k++){
            int u,v;
            if(!(planes>>hex>>u>>v)||min(u,v)<1||max(u,v)>=N){
                cerr<<"bad planes\n";return 2;
            }
            int x=0,y=0;
            if(k==0){
                for(int b=0;b<D;++b){
                    if((u>>b)&1)x^=a[i][b];
                    if((v>>b)&1)y^=a[i][b];
                }
            }else{x=u;y=v;}
            Plane p{x,y,x^y};
            sort(p.begin(),p.end());
            (k==0 ? got : want)=p;
        }

        matched+=(got==want);
    }
    // For a nonzero direction the N images must be distinct. Visit all
    // directions in binary reflected Gray order, flipping just one bit.
    int permutations=0;
    for(int k=1;k<N;++k){
        const auto &delta=columns[__builtin_ctz(k)];
        for(int i=0;i<N;++i)current[i]^=delta[i];
        int i=0;
        for(;i<N;++i){
            if(seen[current[i]]==k)break;
            seen[current[i]]=k;
        }
        permutations+=(i==N);
    }
    bool ok=(matched==N-1 && permutations==N-1);
    cout<<"{\"score\":"<<int(ok)<<",\"planes_matched\":"<<matched
        <<",\"permutation_directions\":"<<permutations<<"}\n";
    return !ok;
}
