"""Update the 2040 map with shared textured visitor meshes and natural surface variations."""
import json
import os
from pathlib import Path
import unreal

directory=Path(os.environ["HARBOR_VISITORS"])
root="/Game/HarborViewLawn_2040"
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().split(".")[0]==root+"/Maps/HarborViewLawn_2040"
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
meshes={}
for name in ("Visitor_relaxed","Visitor_thoughtful","Cycles"):
    folder=root+"/Characters/People/"+name
    task=unreal.AssetImportTask()
    task.filename=str(directory/(name+(".fbx" if name=="Cycles" else ".glb")))
    task.destination_path=folder
    task.automated=True
    task.save=True
    found=[unreal.load_asset(p) for p in unreal.EditorAssetLibrary.list_assets(folder) if str(p).endswith("."+name)]
    if not found:
        if name=="Cycles":
            ui=unreal.FbxImportUI()
            ui.automated_import_should_detect_type=False
            ui.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
            ui.static_mesh_import_data.combine_meshes=True
            ui.static_mesh_import_data.convert_scene_unit=True
            ui.static_mesh_import_data.auto_generate_collision=False
            ui.static_mesh_import_data.generate_lightmap_u_vs=False
            task.options=ui
            task.factory=unreal.FbxFactory()
            unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 0")
        try:
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        finally:
            if name=="Cycles":unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 1")
        found=[x for x in task.get_objects() if isinstance(x,unreal.StaticMesh)]
    assert len(found)==1,(name,len(found))
    meshes[name]=found[0]
    print(name, found[0].get_bounds().box_extent, len(found[0].get_editor_property("static_materials")))
for entry in json.loads((directory/"placements.json").read_text()):
    name=entry["label"]
    mesh=meshes[entry["model"]]
    x,y,z=entry["location"]
    pos=unreal.Vector(x*100,-y*100,z*100)
    rot=unreal.Rotator(yaw=entry["yaw"])
    a=existing.get(name) or actors.spawn_actor_from_object(mesh,pos,rot)
    a.set_actor_label(name)
    a.set_folder_path("HarborViewLawn_2040/Characters/People")
    h=mesh.get_bounds().box_extent.z*2
    scale=entry["height"]*100/h
    a.set_actor_scale3d(unreal.Vector(scale,scale,scale))
cycles=existing.get("Park bicycles and cyclists") or actors.spawn_actor_from_object(meshes["Cycles"],unreal.Vector(),unreal.Rotator())
cycles.set_actor_label("Park bicycles and cyclists")
cycles.set_folder_path("HarborViewLawn_2040/Characters/People")
if "ExistingProxies" in existing: actors.destroy_actor(existing["ExistingProxies"])
helpers={}
source=Path(__file__).with_name("apply_unreal_materials.py").read_text(encoding="utf-8-sig")
exec(source.split("world = unreal.get_editor_subsystem",1)[0],helpers)
styles={
    "Site | landscape":("M_Lawn_Natural",(.042,.077,.023),(.105,.14,.054),.86,.003),
    "leaves":("M_Canopy_Natural",(.028,.06,.026),(.085,.128,.052),.77,.006),
    "trunk":("M_Bark_Natural",(.062,.046,.032),(.146,.116,.08),.9,.03),
    "v05 | Pierhouse pale limestone":("M_Limestone_Natural",(.28,.254,.207),(.40,.37,.31),.78,.018),
    "Detail | flat mineral roof":("M_Roof_Natural",(.07,.067,.058),(.14,.136,.12),.89,.014),
    "v05 | riprap gray granite":("M_Riprap_Natural",(.095,.089,.08),(.24,.23,.21),.84,.04)}
for label in ("Terrain","Trees","BuiltContext","PathsAndShoreline"):
    comp=existing[label].get_component_by_class(unreal.StaticMeshComponent)
    for i,slot in enumerate(comp.get_material_slot_names()):
        if str(slot) in styles:
            comp.modify()
            comp.set_material(i,helpers["make_material"](styles[str(slot)]))
water=unreal.load_asset(root+"/Materials/M_EastRiver_Ripple")
rough=unreal.MaterialEditingLibrary.get_material_property_input_node(water,unreal.MaterialProperty.MP_ROUGHNESS)
if isinstance(rough,unreal.MaterialExpressionConstant):
    rough.set_editor_property("r",.28)
    unreal.MaterialEditingLibrary.recompile_material(water)
    unreal.EditorAssetLibrary.save_loaded_asset(water)
sun=existing["HV_Sun"].get_component_by_class(unreal.DirectionalLightComponent)
sun.set_editor_property("light_source_angle",1.1)
packages=[p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if p.get_name().startswith(root+"/Characters/People/") or p.get_name().startswith(root+"/Materials/")]
if packages: assert unreal.EditorLoadingAndSavingUtils.save_packages(packages,True)
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
