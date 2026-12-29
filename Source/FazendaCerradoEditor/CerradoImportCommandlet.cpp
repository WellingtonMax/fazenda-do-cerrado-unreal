#include "CerradoImportCommandlet.h"
#include "AssetToolsModule.h"
#include "IAssetTools.h"
#include "Modules/ModuleManager.h"
#include "AssetImportTask.h"
#include "PaperSprite.h"
#include "PaperSpriteFactory.h"
#include "PaperTileSet.h"
#include "PaperTileSetFactory.h"
#include "Engine/Texture2D.h"
#include "Sound/SoundWave.h"
#include "FileHelpers.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "HAL/FileManager.h"
#include "UObject/SavePackage.h"
#include "UObject/UnrealType.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Engine/World.h"

namespace {
bool SaveAsset(UObject* Obj){
    if(!Obj)return false;
    Obj->MarkPackageDirty();UPackage* Package=Obj->GetOutermost();
    FString Path=FPackageName::LongPackageNameToFilename(Package->GetName(),FPackageName::GetAssetPackageExtension());
    IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true);
    FSavePackageArgs Args;Args.TopLevelFlags=RF_Public|RF_Standalone;
    return UPackage::SavePackage(Package,Obj,*Path,Args);
}
// Asset creation path has a package separator, not a local filesystem separator.
template<class T> T* Lookup(const FString& Dir,const FString& Name){
    return LoadObject<T>(nullptr,*(Dir+TEXT("/")+Name+TEXT(".")+Name),nullptr,LOAD_NoWarn);
}
UObject* ImportOne(IAssetTools& Tools,const FString& Path,const FString& Dir,const FString& Name){
    UAssetImportTask* Task=NewObject<UAssetImportTask>();Task->Filename=Path;Task->DestinationPath=Dir;Task->DestinationName=Name;
    Task->bAutomated=true;Task->bReplaceExisting=true;Task->bReplaceExistingSettings=false;Task->bSave=false;
    TArray<UAssetImportTask*> Tasks{Task};Tools.ImportAssetTasks(Tasks);
    return Lookup<UObject>(Dir,Name);
}
}

UCerradoImportCommandlet::UCerradoImportCommandlet(){IsClient=false;IsEditor=true;IsServer=false;LogToConsole=true;}
int32 UCerradoImportCommandlet::Main(const FString& Params){
    FString Root=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("ArtRuntime"));
    FString Json;if(!FFileHelper::LoadFileToString(Json,*(Root/TEXT("manifest.json")))){UE_LOG(LogTemp,Error,TEXT("Manifesto ausente"));return 1;}
    TArray<TSharedPtr<FJsonValue>> Entries;
    TSharedRef<TJsonReader<>> Reader=TJsonReaderFactory<>::Create(Json);
    if(!FJsonSerializer::Deserialize(Reader,Entries))return 2;
    auto& Tools=FModuleManager::LoadModuleChecked<FAssetToolsModule>("AssetTools").Get();
    int32 Imported=0;
    for(const auto& Value:Entries){
        auto E=Value->AsObject();if(!E)return 3;
        FString Name=E->GetStringField(TEXT("name")),File=E->GetStringField(TEXT("file")),Kind=E->GetStringField(TEXT("kind"));
        if(FPaths::GetCleanFilename(File)!=File||Name.IsEmpty())return 4;
        FString Source=Root/File;
        if(!FPaths::FileExists(Source))return 5;
        if(Kind==TEXT("sound")){
            auto* Sound=Cast<USoundWave>(ImportOne(Tools,Source,TEXT("/Game/Cerrado/Audio"),Name));
            if(!Sound||!SaveAsset(Sound)){UE_LOG(LogTemp,Error,TEXT("Falha em %s"),*Name);return 6;}++Imported;continue;
        }
        UTexture2D* Texture=Cast<UTexture2D>(ImportOne(Tools,Source,TEXT("/Game/Cerrado/Textures"),Name));
        if(!Texture){UE_LOG(LogTemp,Error,TEXT("Textura ausente: %s"),*Name);return 7;}
        Texture->Modify();Texture->Filter=TF_Nearest;Texture->LODGroup=TEXTUREGROUP_Pixels2D;
        Texture->CompressionSettings=TC_EditorIcon;Texture->MipGenSettings=TMGS_NoMipmaps;Texture->NeverStream=true;Texture->SRGB=true;Texture->PostEditChange();
        if(!SaveAsset(Texture))return 8;
        if(Kind==TEXT("sprite")){
            auto* Sprite=Lookup<UPaperSprite>(TEXT("/Game/Cerrado/Sprites"),Name);
            if(!Sprite){
                auto* Factory=NewObject<UPaperSpriteFactory>();Factory->InitialTexture=Texture;
                Sprite=Cast<UPaperSprite>(Tools.CreateAsset(Name,TEXT("/Game/Cerrado/Sprites"),UPaperSprite::StaticClass(),Factory));
            }
            if(!Sprite)return 9;
            Sprite->Modify();
            if(auto* Scale=FindFProperty<FFloatProperty>(UPaperSprite::StaticClass(),TEXT("PixelsPerUnrealUnit")))Scale->SetPropertyValue_InContainer(Sprite,1.f);
            // The factory uses the image center; logical foot/hand anchors are in the manifest and renderer.
            Sprite->PostEditChange();
            if(!SaveAsset(Sprite))return 10;
        }else if(Kind==TEXT("tileset")){
            auto* Set=Lookup<UPaperTileSet>(TEXT("/Game/Cerrado/Tilesets"),Name);
            if(!Set){
                auto* Factory=NewObject<UPaperTileSetFactory>();Factory->InitialTexture=Texture;
                Set=Cast<UPaperTileSet>(Tools.CreateAsset(Name,TEXT("/Game/Cerrado/Tilesets"),UPaperTileSet::StaticClass(),Factory));
            }
            if(!Set)return 11;Set->Modify();Set->SetTileSheetTexture(Texture);Set->SetTileSize(FIntPoint(64,64));Set->PostEditChange();
            if(!SaveAsset(Set))return 12;
        }else return 13;
        ++Imported;
    }
    const FString MapName=TEXT("/Game/Maps/Fazenda");
    if(!FPackageName::DoesPackageExist(MapName)){
        UWorld* World=UEditorLoadingAndSavingUtils::NewBlankMap(false);
        if(!World||!UEditorLoadingAndSavingUtils::SaveMap(World,MapName)){UE_LOG(LogTemp,Error,TEXT("Falha ao criar mapa"));return 14;}
    }
    UE_LOG(LogTemp,Display,TEXT("Cerrado: %d entradas importadas. Mapa /Game/Maps/Fazenda."),Imported);
    return Imported==Entries.Num()?0:15;
}
