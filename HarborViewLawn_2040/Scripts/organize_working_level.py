"""Install the approved Outliner organization and independently editable source parts."""
import json
import os
from pathlib import Path
import unreal

base = Path(__file__).resolve().parent
source = Path(os.environ["HARBOR_SPLIT_DIR"])
os.environ["HARBOR_GROUPED_EXPORT"] = str(source)
helpers = {"__name__":"harbor_import_helpers"}
exec((base/"build_unreal_2040.py").read_text(encoding="utf-8-sig").rsplit("\nbuild()",1)[0], helpers)
root = "HarborViewLawn_2040/"
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().split(".")[0] == helpers["LEVEL"]
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing = {a.get_actor_label():a for a in actors.get_all_level_actors()}
folders = {
    "Terrain":"Environment/Terrain", "PathsAndShoreline":"Environment/Paths & Shoreline",
    "Trees":"Environment/Vegetation","Understory":"Environment/Vegetation","EastRiver":"Environment/East River",
    "BuiltContext":"Environment/Manhattan Skyline","ManhattanSkyline":"Environment/Manhattan Skyline",
    "PicnicRental":"Interventions/Picnic Rental & Food Stand","WayfindingAndLandmark":"Interventions/Wayfinding & Landmark",
    "PlaygroundAndRailings":"Environment/Paths & Shoreline","ExistingProxies":"Characters/People",
    "Fixtures":"Lighting/Nighttime","HV_Sun":"Lighting/Daylight","HV_SkyLight":"Lighting/Daylight","HV_SkyAtmosphere":"Lighting/Daylight",
}
metadata = json.loads((source/"split.json").read_text())
unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 0")
try:
    for name,item in metadata["groups"].items():
        if name.startswith("Furniture_"):
            folder,package="Interventions/Movable Furniture","Interventions/MovableFurniture"
        elif name.startswith("Dog_"):
            folder,package="Characters/Dogs","Characters/Dogs"
        elif name.startswith("Goose_"):
            folder,package="Characters/Geese","Characters/Geese"
        elif name=="String_Lights":
            folder,package="Lighting/Nighttime","Lighting/Nighttime"
        elif name=="Food_Stand":
            folder,package="Interventions/Picnic Rental & Food Stand","Interventions/PicnicRentalAndFoodStand"
        else:
            folder,package="Interventions/Dog Park & Wildlife Habitat","Interventions/DogParkAndWildlifeHabitat"
        mesh=helpers["import_group"](package,{"file":name+".fbx"})
        x,y,z=item["pivot"]
        obj=existing.get(name)
        if not obj:
            obj=actors.spawn_actor_from_object(mesh,unreal.Vector(100*x,-100*y,100*z),unreal.Rotator())
            assert obj
            obj.set_actor_label(name)
        obj.set_folder_path(root+folder)
finally:
    unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 1")
for label,obj in existing.items():
    folder = folders.get(label)
    if label.startswith("CAM_"): folder="Cinematics/Camera Actors"
    if label.startswith("HV_WaterfrontPreview"): folder="Lighting/Nighttime"
    if folder: obj.set_folder_path(root+folder)
for folder in ("Lighting/Golden Hour","Cinematics/Future Sequences","Characters/Birds & Squirrels","Materials","Blueprints","Scripts","Documentation"):
    label="Folder Guide - "+folder.rsplit("/",1)[-1]
    a=existing.get(label) or actors.spawn_actor_from_class(unreal.TargetPoint,unreal.Vector(),unreal.Rotator())
    a.set_actor_label(label)
    a.set_folder_path(root+folder)
    a.set_editor_property("is_editor_only_actor",True)
for name in ["FoodAndMovableFurniture","DogParkAndWildlifeHabitat"]:
    if name in existing: actors.destroy_actor(existing[name])
dirty=[p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if p.get_name().startswith("/Game/HarborViewLawn_2040/") and "GeometryPilot" not in p.get_name()]
if dirty: assert unreal.EditorLoadingAndSavingUtils.save_packages(dirty,True)
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("Installed",len(metadata["groups"]),"source parts")
