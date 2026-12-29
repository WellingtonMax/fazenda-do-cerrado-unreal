"""Check the engine's installed version without launching Unreal."""
import json
import sys
from pathlib import Path


def check(engine_root: Path, project: Path) -> str:
    expected = json.loads(project.read_text(encoding="utf-8"))["EngineAssociation"]
    version = json.loads((engine_root / "Engine/Build/Build.version").read_text(encoding="utf-8-sig"))
    actual = f"{version['MajorVersion']}.{version['MinorVersion']}"
    if actual != expected:
        raise ValueError(f"Engine {actual} encontrada. Este projeto requer Unreal {expected}.x.")
    return f"{actual}.{version['PatchVersion']}"


if __name__ == "__main__":
    try:
        print(f"Unreal {check(Path(sys.argv[1]), Path(sys.argv[2]))} conferido.")
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
