// List all observed monochromatic binary 3-spaces in canonical order.
#include <iostream>
#include <fstream>
#include <vector>
#include <cstdint>
using namespace std;
constexpr int N=1<<20;
unsigned char data_at[N];
int main(int argc,char **argv) {
    if(argc!=2||!ifstream(argv[1],ios::binary).read((char*)data_at,N)) return 2;
    for(int h=0;h<=1;++h) {
        vector<int> V, paired;
        for(int x=1;x<N;x++) if(data_at[x]==h) V.push_back(x);
        for(int a:V) {
            paired.clear();
            for(int b:V) if(b>a && b<(a^b) && data_at[a^b]==h) paired.push_back(b);
            for(int b:paired) for(int c:paired) {
                if(c<(a^b)||c>=(c^b)||c>=(a^b^c)) continue;
                if(data_at[b^c]==h && data_at[a^b^c]==h)
                    cout<<a<<' '<<b<<' '<<c<<'\n';
            }
        }
    }
}
