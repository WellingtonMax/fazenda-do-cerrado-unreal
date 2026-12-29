#include "CerradoWorld.h"
#include "GameFramework/PlayerController.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
using namespace cerrado;
namespace {const TCHAR* ToolLabels[]={TEXT("Enxada"),TEXT("Machado"),TEXT("Picareta"),TEXT("Foice"),TEXT("Regador"),TEXT("Sementes")};}
ACerradoGameMode::ACerradoGameMode(){DefaultPawnClass=nullptr;HUDClass=ACerradoHUD::StaticClass();}
void ACerradoGameMode::StartPlay(){Super::StartPlay();FActorSpawnParameters Params;Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    auto* W=GetWorld()->SpawnActor<ACerradoWorld>(FVector::ZeroVector,FRotator::ZeroRotator,Params);
    if(auto* PC=GetWorld()->GetFirstPlayerController()){PC->SetViewTarget(W);PC->SetInputMode(FInputModeGameOnly());}
}
void ACerradoHUD::DrawHUD(){
    Super::DrawHUD();if(!Canvas)return;
    ACerradoWorld* W=nullptr;for(TActorIterator<ACerradoWorld> It(GetWorld());It;++It){W=*It;break;}if(!W)return;
    const auto& F=W->GetFarm();
    float S=FMath::Min(Canvas->ClipX/960.f,Canvas->ClipY/540.f),OX=(Canvas->ClipX-960*S)*.5f,OY=(Canvas->ClipY-540*S)*.5f;
    auto Rect=[&](FLinearColor C,float X,float Y,float A,float B){DrawRect(C,OX+X*S,OY+Y*S,A*S,B*S);};
    auto Label=[&](FString T,float X,float Y,FLinearColor C=FLinearColor(.96,.90,.78,1)){DrawText(T,C,OX+X*S,OY+Y*S,GEngine->GetSmallFont(),1.3f*S,false);};
    const FLinearColor Dark(.035,.075,.055,.94),Gold(.95,.69,.30,1);
    Rect(Dark,10,8,940,46);
    int Minutes=360+int(F.clock/DaySeconds*1080);
    Label(FString::Printf(TEXT("DIA %02d  |  %02d:%02d   Sementes %d   Madeira %d   Pedra %d   Fibra %d   Colheita %d   $ %d"),F.day,Minutes/60,Minutes%60,F.inv.seeds,F.inv.wood,F.inv.stone,F.inv.fiber,F.inv.crops,F.inv.coins),22,17,Gold);
    Label(W->GetStatus(),22,35);
    Rect(Dark,10,467,940,65);
    for(int i=0;i<6;++i){
        float X=20+i*151;Rect(i==int(F.selected)?Gold:FLinearColor(.14,.22,.15,1),X,474,143,36);
        if(auto* T=W->GetToolIcon(i))DrawTextureSimple(T,OX+(X+2)*S,OY+475*S,33*S/64.f,false);
        Label(FString::Printf(TEXT("%d  %s"),i+1,ToolLabels[i]),X+37,484,i==int(F.selected)?Dark:FLinearColor::White);
    }
    Label(TEXT("WASD mover  |  Espaço usar  |  E porta/dormir  |  N dia  |  V vender  |  B sementes  |  F5/F9 salvar/carregar"),22,515);
}
