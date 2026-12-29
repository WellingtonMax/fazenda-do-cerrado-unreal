#pragma once
#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "CerradoImportCommandlet.generated.h"

UCLASS()
class UCerradoImportCommandlet : public UCommandlet
{
    GENERATED_BODY()
public:
    UCerradoImportCommandlet();
    virtual int32 Main(const FString& Params) override;
};
