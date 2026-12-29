using UnrealBuildTool;
public class FazendaCerrado : ModuleRules
{
    public FazendaCerrado(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {"Core","CoreUObject","Engine","InputCore","Paper2D"});
        PrivateDependencyModuleNames.AddRange(new[] {"Slate","SlateCore"});
    }
}
