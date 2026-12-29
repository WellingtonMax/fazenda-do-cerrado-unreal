using UnrealBuildTool;
using System.Collections.Generic;
public class FazendaCerradoTarget : TargetRules
{
    public FazendaCerradoTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        ExtraModuleNames.Add("FazendaCerrado");
    }
}
