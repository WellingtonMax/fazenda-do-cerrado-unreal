#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <string_view>
#include <vector>
#include <utility>

// Pure C++ domain model: no Engine, UI or I/O dependencies.
// All positions are logical pixels, +X east and +Y south.
namespace cerrado {
constexpr int Tile=64, Width=36, Height=34, RoomW=12, RoomH=8;
constexpr int LegacyWidth=26, LegacyHeight=18;
// Exactly 23×23 freely cultivable cells, plus a transition border.
constexpr int FieldLeft=7, FieldTop=7, FieldSize=23;
constexpr double DaySeconds=1200.0;
struct Cell { int x=0,y=0; bool operator==(const Cell& b) const {return x==b.x&&y==b.y;} };
struct Vec { double x=0,y=0; };
constexpr std::array<Cell,8> Dirs={{{0,1},{1,1},{1,0},{1,-1},{0,-1},{-1,-1},{-1,0},{-1,1}}};
enum class Tool:uint8_t{Hoe,Axe,Pickaxe,Sickle,Water,Seed,Count};
enum class Resource:uint8_t{None,Tree,Rock,Weed};
enum class Result:uint8_t{None,Tilled,Planted,Watered,Wood,Stone,Fiber,Harvested,Invalid,OutOfSeeds};
struct Ground { uint8_t soil=0,grass=0,variant=0; bool cultivated=false, tilled=false, planted=false, wet=false; uint8_t growth=0; Resource resource=Resource::None; };
struct TileRef { uint8_t set=0; int index=0; };
struct Inventory {int seeds=24,wood=0,stone=0,fiber=0,crops=0,coins=0;};
struct Swing { bool active=false, applied=false; double elapsed=0; Tool tool=Tool::Hoe; Cell cell{}; int facing=0; };
struct Rect {double l,t,r,b; bool has(Vec p,double rad=0)const {return p.x>=l-rad&&p.x<=r+rad&&p.y>=t-rad&&p.y<=b+rad;}};
constexpr Rect House{282,54,714,412};
constexpr Vec OutsideDoor{500,430}, InsideDoor{384,443};
constexpr std::array<Rect,5> Furniture={{{75,85,203,178},{492,70,684,147},{278,76,467,144},{100,287,213,370},{505,235,635,326}}};
constexpr std::array<std::pair<Cell,Resource>,8> LegacyResources={{{{3,8},Resource::Tree},{{4,13},Resource::Tree},{{21,6},Resource::Tree},{{21,10},Resource::Rock},{{17,14},Resource::Rock},{{8,14},Resource::Weed},{{5,10},Resource::Weed},{{20,13},Resource::Weed}}};
constexpr std::array<std::pair<Cell,Resource>,8> StartingResources={{{{3,8},Resource::Tree},{{4,13},Resource::Tree},{{21,6},Resource::Tree},{{31,10},Resource::Rock},{{31,22},Resource::Rock},{{8,31},Resource::Weed},{{5,10},Resource::Weed},{{32,13},Resource::Weed}}};
struct Farm {
  std::array<Ground,Width*Height> ground{};
  Vec feet{800,480}; int facing=0,day=1;
  Inventory inv{}; Tool selected=Tool::Hoe; Swing swing{};
  bool inside=false, moving=false;
  double clock=0,stepDistance=0,doorElapsed=0;
  // 0 idle; 1 opening; 2 closing. Move and tools locked through transition.
  int doorPhase=0; bool doorGoingIn=false;
  Result last=Result::None;
  Farm(){resetTerrain();}
  static bool valid(Cell c){return c.x>=0&&c.y>=0&&c.x<Width&&c.y<Height;}
  Ground* at(Cell c){return valid(c)?&ground[c.y*Width+c.x]:nullptr;}
  const Ground* at(Cell c)const{return valid(c)?&ground[c.y*Width+c.x]:nullptr;}
  static Cell cellAt(Vec p){return {int(std::floor(p.x/Tile)),int(std::floor(p.y/Tile))};}
  static Vec center(Cell c){return {double(c.x*Tile+32),double(c.y*Tile+32)};}
  static double dist(Vec a,Vec b){return std::hypot(a.x-b.x,a.y-b.y);}
  Cell target()const{Cell c=cellAt(feet);auto d=Dirs[facing];return {c.x+d.x,c.y+d.y};}
  void resetTerrain(){
    const std::array<Cell,4> corners={{{0,0},{1,0},{1,1},{0,1}}};
    for(int y=0;y<Height;y++)for(int x=0;x<Width;x++){
      Ground g; for(int i=0;i<4;i++){
        double px=x+corners[i].x,py=y+corners[i].y;
        double dx=std::max({double(FieldLeft)-px,px-(FieldLeft+FieldSize),0.0});
        double dy=std::max({double(FieldTop)-py,py-(FieldTop+FieldSize),0.0});
        if(dx==0&&dy==0)g.soil|=1<<i;
        else if(std::hypot(dx,dy)>2.0 && !(std::abs(py-7)<1.6&&px<13) && !(px>=4&&px<=11&&py<7))g.grass|=1<<i;
      }
      g.variant=uint8_t((uint32_t(x)*73856093u ^ uint32_t(y)*19349663u)%6);
      g.cultivated=g.soil==15; ground[y*Width+x]=g;
    }
    for(auto r:StartingResources)if(auto*g=at(r.first)){g->resource=r.second;g->cultivated=false;}
  }
  TileRef tile(Cell c)const{
    auto*g=at(c);if(!g)return {};
    if(g->cultivated){int state=2+(g->planted?2:g->tilled?1:0)+(g->wet?3:0);return {0,g->variant*8+state};}
    if(!g->soil&&(g->grass==0||g->grass==15))return {0,g->variant*8+(g->grass==15)};
    int mask=std::max(g->soil,g->grass);return {uint8_t(g->soil?2:1),(mask%4)+4*((mask>>2)+4*(g->variant%3))};
  }
  bool passable(Vec p)const{
    double maxX=(inside?RoomW:Width)*Tile,maxY=(inside?RoomH:Height)*Tile;
    if(p.x<20||p.y<(inside?72:20)||p.x>maxX-20||p.y>maxY-20)return false;
    if(inside){for(Rect r:Furniture)if(r.has(p,10))return false;return true;}
    if(House.has(p,10))return false;
    for(int y=std::max(0,cellAt(p).y-1);y<std::min(Height,cellAt(p).y+2);y++)
      for(int x=std::max(0,cellAt(p).x-1);x<std::min(Width,cellAt(p).x+2);x++){
        auto*g=at({x,y});if(g&&g->resource==Resource::Tree&&dist(p,center({x,y}))<26)return false;
        if(g&&g->resource==Resource::Rock&&dist(p,center({x,y}))<25)return false;
      }
    return true;
  }
  void move(int dx,int dy,double dt){
    moving=false; if(swing.active||doorPhase||(!dx&&!dy))return;
    dx=(dx>0)-(dx<0);dy=(dy>0)-(dy<0);
    for(int i=0;i<8;i++)if(Dirs[i]==Cell{dx,dy})facing=i;
    auto norm=std::hypot(double(dx),double(dy));double length=175*std::clamp(dt,0.0,.05);
    Vec old=feet, next{feet.x+dx*length/norm,feet.y+dy*length/norm};
    if(passable({next.x,feet.y}))feet.x=next.x;
    if(passable({feet.x,next.y}))feet.y=next.y;
    double d=dist(old,feet);moving=d>.01;stepDistance+=d;
  }
  Result allowed(Tool tool,Cell c)const{
    if(inside)return Result::Invalid;
    auto*g=at(c);if(!g)return Result::Invalid;
    if(tool==Tool::Axe)return g->resource==Resource::Tree?Result::Wood:Result::Invalid;
    if(tool==Tool::Pickaxe)return g->resource==Resource::Rock?Result::Stone:Result::Invalid;
    if(tool==Tool::Sickle){
      if(g->resource==Resource::Weed)return Result::Fiber;
      return g->planted&&g->growth>=2?Result::Harvested:Result::Invalid;
    }
    if(!g->cultivated||g->resource!=Resource::None)return Result::Invalid;
    // Repeat the hoe swing on prepared ground. Planted crops are protected;
    // repeated hoe use never resets watering, consumes seeds or advances growth.
    if(tool==Tool::Hoe)return !g->planted?Result::Tilled:Result::Invalid;
    if(tool==Tool::Water)return !g->wet?Result::Watered:Result::Invalid;
    if(tool==Tool::Seed)return !g->tilled||g->planted?Result::Invalid:inv.seeds?Result::Planted:Result::OutOfSeeds;
    return Result::Invalid;
  }
  Result apply(Tool tool,Cell c){
    auto r=allowed(tool,c);auto*g=at(c);
    switch(r){
      case Result::Tilled:g->tilled=true;break;
      case Result::Planted:g->planted=true;g->growth=0;--inv.seeds;break;
      case Result::Watered:g->wet=true;break;
      case Result::Wood:g->resource=Resource::None;inv.wood+=3;break;
      case Result::Stone:g->resource=Resource::None;inv.stone+=2;break;
      case Result::Fiber:g->resource=Resource::None;++inv.fiber;break;
      case Result::Harvested:g->planted=false;g->growth=0;g->tilled=true;++inv.crops;break;
      default:break;
    }
    return last=r;
  }
  bool use(){
    if(swing.active||doorPhase||inside)return false;
    Cell c=target();auto r=allowed(selected,c);
    if(r==Result::Invalid||r==Result::OutOfSeeds){last=r;return false;}
    swing={true,false,0,selected,c,facing};moving=false;return true;
  }
  static constexpr double Contact=.50, Duration=.80;
  void advanceDay(){
    ++day;clock=0;
    for(auto&g:ground){if(g.planted&&g.wet)g.growth=uint8_t(std::min(2,int(g.growth)+1));g.wet=false;}
  }
  void sell(){inv.coins+=inv.crops*12;inv.crops=0;}
  bool buy(){if(inv.coins<3)return false;inv.coins-=3;++inv.seeds;return true;}
  bool interact(){
    if(swing.active||doorPhase)return false;
    if(dist(feet,inside?InsideDoor:OutsideDoor)>58)return false;
    doorPhase=1;doorElapsed=0;doorGoingIn=!inside;moving=false;return true;
  }
  void tick(double dt){
    dt=std::clamp(dt,0.0,.25);
    clock+=dt;if(clock>=DaySeconds)advanceDay();
    if(swing.active){swing.elapsed+=dt;
      if(!swing.applied&&swing.elapsed>=Contact){apply(swing.tool,swing.cell);swing.applied=true;}
      if(swing.elapsed>=Duration)swing={};
    }
    if(doorPhase){
      doorElapsed+=dt;
      if(doorElapsed>=.40){doorElapsed=0;if(doorPhase==1){inside=doorGoingIn;feet=inside?InsideDoor:OutsideDoor;facing=inside?4:0;doorPhase=2;}else doorPhase=0;}
    }
  }
  int doorFrame()const{
    if(!doorPhase)return 0;
    int f=std::min(3,int(doorElapsed/.10));return doorPhase==1?f:3-f;
  }
  void clearTransient(){swing={};doorPhase=0;doorElapsed=0;moving=false;last=Result::None;stepDistance=0;}
};
}
