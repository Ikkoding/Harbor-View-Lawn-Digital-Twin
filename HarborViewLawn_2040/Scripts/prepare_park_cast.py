import bpy, json, os, math
from pathlib import Path
from mathutils import Vector, Matrix
from collections import defaultdict
D=Path(os.environ["PARK_CAST"])
out=D/"prepared";out.mkdir(exist_ok=True)
def block(name,size,pos,color,tilt=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler.x=tilt
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1);o.data.materials.append(mat)
    return o
def bounds(parts):
    vs=[o.matrix_world@Vector(v) for o in parts for v in o.bound_box]
    return Vector([min(p[k] for p in vs) for k in range(3)]),Vector([max(p[k] for p in vs) for k in range(3)])
for raw in json.loads((D/"assets.json").read_text(encoding="utf-8-sig")):
    if os.environ.get("PARK_CAST_ONLY") and raw!=os.environ["PARK_CAST_ONLY"]: continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(D/(raw+".glb")))
    groups=defaultdict(list)
    for o in list(bpy.context.scene.objects):
        if o.type!="MESH":continue
        key=raw
        if raw=="Queue": key="Local"+o.data.materials[0].name.split(" |")[0]
        groups[key].append(o)
    for key,parts in groups.items():
        if raw=="LaptopWorker":
            lo,hi=bounds(parts); center=(lo+hi)*.5
            cx,cy=center.x,center.y-.19
            z=lo.z+.65
            parts += [block("Laptop keyboard",(.32,.22,.015),(cx,cy,z),(.12,.14,.15)),block("Laptop screen",(.31,.012,.21),(cx,cy-.12,z+.105),(.055,.07,.08),-.15)]
        bpy.ops.object.select_all(action="DESELECT")
        for o in parts:o.select_set(True)
        o=parts[0]; bpy.context.view_layer.objects.active=o
        bpy.ops.object.join()
        mat=o.matrix_world.copy();o.parent=None;o.data.transform(mat);o.matrix_world=Matrix.Identity(4)
        vs=o.data.vertices
        lo=Vector([min(v.co[k] for v in vs) for k in range(3)]);hi=Vector([max(v.co[k] for v in vs) for k in range(3)])
        o.data.transform(Matrix.Translation(Vector((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z))))
        o.name=key;o.data.name=key
        for m in o.data.materials:
            if m and not m.name.startswith(key+"_"):m.name=key+"_"+m.name
        bpy.ops.export_scene.gltf(filepath=str(out/(key+".glb")),export_format="GLB",use_selection=True,export_animations=False)
        print("CAST",key,tuple(round(v,3) for v in hi-lo),len(vs),flush=True)

