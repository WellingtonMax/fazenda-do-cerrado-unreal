#include "../Source/FazendaCerrado/Core/FarmCodec.hpp"
#include <cassert>
#include <iostream>
#include <set>
using namespace cerrado;
static void Run(Farm& f,double seconds){while(seconds>1e-9){auto dt=std::min(.05,seconds);f.tick(dt);seconds-=dt;}}
static void Finish(Farm& f){Run(f,.9);assert(!f.swing.active);}
static Farm reload(const Farm& f){auto b=Encode(f);Farm fresh;assert(Decode(b.data(),b.size(),fresh));return fresh;}
static Cell plot(Farm& f){for(int y=8;y<13;y++)for(int x=9;x<17;x++){Cell c{x,y};if(f.at(c)->cultivated&&f.passable(Farm::center({x,y-1})))return c;}assert(false);return {};}
static void aim(Farm& f,Cell c){f.feet=Farm::center({c.x,c.y-1});f.facing=0;assert(f.target()==c);}
int main(){
    Farm f;
    std::set<int> variants;
    for(int y=0;y<Height;y++)for(int x=0;x<Width;x++){
        const Cell c{x,y};auto t=f.tile(c);assert(t.set<=2&&t.index>=0&&t.index<48);variants.insert(f.at(c)->variant);
    }
    assert(variants.size()==6);size_t arable=0;for(auto g:f.ground)arable+=g.cultivated;assert(arable>60);
    std::cout<<"Map: "<<Width*Height<<" cells, "<<arable<<" tillable, six variations\n";
    const Vec start{800,480};for(int d=0;d<8;d++){
        f.feet=start;f.move(Dirs[d].x,Dirs[d].y,.05);assert(f.facing==d);assert(std::abs(Farm::dist(f.feet,start)-8.75)<.001);
    }
    f.feet={500,430};for(int i=0;i<100;i++)f.move(0,-1,.05);
    assert(f.feet.y>422&&f.feet.y<=430);assert(!f.passable({400,200}));
    std::cout<<"Movement: 8 directions, normalized speed, house collision\n";
    Cell c=plot(f);aim(f,c);
    f.selected=Tool::Seed;assert(!f.use()&&f.inv.seeds==24);
    f.selected=Tool::Hoe;assert(f.use());Run(f,.45);assert(!f.at(c)->tilled);
    // Save/reload before contact: no ghost action.
    Farm pre=reload(f);assert(!pre.swing.active);Run(pre,1.0);assert(!pre.at(c)->tilled);
    Run(f,.1);assert(f.at(c)->tilled);assert(f.swing.applied);Finish(f);
    assert(!f.use());
    f.selected=Tool::Seed;assert(f.use());Run(f,.55);assert(f.at(c)->planted&&f.inv.seeds==23);
    Farm post=reload(f);assert(!post.swing.active);Run(post,.9);assert(post.inv.seeds==23&&post.at(c)->planted);
    Finish(f);assert(!f.use());f.selected=Tool::Water;assert(f.use());Finish(f);assert(f.at(c)->wet);
    f.advanceDay();assert(f.at(c)->growth==1&&!f.at(c)->wet);
    f.advanceDay();assert(f.at(c)->growth==1);
    assert(f.use());Finish(f);f.advanceDay();assert(f.at(c)->growth==2);
    f.selected=Tool::Sickle;assert(f.use());Finish(f);assert(f.inv.crops==1&&!f.at(c)->planted);
    f.sell();assert(f.inv.coins==12&&f.inv.crops==0);assert(f.buy()&&f.inv.coins==9&&f.inv.seeds==24);
    std::cout<<"Cultivation: one contact, planting, watering, two wet days, harvest and economy\n";
    for(auto p:StartingResources){aim(f,p.first);f.selected=p.second==Resource::Tree?Tool::Axe:p.second==Resource::Rock?Tool::Pickaxe:Tool::Sickle;
        assert(f.use());Finish(f);assert(f.at(p.first)->resource==Resource::None);assert(!f.use());}
    assert(f.inv.wood==9&&f.inv.stone==4&&f.inv.fiber==3);
    std::cout<<"All five tools and seeds: valid targeting, inventory, resource removal\n";
    f.feet={500,430};assert(f.interact());Run(f,.2);assert(!f.inside&&f.doorFrame()>=1);
    auto doorPre=reload(f);assert(!doorPre.inside&&doorPre.doorPhase==0);
    Run(f,.25);assert(f.inside&&f.doorPhase==2);Run(f,.5);assert(f.doorPhase==0&&f.inside);
    assert(!f.passable({139,130}));assert(!f.use());auto room=reload(f);assert(room.inside&&room.passable(room.feet));
    assert(f.interact());Run(f,.9);assert(!f.inside&&f.doorPhase==0&&f.passable(f.feet));
    std::cout<<"Door: open, room transfer, close, exit; furniture and action locks\n";
    f.clock=DaySeconds-.02;int day=f.day;Run(f,.05);assert(f.day==day+1&&f.clock<1);
    auto bytes=Encode(f);Farm dest;assert(Decode(bytes.data(),bytes.size(),dest));assert(Encode(dest)==bytes);
    assert(!Decode(bytes.data(),bytes.size()-1,dest));bytes[4]=99;assert(!Decode(bytes.data(),bytes.size(),dest));
    std::cout<<"Clock and V1 persistence: round trip, malformed rejection, no replay\n";
    std::cout<<"PASS\n";
}
