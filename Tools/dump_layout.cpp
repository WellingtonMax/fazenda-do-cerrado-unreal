#include "../Source/FazendaCerrado/Core/FarmModel.hpp"
#include <iostream>
using namespace cerrado;
int main(){Farm f;for(int y=0;y<Height;y++)for(int x=0;x<Width;x++){
auto t=f.tile({x,y});std::cout<<x<<" "<<y<<" "<<int(t.set)<<" "<<t.index<<" "<<int(f.at({x,y})->resource)<<"\n";}}
