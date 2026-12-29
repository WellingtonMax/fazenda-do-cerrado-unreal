using UnrealBuildTool;
using System.Collections.Generic;
public class FazendaCerradoEditorTarget : TargetRules
{
    public FazendaCerradoEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        ExtraModuleNames.AddRange(new[] {"FazendaCerrado","FazendaCerradoEditor"});
    }
}
