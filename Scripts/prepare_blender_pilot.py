"""Save an editable source copy and export isolated FBX geometry for the UE pilot."""
import argparse
import json
from pathlib import Path
import sys

import bmesh
import bpy


def export_sample(source, destination):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(
        source.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph
    )
    bm = bmesh.new()
    bm.from_mesh(mesh)
    before = len(bm.faces)
    degenerate = [face for face in bm.faces if face.calc_area() < 1e-10]
    bmesh.ops.delete(bm, geom=degenerate, context="FACES_ONLY")
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    remaining = sum(face.calc_area() < 1e-10 for face in bm.faces)
    if remaining:
        raise RuntimeError(f"{source.name}: {remaining} degenerate export triangles")
    result = {
        "source": source.name,
        "faces_before": before,
        "degenerate_faces_removed": len(degenerate),
        "triangles": len(bm.faces),
        "edges_with_more_than_two_faces": sum(len(edge.link_faces) > 2 for edge in bm.edges),
        "inconsistent_manifold_edges": sum(edge.is_manifold and not edge.is_contiguous for edge in bm.edges),
    }
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(destination.stem, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.matrix_world = source.matrix_world.copy()
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=str(destination), use_selection=True, object_types={"MESH"},
        use_mesh_modifiers=False, bake_anim=False, axis_forward="-Z", axis_up="Y",
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
    )
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    return result


parser = argparse.ArgumentParser()
parser.add_argument("--working-copy", type=Path, required=True)
parser.add_argument("--pilot-dir", type=Path, required=True)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
board = bpy.data.objects.get("2024 aerial reference | z45 display sheet")
if board is not None:
    bpy.data.objects.remove(board, do_unlink=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(args.working_copy), copy=True)
args.pilot_dir.mkdir(parents=True, exist_ok=True)
samples = {
    "Terrain": "USGS terrain | 3m display mesh | NAVD88",
    "EastRiver": "East River extended display plane | not bathymetry",
    "WaterfrontQuay": "Raised waterfront quay face | corrected level promenade",
}
result = [
    export_sample(bpy.context.scene.objects[name], args.pilot_dir / f"{label}.fbx")
    for label, name in samples.items()
]
(args.pilot_dir / "sample-results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

