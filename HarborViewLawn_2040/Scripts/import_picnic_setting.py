"""Replace the combined picnic setting with the prop-only FBX; carry over section materials by name."""
from pathlib import Path
import os,unreal
actor=next(a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=="PicnicRental")
comp=actor.static_mesh_component
mesh=comp.static_mesh
slots={str(k):comp.get_material(i) for i,k in enumerate(comp.get_material_slot_names())}
folder="/Game/HarborViewLawn_2040/Interventions/PicnicRental"
name="Interventions_PicnicRental"
assert mesh.get_path_name()==folder+"/"+name+"."+name
ui=unreal.FbxImportUI()
ui.automated_import_should_detect_type=False
ui.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
ui.import_materials=False;ui.import_textures=False
ui.static_mesh_import_data.combine_meshes=True
ui.static_mesh_import_data.convert_scene_unit=True
ui.static_mesh_import_data.generate_lightmap_u_vs=False
ui.static_mesh_import_data.auto_generate_collision=False
t=unreal.AssetImportTask()
t.filename=str(Path(os.environ["PICNIC_WORK"])/(name+".fbx"));t.destination_path=folder;t.destination_name=name
t.options=ui;t.factory=unreal.FbxFactory();t.automated=True;t.replace_existing=True;t.replace_existing_settings=True
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 0")
try:unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
finally:unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 1")
assert mesh.get_path_name() in t.imported_object_paths
for i,k in enumerate(comp.get_material_slot_names()):
    if str(k) in slots and slots[str(k)]:
        mesh.set_material(i,slots[str(k)])
comp.set_editor_property("override_materials",[])
assert unreal.EditorAssetLibrary.save_loaded_asset(mesh,False)
