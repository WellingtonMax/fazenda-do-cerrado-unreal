#include "CerradoWorld.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "InputCoreTypes.h"
#include "Sound/SoundBase.h"
#include "Engine/Texture2D.h"
using namespace cerrado;
namespace {
const TCHAR* HitSounds[]={TEXT("HoeHit"),TEXT("AxeHit"),TEXT("PickHit"),TEXT("SickleHit"),TEXT("WaterHit"),TEXT("SeedHit")};
}
void ACerradoWorld::BeginPlay(){
    Super::BeginPlay();LoadAssets();if(!bAssetsReady)return;
    LoadProgress();BuildWorld();RefreshSceneVisibility();RefreshVisuals();
    if(auto* PC=GetWorld()->GetFirstPlayerController()){PC->SetViewTarget(this);PC->bShowMouseCursor=false;}
    if(Status.IsEmpty())Status=TEXT("Bem-vindo à Fazenda do Cerrado.");
}
void ACerradoWorld::Listen(float Dt){
    auto* PC=GetWorld()->GetFirstPlayerController();if(!PC)return;
    auto Press=[&](FKey K){return PC->WasInputKeyJustPressed(K);};
    auto Down=[&](FKey K){return PC->IsInputKeyDown(K);};
    int DX=int(Down(EKeys::D)||Down(EKeys::Right))-int(Down(EKeys::A)||Down(EKeys::Left));
    int DY=int(Down(EKeys::S)||Down(EKeys::Down))-int(Down(EKeys::W)||Down(EKeys::Up));
    const FKey Slots[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six};
    if(!Farm.swing.active&&!Farm.doorPhase) for(int i=0;i<6;++i)if(Press(Slots[i]))Farm.selected=Tool(i);
    Farm.move(DX,DY,Dt);
    if(Press(EKeys::SpaceBar)||Press(EKeys::LeftMouseButton)){if(Farm.use())bDirty=true;else SetStatus(Farm.last);}
    if(Press(EKeys::E)){
        if(Farm.interact()){Play(TEXT("DoorSound"));bDirty=true;}
        else if(Farm.inside&&Farm.dist(Farm.feet,{139,178})<90&&!Farm.doorPhase){
            Farm.advanceDay();RefreshGround();Status=TEXT("Dormiu. Um novo dia começa.");bDirty=true;
        }else Status=TEXT("Aproxime-se da porta ou da cama.");
    }
    if(Press(EKeys::N)&&!Farm.swing.active&&!Farm.doorPhase){Farm.advanceDay();RefreshGround();Status=TEXT("Novo dia.");bDirty=true;}
    if(Press(EKeys::V)&&!Farm.swing.active&&!Farm.doorPhase){Farm.sell();Status=TEXT("Colheita vendida.");bDirty=true;}
    if(Press(EKeys::B)&&!Farm.swing.active&&!Farm.doorPhase){Status=Farm.buy()?TEXT("Uma semente comprada."):TEXT("Faltam moedas.");bDirty=true;}
    if(Press(EKeys::F5))SaveProgress();
    if(Press(EKeys::F9)){if(LoadProgress()){RefreshGround();RefreshSceneVisibility();}LastStep=0;}
}
void ACerradoWorld::Tick(float Dt){
    Super::Tick(Dt);if(!bAssetsReady)return;
    const bool WasMoving=Farm.moving;const bool WasInside=Farm.inside;const int OldDay=Farm.day;const int OldDoor=Farm.doorPhase;
    Listen(Dt);bool Pending=Farm.swing.active&&!Farm.swing.applied;auto SwingCopy=Farm.swing;
    Farm.tick(Dt);
    if(Pending&&(Farm.swing.applied||!Farm.swing.active)){
        if(Farm.last!=Result::ProtectedTree&&Farm.last!=Result::Invalid&&Farm.last!=Result::OutOfSeeds){
            UpdateTile(SwingCopy.cell);RefreshCell(SwingCopy.cell);Play(FName(HitSounds[int(SwingCopy.tool)]));bDirty=true;
        }
        SetStatus(Farm.last);
    }
    if(Farm.day!=OldDay){RefreshGround();bDirty=true;}
    if(Farm.inside!=WasInside){RefreshSceneVisibility();Play(TEXT("DoorSound"));bDirty=true;}
    if(OldDoor&&Farm.doorPhase==0){SaveProgress();bDirty=false;}
    if(Farm.moving){
        WalkTime+=Dt;bDirty=true;
        if(Farm.stepDistance-LastStep>=30){LastStep=Farm.stepDistance;auto* G=Farm.at(Farm.cellAt(Farm.feet));
            Play(Farm.inside?TEXT("StepWood"):G&&G->grass==15?TEXT("StepGrass"):TEXT("StepDirt"));}
    }else {WalkTime=0;if(WasMoving)bDirty=true;}
    AutosaveElapsed+=Dt;bDirty=true;
    if(bDirty&&AutosaveElapsed>=6&&!Farm.swing.active&&!Farm.doorPhase){SaveProgress();bDirty=false;AutosaveElapsed=0;}
    RefreshVisuals();
}
void ACerradoWorld::Play(FName N){if(USoundBase* S=Sounds.FindRef(N))UGameplayStatics::PlaySound2D(this,S,.65f);}
UTexture2D* ACerradoWorld::GetToolIcon(int Index)const{return ToolIcons.IsValidIndex(Index)?ToolIcons[Index].Get():nullptr;}
void ACerradoWorld::SetStatus(Result R){
    switch(R){case Result::Tilled:Status=TEXT("Terra cavada.");break;case Result::Planted:Status=TEXT("Semente plantada.");break;
    case Result::Watered:Status=TEXT("Solo regado.");break;case Result::ProtectedTree:Status=TEXT("Árvore viva: não pode cortar.");break;case Result::Stone:Status=TEXT("+2 pedra");break;
    case Result::Fiber:Status=TEXT("+1 fibra");break;case Result::Harvested:Status=TEXT("+1 colheita");break;
    case Result::OutOfSeeds:Status=TEXT("Sem sementes.");break;default:Status=TEXT("Não é possível usar esta ferramenta aqui.");break;}
}
