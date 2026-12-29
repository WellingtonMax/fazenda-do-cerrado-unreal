using UnrealBuildTool;
public class FazendaCerradoEditor : ModuleRules
{
    public FazendaCerradoEditor(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] {"Core","CoreUObject","Engine","UnrealEd","AssetTools","AssetRegistry","Json","Paper2D","Paper2DEditor","FazendaCerrado"});
    }
}
