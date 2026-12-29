#include "CerradoWorld.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"
#include "PaperTileMapComponent.h"
#include "PaperTileSet.h"
#include "PaperTileLayer.h"
#include "Camera/CameraComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInterface.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "InputCoreTypes.h"
#include "../Core/FarmCodec.hpp"
#include "Sound/SoundBase.h"

using namespace cerrado;
namespace {
const TCHAR* ToolNames[]={TEXT("Hoe"),TEXT("Axe"),TEXT("Pickaxe"),TEXT("Sickle"),TEXT("Water"),TEXT("Seed")};
FVector WorldPos(Vec P,double Depth){return FVector(P.x,Depth,-P.y);}
double DepthFor(double Y){return 20+Y*.1;}
FName Key(const FString& S){return FName(*S);}
template<class T> T* FindAsset(const TCHAR* Folder,const FString& N){
    const FString Path=FString::Printf(TEXT("/Game/Cerrado/%s/%s.%s"),Folder,*N,*N);
    return LoadObject<T>(nullptr,*Path);
}
}
ACerradoWorld::ACerradoWorld(){
    PrimaryActorTick.bCanEverTick=true;
    Root=CreateDefaultSubobject<USceneComponent>(TEXT("Root"));SetRootComponent(Root);
    Camera=CreateDefaultSubobject<UCameraComponent>(TEXT("Orthographic"));Camera->SetupAttachment(Root);
    Camera->ProjectionMode=ECameraProjectionMode::Orthographic;Camera->OrthoWidth=960;
    Camera->SetRelativeRotation(FRotator(0,-90,0));
    Camera->bConstrainAspectRatio=true;Camera->AspectRatio=16.f/9.f;
    Camera->SetRelativeLocation(FVector(800,2400,-480));
    Camera->PostProcessBlendWeight=0;
    Terrain=CreateDefaultSubobject<UPaperTileMapComponent>(TEXT("FarmTileMap"));Terrain->SetupAttachment(Root);
    Interior=CreateDefaultSubobject<UPaperTileMapComponent>(TEXT("InteriorTileMap"));Interior->SetupAttachment(Root);
    Terrain->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Interior->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Body=CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("Character"));Body->SetupAttachment(Root);
    Shadow=CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("CharacterShadow"));Shadow->SetupAttachment(Root);
    Hand=CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("HeldTool"));Hand->SetupAttachment(Root);
    Cursor=CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("TargetTile"));Cursor->SetupAttachment(Root);
    for(auto* C:{Body.Get(),Shadow.Get(),Hand.Get(),Cursor.Get()}) C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}
