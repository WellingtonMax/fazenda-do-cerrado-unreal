#include "CerradoWorld.h"
#include "Kismet/GameplayStatics.h"
#include "../Core/FarmCodec.hpp"
using namespace cerrado;
namespace {const TCHAR* SaveSlot=TEXT("Fazenda_UE_v1");}
// The portable codec is covered by tests; Unreal supplies only slot I/O.
bool ACerradoWorld::SaveProgress(){
    UCerradoSave* S=Cast<UCerradoSave>(UGameplayStatics::CreateSaveGameObject(UCerradoSave::StaticClass()));
    if(!S)return false;
    auto Bytes=cerrado::Encode(Farm);S->Data.Append(Bytes.data(),int32(Bytes.size()));
    bool OK=UGameplayStatics::SaveGameToSlot(S,SaveSlot,0);if(!OK)Status=TEXT("Falha ao salvar.");return OK;
}
bool ACerradoWorld::LoadProgress(){
    auto* S=Cast<UCerradoSave>(UGameplayStatics::LoadGameFromSlot(SaveSlot,0));
    if(!S||!cerrado::Decode(S->Data.GetData(),size_t(S->Data.Num()),Farm))return false;
    LastStep=0;Status=TEXT("Partida retomada.");return true;
}
void ACerradoWorld::EndPlay(const EEndPlayReason::Type Reason){if(bAssetsReady&&bDirty)SaveProgress();Super::EndPlay(Reason);}

