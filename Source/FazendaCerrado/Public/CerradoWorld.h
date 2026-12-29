#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/SaveGame.h"
#include "../Core/FarmModel.hpp"
#include "CerradoWorld.generated.h"

class UCameraComponent;
class USceneComponent;
class UPaperSprite;
class UPaperSpriteComponent;
class UPaperTileMapComponent;
class UPaperTileSet;
class USoundBase;
class UTexture2D;

UCLASS()
class FAZENDACERRADO_API UCerradoSave : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY(SaveGame) TArray<uint8> Data;
};

UCLASS()
class FAZENDACERRADO_API ACerradoWorld : public AActor
{
    GENERATED_BODY()
public:
    ACerradoWorld();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    const cerrado::Farm& GetFarm() const { return Farm; }
    FString GetStatus() const { return Status; }
    UTexture2D* GetToolIcon(int Index) const;
    bool SaveProgress();
    bool LoadProgress();
private:
    cerrado::Farm Farm;
    UPROPERTY() TObjectPtr<USceneComponent> Root;
    UPROPERTY() TObjectPtr<UCameraComponent> Camera;
    UPROPERTY() TObjectPtr<UPaperTileMapComponent> Terrain;
    UPROPERTY() TObjectPtr<UPaperTileMapComponent> Interior;
    UPROPERTY() TObjectPtr<UPaperSpriteComponent> Body;
    UPROPERTY() TObjectPtr<UPaperSpriteComponent> Shadow;
    UPROPERTY() TObjectPtr<UPaperSpriteComponent> Hand;
    UPROPERTY() TObjectPtr<UPaperSpriteComponent> Cursor;
    UPROPERTY() TObjectPtr<UPaperSpriteComponent> ExteriorHouse;
    UPROPERTY() TObjectPtr<UPaperSpriteComponent> DoorOutside;
    UPROPERTY() TObjectPtr<UPaperSpriteComponent> DoorInside;
    UPROPERTY() TArray<TObjectPtr<UPaperSpriteComponent>> ExteriorProps;
    UPROPERTY() TArray<TObjectPtr<UPaperSpriteComponent>> InteriorProps;
    UPROPERTY() TArray<TObjectPtr<UPaperSpriteComponent>> Resources;
    UPROPERTY() TArray<TObjectPtr<UPaperSpriteComponent>> Crops;
    UPROPERTY() TMap<FName,TObjectPtr<UPaperSprite>> Sprites;
    UPROPERTY() TMap<FName,TObjectPtr<USoundBase>> Sounds;
    UPROPERTY() TArray<TObjectPtr<UPaperTileSet>> TileSets;
    UPROPERTY() TArray<TObjectPtr<UTexture2D>> ToolIcons;
    FString Status;
    double WalkTime=0,LastStep=0,AutosaveElapsed=0;
    bool bAssetsReady=false;
    bool bDirty=false;
    void LoadAssets();
    UPaperSpriteComponent* NewSprite(FName Name);
    void ShowSprite(UPaperSpriteComponent* Component, FName Asset, cerrado::Vec Anchor,
                    double Depth, FVector2D Size, FVector2D Pivot, float Scale=1.f);
    void BuildWorld();
    void UpdateTile(cerrado::Cell Cell);
    void RefreshGround();
    void RefreshCell(cerrado::Cell Cell);
    void RefreshVisuals();
    void RefreshSceneVisibility();
    void Listen(float Dt);
    void Play(FName Name);
    void SetStatus(cerrado::Result Result);
};

UCLASS()
class FAZENDACERRADO_API ACerradoHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

UCLASS()
class FAZENDACERRADO_API ACerradoGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACerradoGameMode();
    virtual void StartPlay() override;
};
