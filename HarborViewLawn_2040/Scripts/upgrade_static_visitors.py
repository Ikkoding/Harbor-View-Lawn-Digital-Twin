"""Upgrade static visitor models from the two CC0 GLBs and export shared UE meshes."""
import json
import math
import os
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

directory=Path(os.environ["HARBOR_VISITORS"])
scene=bpy.context.scene
collection=next(c for c in bpy.data.collections if c.name.startswith("20D "))
pedestrians=sorted((o for o in collection.objects if o.name.startswith("Pedestrian ")),key=lambda o:o.name)
assert len(pedestrians)==25
atlas=bpy.data.images["Tree-Branch-PNG-Image.png"]
(directory/"TreeBranch.png").write_bytes(atlas.packed_file.data)
models=[]
for variant in ("relaxed","thoughtful"):
    before=set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(directory/(variant+".glb")))
    added=set(scene.objects)-before
    parts=[o for o in added if o.type=="MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:o.select_set(True)
    obj=parts[0]
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.join()
    world=obj.matrix_world.copy()
    obj.parent=None
    obj.data.transform(world)
    obj.matrix_world=Matrix.Identity(4)
    coords=[v.co for v in obj.data.vertices]
    lo=[min(p[i] for p in coords) for i in range(3)]
    hi=[max(p[i] for p in coords) for i in range(3)]
    height=hi[2]-lo[2]
    assert height>0
    obj.data.transform(Matrix.Scale(1/height,4) @ Matrix.Translation(Vector((-(hi[0]+lo[0])/2,-(hi[1]+lo[1])/2,-lo[2]))))
    obj.name="Visitor_"+variant
    obj.data.name=obj.name
    for mat in obj.data.materials:
        if mat and not mat.name.startswith(variant+"_"): mat.name=variant+"_"+mat.name
    bpy.ops.export_scene.gltf(filepath=str(directory/(obj.name+".glb")),export_format="GLB",use_selection=True,export_animations=False)
    models.append(obj)
    for other in list(scene.objects):
        if other not in before and other!=obj and other.type=="EMPTY": bpy.data.objects.remove(other,do_unlink=True)
placements=[]
for i,obj in enumerate(pedestrians):
    bounds=[obj.matrix_world@Vector(c) for c in obj.bound_box]
    z=min(p.z for p in bounds)
    h=max(p.z for p in bounds)-z
    loc=obj.matrix_world.translation.copy()
    loc.z=z
    yaw=obj.matrix_world.to_euler().z
    model=models[i%2]
    obj.data=model.data
    obj.matrix_world=Matrix.Translation(loc) @ Matrix.Rotation(yaw,4,"Z") @ Matrix.Scale(h,4)
    placements.append(dict(label=obj.name,model=model.name,location=list(loc),yaw=-math.degrees(yaw),height=h))
for obj in models:bpy.data.objects.remove(obj,do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
remaining=[o for o in collection.objects if o not in pedestrians and o.type=="MESH"]
for obj in remaining:
    if obj.name.startswith("Cyclist"):
        for p in obj.data.polygons:p.use_smooth=True
    obj.select_set(True)
bpy.context.view_layer.objects.active=remaining[0]
bpy.ops.export_scene.fbx(filepath=str(directory/"Cycles.fbx"),use_selection=True,object_types={"MESH"},use_triangles=True,mesh_smooth_type="FACE",bake_anim=False,axis_forward="-Z",axis_up="Y",apply_scale_options="FBX_SCALE_NONE")
(directory/"placements.json").write_text(json.dumps(placements,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
