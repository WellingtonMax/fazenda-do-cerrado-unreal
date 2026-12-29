#pragma once
#include "FarmModel.hpp"
#include <cstring>
#include <limits>

namespace cerrado {
// Stable little-endian V1 snapshot. Terrain generation is versioned with the codec.
inline void PutU32(std::vector<uint8_t>& b,uint32_t x){for(int i=0;i<4;i++)b.push_back(uint8_t(x>>(8*i)));}
inline void PutDouble(std::vector<uint8_t>& b,double d){uint64_t x=0;static_assert(sizeof(d)==sizeof(x));std::memcpy(&x,&d,8);for(int i=0;i<8;i++)b.push_back(uint8_t(x>>(8*i)));}
struct Reader{
    const uint8_t* p;size_t n,pos=0;bool good=true;
    uint8_t u8(){if(pos>=n){good=false;return 0;}return p[pos++];}
    uint32_t u32(){uint32_t x=0;for(int i=0;i<4;i++)x|=uint32_t(u8())<<(i*8);return x;}
    double real(){uint64_t x=0;for(int i=0;i<8;i++)x|=uint64_t(u8())<<(i*8);double d;std::memcpy(&d,&x,8);return d;}
};
inline std::vector<uint8_t> Encode(const Farm& f){
    std::vector<uint8_t>b={'C','R','D','O'};PutU32(b,1);PutU32(b,f.day);
    b.push_back(uint8_t(f.facing));b.push_back(uint8_t(f.inside));b.push_back(uint8_t(f.selected));
    PutDouble(b,f.feet.x);PutDouble(b,f.feet.y);PutDouble(b,f.clock);
    for(int x:{f.inv.seeds,f.inv.wood,f.inv.stone,f.inv.fiber,f.inv.crops,f.inv.coins})PutU32(b,x);
    for(auto& g:f.ground){b.push_back((g.tilled?1:0)|(g.planted?2:0)|(g.wet?4:0));b.push_back(g.growth);b.push_back(uint8_t(g.resource));}
    return b;
}
inline bool Decode(const uint8_t* p,size_t size,Farm& destination){
    Reader r{p,size};Farm f;
    if(r.u8()!='C'||r.u8()!='R'||r.u8()!='D'||r.u8()!='O'||r.u32()!=1)return false;
    uint32_t day=r.u32();auto face=r.u8(),inside=r.u8(),selected=r.u8();
    f.feet={r.real(),r.real()};f.clock=r.real();
    if(day<1||day>uint32_t(std::numeric_limits<int>::max())||face>7||inside>1||selected>=uint8_t(Tool::Count)
       ||!std::isfinite(f.feet.x)||!std::isfinite(f.feet.y)||!std::isfinite(f.clock)||f.clock<0||f.clock>=DaySeconds)return false;
    f.day=int(day);f.facing=int(face);f.inside=bool(inside);f.selected=Tool(selected);
    for(int* x:{&f.inv.seeds,&f.inv.wood,&f.inv.stone,&f.inv.fiber,&f.inv.crops,&f.inv.coins}){uint32_t v=r.u32();if(v>100000000)return false;*x=int(v);}
    for(auto&g:f.ground){auto flags=r.u8(),growth=r.u8(),resource=r.u8();
        if(flags>7||growth>2||resource>uint8_t(Resource::Weed)||(!g.cultivated&&(flags!=0||growth!=0))||
           ((flags&2)&&!(flags&1))||(!(flags&2)&&growth!=0))return false;
        g.tilled=flags&1;g.planted=flags&2;g.wet=flags&4;g.growth=growth;g.resource=Resource(resource);
    }
    if(!r.good||r.pos!=r.n||!f.passable(f.feet))return false;
    f.clearTransient();destination=f;return true;
}
}
