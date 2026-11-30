"""Run through Unreal Editor Python with HARBOR_PILOT_DIR set in the environment."""
import math
import os
from pathlib import Path

import unreal


def run(pilot_dir):
    expected_cm = {
        "EastRiver": (1040000.0, 1040000.0),
        "Terrain": (73314.9, 72348.2),
        "WaterfrontQuay": (24105.5, 23193.6),
    }
    tasks = []
    for name in expected_cm:
        path = pilot_dir / f"{name}.fbx"
        if not path.is_file():
            raise FileNotFoundError(path)
        settings = unreal.FbxImportUI()
        settings.automated_import_should_detect_type = False
        settings.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        settings.import_materials = False
        settings.import_textures = False
        settings.static_mesh_import_data.auto_generate_collision = False
        settings.static_mesh_import_data.generate_lightmap_u_vs = False
        settings.static_mesh_import_data.convert_scene_unit = True
        task = unreal.AssetImportTask()
        task.filename = str(path)
        task.destination_path = "/Game/HarborViewLawn_2040/GeometryPilot"
        task.automated = True
        task.replace_existing = True
        task.factory = unreal.FbxFactory()
        task.options = settings
        task.save = False
        tasks.append(task)
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    try:
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    finally:
        unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 1")
    for task in tasks:
        name = Path(task.filename).stem
        meshes = [obj for obj in task.get_objects() if isinstance(obj, unreal.StaticMesh)]
        if len(meshes) != 1:
            raise RuntimeError(f"{name}: expected one static mesh, found {len(meshes)}")
        bounds = meshes[0].get_bounds().box_extent
        measured = sorted((bounds.x * 2, bounds.y * 2))
        if not all(math.isclose(value, target, abs_tol=2, rel_tol=0.0001)
                   for value, target in zip(measured, sorted(expected_cm[name]))):
            raise RuntimeError(f"{name}: incorrect dimensions in centimeters: {measured}")
        print(f"{name}: verified {measured} cm")


run(Path(os.environ["HARBOR_PILOT_DIR"]))

