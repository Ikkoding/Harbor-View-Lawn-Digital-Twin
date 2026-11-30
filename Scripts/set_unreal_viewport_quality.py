"""Set the editor's quality groups for park review without saving project settings."""
import os

import unreal


profile = os.environ.get("HARBOR_VIEWPORT_QUALITY", "Preview")
if profile not in {"Preview", "Cinematic"}:
    raise ValueError(profile)

groups = (
    "ViewDistance", "AntiAliasing", "Shadow", "GlobalIllumination",
    "Reflection", "PostProcess", "Texture", "Effects", "Foliage", "Shading",
)
value = 1 if profile == "Preview" else 4
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for group in groups:
    unreal.SystemLibrary.execute_console_command(world, f"sg.{group}Quality {value}")

unreal.SystemLibrary.execute_console_command(world, f"r.Lumen.HardwareRayTracing {int(profile == 'Cinematic')}")
unreal.SystemLibrary.execute_console_command(world, f"r.Shadow.Virtual.Enable {int(profile == 'Cinematic')}")
print(f"Applied {profile} editor quality to this session")
