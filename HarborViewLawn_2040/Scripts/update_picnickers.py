"""Update the picnic blankets, using their actual surface heights and picnic-item footprints."""
import bpy,math,os,json,random
from mathutils import Vector,Matrix
from pathlib import Path
D=Path(os.environ["PICNIC_WORK"]);cast=D.parent/"parkcast"
root=Path(bpy.data.filepath).parent/"HarborViewLawn_2040"
plan_path=root/"Documentation/park-cast.json";plan=json.loads(plan_path.read_text())
scene=bpy.context.scene
coll=next(c for c in bpy.data.collections if c.name.startswith("30E "))
people=next(c for c in bpy.data.collections if c.name.startswith("20D "))
old=[o for o in coll.objects if o.name.startswith(("PROPOSED visitor ","PROPOSED person "))]
assert len(old)>60
for o in old:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
for o in coll.objects:
    if o.type in ("MESH","FONT","CURVE") and o.visible_get():o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(D/"Interventions_PicnicRental.fbx"),use_selection=True,object_types={"MESH","OTHER"},use_triangles=True,bake_anim=False,axis_forward="-Z",axis_up="Y",apply_scale_options="FBX_SCALE_NONE")
models={}
for key in ["PicnicJamie","PicnicRest","PicnicReach","PicnicChild"]:
    before=set(scene.objects)
    src=(cast/"Family.glb") if key=="PicnicChild" else D/"prepared"/(key+".glb")
    bpy.ops.import_scene.gltf(filepath=str(src));added=set(scene.objects)-before
    parts=[o for o in added if o.type=="MESH" and (key!="PicnicChild" or o.data.materials[0].name.startswith("Eli |"))]
    assert parts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:o.select_set(True)
    obj=parts[0];bpy.context.view_layer.objects.active=obj;bpy.ops.object.join()
    world=obj.matrix_world.copy();obj.parent=None;obj.data.transform(world);obj.matrix_world=Matrix.Identity(4)
    pts=obj.data.vertices;lo,hi=[Vector([fn(v.co[k] for v in pts) for k in range(3)]) for fn in (min,max)]
    obj.data.transform(Matrix.Translation((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z)));obj.name="Cast_"+key;obj.data.name=obj.name
    bpy.ops.export_scene.gltf(filepath=str(cast/"models"/(obj.name+".glb")),export_format="GLB",use_selection=True,export_animations=False)
    models[key]=(obj.data,hi-lo)
    for o in list(scene.objects):
        if o not in before:bpy.data.objects.remove(o,do_unlink=True)
base=bpy.data.objects["Pedestrian 18"];models["Picnic"]=(base.data,Vector((.451,1.005,.705)))
plan=[r for r in plan if r["label"]!="Pedestrian 18"]
def extent(coords):
    return tuple(fn(v[k] for v in coords) for k in (0,1) for fn in (min,max))
def touches(a,b):
    return a[0]<b[1]+.025 and a[1]>b[0]-.025 and a[2]<b[3]+.025 and a[3]>b[2]-.025
for g in range(1,17):
    parent=next(o for o in scene.objects if o.name.startswith(f"PROPOSED | Blanket group {g} ("))
    blanket=next(o for o in parent.children if o.name.startswith("PROPOSED blanket ") and "items" not in o.name)
    items=next(o for o in parent.children if "picnic items" in o.name)
    coords=[blanket.matrix_world.inverted()@items.matrix_world@v.co for v in items.data.vertices]
    occupied=[extent(coords[i:i+8]) for i in range(0,len(coords),8)]
    rng=random.Random(480+g)
    types=["PicnicJamie","PicnicRest","PicnicReach","Picnic"]
    rng.shuffle(types)
    if g%3==1:types[2]="PicnicChild"
    for n,key in enumerate(types[:3 if g%3==1 else 2]):
        mesh,dims=models[key];candidates=[]
        for x in [-.78,-.66,-.50,-.22,0,.22,.50,.66,.78]:
            for y in [-.63,-.48,-.30,0,.30,.48,.63]:
                rot=math.atan2(-x,y);a,b=abs(math.cos(rot)),abs(math.sin(rot))
                hx=(dims.x*a+dims.y*b)*.48;hy=(dims.x*b+dims.y*a)*.48
                rect=(x-hx,x+hx,y-hy,y+hy)
                if any(touches(rect,other) for other in occupied):continue
                if abs(x)+hx>blanket.dimensions.x/2+.10 or abs(y)+hy>blanket.dimensions.y/2+.10:continue
                ok,pt,normal,_=blanket.ray_cast(Vector((x,y,2)),Vector((0,0,-1)))
                if ok:candidates.append((math.hypot(x,y)+rng.uniform(-.25,.25),pt,rot,rect))
        if not candidates:
            if n<2:raise ValueError((g,key,occupied))
            continue
        _,pt,rot,rect=max(candidates,key=lambda t:t[0]);occupied.append(rect)
        pos=blanket.matrix_world@pt;pos.z+=.005
        yaw=rot+blanket.matrix_world.to_euler().z
        obj=base if g==1 and n==0 else bpy.data.objects.new(f"Picnic {g:02d} guest {n+1}",mesh)
        if obj!=base:people.objects.link(obj)
        obj.data=mesh;obj.matrix_world=Matrix.Translation(pos)@Matrix.Rotation(yaw,4,"Z")
        plan.append(dict(label=obj.name,model=key,role="Family picnic" if key=="PicnicChild" else "Picnic guest",group="People",position=list(pos),yaw=-math.degrees(yaw),scale=1,blanket=g))
plan_path.write_text(json.dumps(plan,indent=2))
print("PICNIC",len(old),len([r for r in plan if "blanket" in r]))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
