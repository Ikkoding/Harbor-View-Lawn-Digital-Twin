"""Build the 2040 UE working level from the grouped FBX export."""
import json
import os
from pathlib import Path

import unreal


ROOT = "/Game/HarborViewLawn_2040"
LEVEL = ROOT + "/Maps/HarborViewLawn_2040"
SOURCE = Path(os.environ["HARBOR_GROUPED_EXPORT"])


def import_group(group, entry):
    source = SOURCE / entry["file"]
    destination = ROOT + "/" + group
    path = destination + "/" + source.stem
    existing = unreal.load_asset(path)
    if isinstance(existing, unreal.StaticMesh):
        return existing
    options = unreal.FbxImportUI()
    options.automated_import_should_detect_type = False
    options.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    options.import_materials = True
    options.import_textures = True
    options.static_mesh_import_data.combine_meshes = True
    options.static_mesh_import_data.convert_scene_unit = True
    options.static_mesh_import_data.auto_generate_collision = False
    options.static_mesh_import_data.generate_lightmap_u_vs = False
    task = unreal.AssetImportTask()
    task.filename = str(source)
    task.destination_path = destination
    task.factory = unreal.FbxFactory()
    task.options = options
    task.automated = True
    task.replace_existing = False
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    meshes = [obj for obj in task.get_objects() if isinstance(obj, unreal.StaticMesh)]
    if len(meshes) != 1:
        raise RuntimeError(f"{group}: expected one static mesh, got {len(meshes)}")
    print(f"Imported {group}: {meshes[0].get_path_name()}")
    return meshes[0]


def build():
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    if manifest["unassigned_visible_objects"]:
        raise RuntimeError("Review the unassigned objects before building the map")
    groups = manifest["groups"]
    if not all((SOURCE / entry["file"]).is_file() for entry in groups.values()):
        raise FileNotFoundError("Missing one or more grouped FBX files")

    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    try:
        meshes = {group: import_group(group, entry) for group, entry in groups.items()}
    finally:
        unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 1")

    dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    to_save = [p for p in dirty if p.get_name().startswith(ROOT + "/")
               and not p.get_name().startswith(ROOT + "/GeometryPilot/")]
    if to_save and not unreal.EditorLoadingAndSavingUtils.save_packages(to_save, True):
        raise RuntimeError("Could not save the imported material dependencies")
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("Save open map edits before switching to the 2040 map")
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
        assert levels.load_level(LEVEL)
    else:
        assert levels.new_level(LEVEL, is_partitioned_world=False)

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    for group, mesh in meshes.items():
        label = group.rsplit("/", 1)[-1]
        if label not in by_label:
            actor = actors.spawn_actor_from_object(mesh, unreal.Vector(), unreal.Rotator())
            if not actor:
                raise RuntimeError(f"Could not place {group}")
            actor.set_actor_label(label)
            actor.set_folder_path(group.rpartition("/")[0])
    assert levels.save_current_level()
    print(f"Saved {LEVEL} with {len(meshes)} asset groups")


build()
