"""Install one shared static mesh per park character and retain route actor bindings."""
import json,os
from pathlib import Path
import unreal

source=Path(os.environ["PARK_CAST"])/"models"
plan=json.loads((Path(__file__).resolve().parents[1]/"Documentation/park-cast.json").read_text())
root="/Game/HarborViewLawn_2040"
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().split(".")[0]==root+"/Maps/HarborViewLawn_2040"
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
def asset(name,group,bike=False):
    stem=name if bike else "Cast_"+name
    folder=root+"/Characters/"+group.replace(" & ","And")+"/ParkCast/"+stem
    path=folder+"/"+stem if bike else folder+"/"+stem+"/StaticMeshes/"+stem
    mesh=unreal.load_asset(path)
    if not mesh:
        task=unreal.AssetImportTask()
        task.filename=str(source/(stem+(".fbx" if bike else ".glb")))
        task.destination_path=folder
        task.automated=True
        task.save=True
        if bike:
            ui=unreal.FbxImportUI()
            ui.automated_import_should_detect_type=False
            ui.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
            ui.static_mesh_import_data.combine_meshes=True
            ui.static_mesh_import_data.convert_scene_unit=True
            ui.static_mesh_import_data.auto_generate_collision=False
            task.factory=unreal.FbxFactory()
            task.options=ui
            unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 0")
        try:
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        finally:
            if bike:unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 1")
        mesh=unreal.load_asset(path)
        if not mesh:
            candidates=[m for m in task.get_objects() if isinstance(m,unreal.StaticMesh)]
            assert len(candidates)==1,(name,task.imported_object_paths)
            mesh=candidates[0]
    assert isinstance(mesh,unreal.StaticMesh),path
    assert all(s.material_interface for s in mesh.static_materials),name
    return mesh

loaded={key:asset(key,group) for key,group in sorted({(r["model"],r["group"]) for r in plan})}
bike=asset("ParkBikes","People",True)
with unreal.ScopedEditorTransaction("Install park stakeholders and wildlife"):
    for row in plan:
        x,y,z=row["position"]
        pos=unreal.Vector(x*100,-y*100,z*100)
        mesh=loaded[row["model"]]
        # Both importers preserve the Blender X axis and invert Blender Y.
        rot=unreal.Rotator(yaw=row["yaw"])
        obj=existing.get(row["label"]) or actors.spawn_actor_from_object(mesh,pos,rot)
        obj.modify()
        obj.set_actor_label(row["label"])
        obj.static_mesh_component.set_editor_property("override_materials",[])
        obj.static_mesh_component.set_static_mesh(mesh)
        obj.set_actor_location(pos,False,False)
        obj.set_actor_rotation(rot,False)
        scale=row["scale"]
        obj.set_actor_scale3d(unreal.Vector(scale,scale,scale))
        obj.set_folder_path("HarborViewLawn_2040/Characters/"+row["group"])
        tags=[t for t in obj.get_editor_property("tags") if not str(t).startswith("Stakeholder_")]
        obj.set_editor_property("tags",tags+["Stakeholder_"+row["role"].replace(" ","_")])
    current=existing.get("Park bicycles and cyclists") or existing.get("Park bicycles")
    assert current
    current.static_mesh_component.set_editor_property("override_materials",[])
    current.static_mesh_component.set_static_mesh(bike)
    current.set_actor_label("Park bicycles")
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("Installed",len(plan),"actors and",len(loaded),"distinct meshes")