void ACerradoWorld::LoadAssets(){
    auto Sprite=[&](const FString& N){if(auto* P=FindAsset<UPaperSprite>(TEXT("Sprites"),N))Sprites.Add(Key(N),P);};
    for(int d=0;d<8;++d){Sprite(FString::Printf(TEXT("Idle_%d"),d));for(int k=0;k<4;++k)Sprite(FString::Printf(TEXT("Walk_%d_%d"),d,k));}
    for(int i=1;i<=22;++i)Sprite(FString::Printf(TEXT("HoeSE_%02d"),i));
    for(const TCHAR* N:{TEXT("Shadow"),TEXT("House"),TEXT("Bed"),TEXT("Table"),TEXT("Kitchen"),TEXT("Chest"),TEXT("Shelf"),TEXT("Tree"),TEXT("Rock"),TEXT("Weed"),TEXT("Crop_1"),TEXT("Crop_2"),TEXT("Target")})Sprite(N);
    for(int i=0;i<4;++i)Sprite(FString::Printf(TEXT("Door_%d"),i));
    for(int i=0;i<int(Tool::Count);++i){FString N=FString(TEXT("Tool_"))+ToolNames[i];Sprite(N);ToolIcons.Add(FindAsset<UTexture2D>(TEXT("Textures"),N));}
    for(const TCHAR* N:{TEXT("Terrain"),TEXT("GrassEdge"),TEXT("SoilEdge"),TEXT("InteriorTiles")})TileSets.Add(FindAsset<UPaperTileSet>(TEXT("Tilesets"),N));
    for(const TCHAR* N:{TEXT("StepGrass"),TEXT("StepDirt"),TEXT("StepWood"),TEXT("HoeHit"),TEXT("AxeHit"),TEXT("PickHit"),TEXT("SickleHit"),TEXT("WaterHit"),TEXT("SeedHit"),TEXT("DoorSound")})
        if(auto* S=FindAsset<USoundBase>(TEXT("Audio"),N))Sounds.Add(FName(N),S);
    bAssetsReady=TileSets.Num()==4&&Sprites.Num()==85&&Sounds.Num()==10;
    for(const auto& Set:TileSets)bAssetsReady &= Set!=nullptr;
    if(!bAssetsReady){
        Status=TEXT("Assets ausentes. Execute Setup do projeto antes de jogar.");
        UE_LOG(LogTemp,Error,TEXT("Cerrado: faltam assets gerados. Use Tools/Setup.ps1. Sprites: %d"),Sprites.Num());
    }
}
UPaperSpriteComponent* ACerradoWorld::NewSprite(FName Name){
    auto* C=NewObject<UPaperSpriteComponent>(this,Name);
    AddInstanceComponent(C);C->SetupAttachment(Root);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->RegisterComponent();return C;
}
void ACerradoWorld::ShowSprite(UPaperSpriteComponent* C,FName N,Vec Anchor,double Depth,FVector2D Size,FVector2D Pivot,float Scale){
    if(!C)return;UPaperSprite* P=Sprites.FindRef(N);
    if(!P){C->SetVisibility(false);return;}
    if(C->GetSprite()!=P)C->SetSprite(P);
    Vec Center{Anchor.x+(Size.X*.5-Pivot.X)*Scale,Anchor.y+(Size.Y*.5-Pivot.Y)*Scale};
    C->SetRelativeLocation(WorldPos(Center,Depth));
    C->SetRelativeScale3D(FVector(Scale));
    C->SetTranslucentSortPriority(FMath::RoundToInt(Depth*10));
    C->SetVisibility(true);
}
void ACerradoWorld::BuildWorld(){
    Terrain->CreateNewTileMap(Width,Height,Tile,Tile,1,true);
    Terrain->SetRelativeLocation(WorldPos({32,32},0)-Terrain->GetTileCenterPosition(0,0,0,false));
    Interior->CreateNewTileMap(RoomW,RoomH,Tile,Tile,1,true);
    Interior->SetRelativeLocation(WorldPos({32,32},0)-Interior->GetTileCenterPosition(0,0,0,false));
    for(int y=0;y<RoomH;++y)for(int x=0;x<RoomW;++x){
        FPaperTileInfo Info;Info.TileSet=TileSets[3];Info.PackedTileIndex=(y==0?1:(y==7&&x>=5&&x<=6?2:(x>=4&&x<=7&&y>=3&&y<=5?3:0)));
        Interior->SetTile(x,y,0,Info);
    }
    if(auto* M=LoadObject<UMaterialInterface>(nullptr,TEXT("/Paper2D/TranslucentUnlitSpriteMaterial.TranslucentUnlitSpriteMaterial")))Shadow->SetMaterial(0,M);
    ExteriorHouse=NewSprite(TEXT("House"));DoorOutside=NewSprite(TEXT("ExteriorDoor"));
    DoorInside=NewSprite(TEXT("InteriorDoor"));
    // Shared geometry with Model; interact position explicitly near the exterior doorstep.
    ShowSprite(ExteriorHouse,TEXT("House"),{500,416},DepthFor(416),{480,384},{240,376});
    ShowSprite(DoorOutside,TEXT("Door_0"),{500,340},DepthFor(416)+.5,{46,68},{23,34});
    ShowSprite(DoorInside,TEXT("Door_0"),{384,475},DepthFor(475),{46,68},{23,34},.8);
    struct Prop{const TCHAR*Name;Vec Pos;FVector2D Size;};
    const Prop Furn[]={{TEXT("Bed"),{139,178},{128,100}},{TEXT("Kitchen"),{588,147},{192,82}},
        {TEXT("Shelf"),{373,144},{180,76}},{TEXT("Chest"),{157,370},{104,84}},{TEXT("Table"),{570,326},{110,82}}};
    for(int i=0;i<UE_ARRAY_COUNT(Furn);++i){auto& P=Furn[i];auto* C=NewSprite(Key(FString::Printf(TEXT("Furniture%d"),i)));InteriorProps.Add(C);
        ShowSprite(C,FName(P.Name),P.Pos,DepthFor(P.Pos.y),P.Size,{P.Size.X/2,P.Size.Y-4});}
    Resources.SetNum(Width*Height);Crops.SetNum(Width*Height);
    for(int y=0;y<Height;++y)for(int x=0;x<Width;++x){Cell C{x,y};UpdateTile(C);RefreshCell(C);}
    Terrain->RebuildCollision();Interior->RebuildCollision();
}
void ACerradoWorld::UpdateTile(Cell C){
    if(!Farm.valid(C))return;auto T=Farm.tile(C);FPaperTileInfo Info;Info.TileSet=TileSets[T.set];Info.PackedTileIndex=T.index;
    Terrain->SetTile(C.x,C.y,0,Info);
}
void ACerradoWorld::RefreshCell(Cell C){
    auto* G=Farm.at(C);if(!G)return;int Id=C.y*Width+C.x;Vec P=Farm.center(C);
    if(G->resource!=Resource::None){
        if(!Resources[Id]) Resources[Id]=NewSprite(Key(FString::Printf(TEXT("Resource_%d"),Id)));
        FName N;FVector2D S;
        switch(G->resource){case Resource::Tree:N=TEXT("Tree");S={128,144};break;case Resource::Rock:N=TEXT("Rock");S={64,48};break;default:N=TEXT("Weed");S={52,36};break;}
        ShowSprite(Resources[Id],N,P,DepthFor(P.y),S,{S.X/2,S.Y-4});Resources[Id]->SetVisibility(!Farm.inside);
    }else if(Resources[Id])Resources[Id]->SetVisibility(false);
    if(G->planted&&G->growth){
        if(!Crops[Id])Crops[Id]=NewSprite(Key(FString::Printf(TEXT("Crop_%d"),Id)));
        ShowSprite(Crops[Id],Key(FString::Printf(TEXT("Crop_%d"),G->growth)),P,DepthFor(P.y)-.2,{48,52},{24,46});
        Crops[Id]->SetVisibility(!Farm.inside);
    }else if(Crops[Id])Crops[Id]->SetVisibility(false);
}
void ACerradoWorld::RefreshGround(){
    for(int y=0;y<Height;++y)for(int x=0;x<Width;++x){UpdateTile({x,y});RefreshCell({x,y});}
}
void ACerradoWorld::RefreshSceneVisibility(){
    Terrain->SetVisibility(!Farm.inside);Interior->SetVisibility(Farm.inside);
    ExteriorHouse->SetVisibility(!Farm.inside);
    DoorOutside->SetVisibility(!Farm.inside);DoorInside->SetVisibility(Farm.inside);
    for(auto& C:InteriorProps)C->SetVisibility(Farm.inside);
    for(int i=0;i<Width*Height;++i){
        if(Resources[i])Resources[i]->SetVisibility(!Farm.inside&&Farm.ground[i].resource!=Resource::None);
        if(Crops[i])Crops[i]->SetVisibility(!Farm.inside&&Farm.ground[i].planted&&Farm.ground[i].growth>0);
    }
}
void ACerradoWorld::RefreshVisuals(){
    const Vec P=Farm.feet;const double D=DepthFor(P.y);
    if(!Farm.inside)ShowSprite(DoorOutside,Key(FString::Printf(TEXT("Door_%d"),Farm.doorFrame())),{500,340},DepthFor(416)+.5,{46,68},{23,34});
    else ShowSprite(DoorInside,Key(FString::Printf(TEXT("Door_%d"),Farm.doorFrame())),{384,475},DepthFor(475),{46,68},{23,34},.8);
    const bool Pilot=Farm.swing.active&&Farm.swing.tool==Tool::Hoe&&Farm.swing.facing==1;
    if(Pilot){double T=Farm.swing.elapsed;int Frame=T<cerrado::Farm::Contact?1+FMath::Min(14,int(T/cerrado::Farm::Contact*15)):16+FMath::Min(6,int((T-cerrado::Farm::Contact)/(cerrado::Farm::Duration-cerrado::Farm::Contact)*7));
        ShowSprite(Body,Key(FString::Printf(TEXT("HoeSE_%02d"),Frame)),P,D,{176,184},{64,132});
    }else{
        FName N=Farm.moving?Key(FString::Printf(TEXT("Walk_%d_%d"),Farm.facing,int(WalkTime*9)%4)):Key(FString::Printf(TEXT("Idle_%d"),Farm.facing));
        Vec A=P;if(Farm.swing.active)A.y-=std::sin(Farm.swing.elapsed/cerrado::Farm::Duration*3.14159)*2;
        ShowSprite(Body,N,A,D,{64,96},{32,90});
    }
    ShowSprite(Shadow,TEXT("Shadow"),P,D-.6,{48,20},{24,10},.8);
    if(!Pilot&&Farm.swing.active){
        auto F=Dirs[Farm.swing.facing];double T=Farm.swing.elapsed/cerrado::Farm::Duration;
        Vec A{P.x+F.x*(12+std::sin(T*3.14159)*24),P.y-43+F.y*20+T*27};
        ShowSprite(Hand,Key(FString(TEXT("Tool_"))+ToolNames[int(Farm.swing.tool)]),A,D+(F.y<0?-.3:.3),{64,64},{32,32},.85);
        Hand->SetRelativeRotation(FRotator(-25+100*T,0,0));
    }else Hand->SetVisibility(false);
    if(!Farm.inside&&!Farm.doorPhase){Cell T=Farm.swing.active?Farm.swing.cell:Farm.target();ShowSprite(Cursor,TEXT("Target"),Farm.center(T),1,{64,64},{32,32});}
    else Cursor->SetVisibility(false);
    Vec View=Farm.inside?Vec{384,256}:Vec{std::clamp(P.x,480.0,Width*64.0-480),std::clamp(P.y,270.0,Height*64.0-270)};
    Camera->SetRelativeLocation(WorldPos({std::round(View.x),std::round(View.y)},2400));
}
