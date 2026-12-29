#pragma once
#include "FarmModel.hpp"
#include <cstring>
#include <limits>

namespace cerrado {
// Stable little-endian V2 snapshot. V1 (26×18) migrates into the expanded map.
inline void PutU32(std::vector<uint8_t>& b,uint32_t x){for(int i=0;i<4;i++)b.push_back(uint8_t(x>>(8*i)));}
inline void PutDouble(std::vector<uint8_t>& b,double d){uint64_t x=0;static_assert(sizeof(d)==sizeof(x));std::memcpy(&x,&d,8);for(int i=0;i<8;i++)b.push_back(uint8_t(x>>(8*i)));}
struct Reader{
    const uint8_t* p;size_t n,pos=0;bool good=true;
    uint8_t u8(){if(pos>=n){good=false;return 0;}return p[pos++];}
    uint32_t u32(){uint32_t x=0;for(int i=0;i<4;i++)x|=uint32_t(u8())<<(i*8);return x;}
    double real(){uint64_t x=0;for(int i=0;i<8;i++)x|=uint64_t(u8())<<(i*8);double d;std::memcpy(&d,&x,8);return d;}
};
inline std::vector<uint8_t> Encode(const Farm& f){
    std::vector<uint8_t>b={'C','R','D','O'};PutU32(b,2);PutU32(b,f.day);
    b.push_back(uint8_t(f.facing));b.push_back(uint8_t(f.inside));b.push_back(uint8_t(f.selected));
    PutDouble(b,f.feet.x);PutDouble(b,f.feet.y);PutDouble(b,f.clock);
    for(int x:{f.inv.seeds,f.inv.wood,f.inv.stone,f.inv.fiber,f.inv.crops,f.inv.coins})PutU32(b,x);
    for(auto& g:f.ground){b.push_back((g.tilled?1:0)|(g.planted?2:0)|(g.wet?4:0));b.push_back(g.growth);b.push_back(uint8_t(g.resource));}
    return b;
}
inline bool Decode(const uint8_t* p,size_t size,Farm& destination){
    Reader r{p,size};Farm f;
    if(r.u8()!='C'||r.u8()!='R'||r.u8()!='D'||r.u8()!='O')return false;
    auto version=r.u32();if(version!=1&&version!=2)return false;
    bool legacy=version==1;
    uint32_t day=r.u32();auto face=r.u8(),inside=r.u8(),selected=r.u8();
    f.feet={r.real(),r.real()};f.clock=r.real();
    if(day<1||day>uint32_t(std::numeric_limits<int>::max())||face>7||inside>1||selected>=uint8_t(Tool::Count)
       ||!std::isfinite(f.feet.x)||!std::isfinite(f.feet.y)||!std::isfinite(f.clock)||f.clock<0||f.clock>=DaySeconds)return false;
    f.day=int(day);f.facing=int(face);f.inside=bool(inside);f.selected=Tool(selected);
    for(int* x:{&f.inv.seeds,&f.inv.wood,&f.inv.stone,&f.inv.fiber,&f.inv.crops,&f.inv.coins}){uint32_t v=r.u32();if(v>100000000)return false;*x=int(v);}
    const auto& resources=legacy?LegacyResources:StartingResources;
    int width=legacy?LegacyWidth:Width,height=legacy?LegacyHeight:Height;
    for(int y=0;y<height;++y)for(int x=0;x<width;++x){
        Cell source{x,y};auto flags=r.u8(),growth=r.u8(),resource=r.u8();
        auto found=std::find_if(resources.begin(),resources.end(),[&](auto entry){return entry.first==source;});
        if(flags>7||growth>2||resource>uint8_t(Resource::Weed)||((flags&2)&&!(flags&1))||(!(flags&2)&&growth!=0))return false;
        if(found!=resources.end()){
            if(flags||growth||(resource!=0&&resource!=uint8_t(found->second)))return false;
            f.at(StartingResources[size_t(found-resources.begin())].first)->resource=Resource(resource);
        }else if(resource!=0)return false;
        if(flags||growth){
            if(legacy){
                // Verify the original field mask; relocate its three northern
                // edge cells to unused cells at the south edge of the new plot.
                for(Cell corner:std::array<Cell,4>{{{0,0},{1,0},{1,1},{0,1}}}){
                    double px=x+corner.x,py=y+corner.y;
                    if(std::hypot((px-13)/6.5,(py-10)/4.3)+std::sin(px*1.7+py)*.08>=1)return false;
                }
            }
            Cell target=legacy&&y<FieldTop?Cell{x,FieldTop+FieldSize-1}:source;
            auto*g=f.at(target);
            if(!g||!g->cultivated||found!=resources.end())return false;
            g->tilled=flags&1;g->planted=flags&2;g->wet=flags&4;g->growth=growth;
        }
    }
    if(!r.good||r.pos!=r.n||!f.passable(f.feet))return false;
    f.clearTransient();destination=f;return true;
}
}
