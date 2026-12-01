"""Place textured CC0 park stakeholders at review anchors; export one GLB per shared mesh."""
import bpy, json, math, os
from pathlib import Path
from mathutils import Matrix, Vector
D=Path(os.environ["PARK_CAST"])
root=Path(__file__).resolve().parents[1]
out=D/"models";out.mkdir(exist_ok=True)
anchors=json.loads((root/"Documentation/intervention-parts.json").read_text())["anchors"]
routes=json.loads((root/"Documentation/activity-routes.json").read_text())
actors=[]
scene=bpy.context.scene
models={}
def import_one(key):
    before=set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(D/"prepared"/(key+".glb")))
    new=set(scene.objects)-before
    parts=[o for o in new if o.type=="MESH"]
    assert len(parts)==1,(key,len(parts))
    o=parts[0];world=o.matrix_world.copy();o.parent=None;o.data.transform(world);o.matrix_world=Matrix.Identity(4)
    for x in new-{o}:bpy.data.objects.remove(x,do_unlink=True)
    o.name="Source_"+key
    return o
for p in sorted((D/"prepared").glob("*.glb")): models[p.stem]=import_one(p.stem)
def copy_model(key,src):
    o=models[src].copy();o.data=o.data.copy();scene.collection.objects.link(o);models[key]=o
    return o
def with_prop(key,src,prop,xyz):
    o=copy_model(key,src)
    x=models[prop].copy();x.data=x.data.copy();scene.collection.objects.link(x);x.location=xyz
    bpy.ops.object.select_all(action="DESELECT");o.select_set(True);x.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
with_prop("Sightseer","LocalAvery","Camera",(0,-.155,1.25))
# Flex the upper neck toward the breast for resting and grazing poses.
goose=models["Goose"]
bill=[v.co.x for p in goose.data.polygons if any(w in goose.data.materials[p.material_index].name.lower() for w in ("bill","beak")) for v in [goose.data.vertices[p.vertices[0]]]]
sign=1 if bill and sum(bill)>0 else -1
for key,angle in (("GooseRest",24),("GooseForage",54)):
    o=copy_model(key,"Goose");pivot=Vector((sign*.12,0,.33))
    for v in o.data.vertices:
        influence=max(0,min(1,(v.co.z-.30)/.22))
        if influence:
            v.co=pivot+Matrix.Rotation(math.radians(sign*angle*influence),3,"Y")@(v.co-pivot)
    o.data.update()
def recolor(key,src,color):
    o=copy_model(key,src)
    for i,m in enumerate(o.data.materials):
        if m and m.name.lower().endswith("top"):
            m=m.copy();o.data.materials[i]=m
            bs=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
            sock=bs.inputs["Base Color"]
            if not sock.is_linked:sock.default_value=(*color,1)
            m.diffuse_color=(*color,1)
recolor("CyclistGreen","Cyclist",(.085,.29,.14))
# The route sequences key unit scale and a centre pivot on the lead dog and goose.
for key,height in (("DogStanding",.69),("Goose",.77)):
    o=models[key];z=max(v.co.z for v in o.data.vertices);o.data.transform(Matrix.Scale(height/z,4))
    o.data.transform(Matrix.Translation((0,0,-height/2)))
for key,o in models.items():
    if key=="Camera":continue
    o.name="Cast_"+key;o.data.name=o.name
    bpy.ops.object.select_all(action="DESELECT");o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.gltf(filepath=str(out/(o.name+".glb")),export_format="GLB",use_selection=True,export_animations=False)
def place(obj,key,role,group,foot,yaw,scale=1,label=None):
    o=models[key]
    zmin=min(v.co.z for v in o.data.vertices)
    pos=Vector(foot)+Vector((0,0,-zmin*scale))
    obj.data=o.data;obj.matrix_world=Matrix.Translation(pos)@Matrix.Rotation(yaw,4,"Z")@Matrix.Scale(scale,4)
    obj["stakeholder"]=role
    actors.append(dict(label=label or obj.name,model=key,group=group,role=role,position=list(pos),yaw=-math.degrees(yaw),scale=scale))
def anchor(contains,dx,dy):
    p=next(v for k,v in anchors.items() if contains in k)
    return Vector((p[0]+dx,p[1]+dy,p[2]))
people=next(c for c in bpy.data.collections if c.name.startswith("20D "))
cast=[
 ("Student","Student"),("LocalRowan","Local resident"),("Runner","Runner"),("Senior","Visitor with cane"),("Wheelchair","Wheelchair user"),
 ("Family","Parents and children"),("LocalSage","Community participant"),("Sightseer","Photographer"),("Staff","Picnic rental staff"),("Runner","Runner"),
 ("LocalMorgan","Dog owner"),("Vendor","Food vendor"),("LocalAvery","Local resident"),("LocalSage","Community participant"),("Student","Student"),
 ("LaptopWorker","Remote worker"),("Sightseer","Waterfront visitor"),("Picnic","Picnic group"),("Family","Parents and children"),("Maintenance","Park maintenance"),
 ("LocalAvery","Couple"),("LocalMorgan","Couple"),("LocalRowan","Local resident"),("Wheelchair","Wheelchair user"),("Senior","Visitor with cane")]
for i,(key,role) in enumerate(cast,1):
    o=bpy.data.objects["Pedestrian %02d"%i]
    foot=o.matrix_world.translation.copy();yaw=o.matrix_world.to_euler().z
    positions={5:Vector((-96.43,-37.03,3.17)),24:Vector((74.78,104.92,3.17)),9:anchor("rental stand",1.7,.8),11:anchor("Dog park (",1.5,-2),12:anchor("food stand (",1.7,.4),16:anchor("movable table set 01",2,.3),18:anchor("Blanket group 1 (",.1,.2)}
    foot=positions.get(i,foot)
    if i==21:pair=foot.copy()
    if i==22:foot=pair+Vector((.82,0,0));yaw+=math.pi
    place(o,key,role,"People",foot,yaw)
for i in range(1,8):
    o=bpy.data.objects["Cyclist %02d"%i];m=o.matrix_world.copy()
    if i%3==0:
        foot=m@Vector((.48,0,0));key="Student";role="Dismounted commuter";yaw=m.to_euler().z+math.pi
    else:
        foot=m@Vector((0,0,.36));key="Cyclist" if i%2 else "CyclistGreen";role="Cyclist";yaw=m.to_euler().z+math.pi
    place(o,key,role,"People",foot,yaw)
for genus,num in (("dog",3),("goose",8)):
    for i in range(1,num+1):
        o=bpy.data.objects["PROPOSED %s %s"%(genus,i)]
        key=(["DogStanding","DogSmall","DogSeated"] if genus=="dog" else ["Goose","GooseRest","GooseForage"]*3)[i-1]
        group="Dogs" if genus=="dog" else "Geese"
        yaw=o.matrix_world.to_euler().z+(math.pi/2 if key=="DogStanding" else 0)
        scale=1 if i==1 or genus=="dog" else [.96,.92,1.04,1.][i%4]
        place(o,key,genus,group,o.matrix_world.translation.copy(),yaw,scale,genus.title()+"_"+str(i))
# Birds with folded wings stand on the ground at the tree rather than on a flight path.
base=Vector(routes["Squirrels"]["points"][0])
for key,delta,angle in (("Squirrel",(0,0,0),.3),("Pigeon",(1.2,-.8,0),2.1),("Sparrow",(-.7,-.5,0),-.7)):
    o=bpy.data.objects.new(key,models[key].data);people.objects.link(o)
    place(o,key,key,"Birds & Squirrels",base+Vector(delta),angle)
for o in models.values():bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
for o in people.objects:
    if o.name.startswith("Bicycle "):o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(out/"ParkBikes.fbx"),use_selection=True,object_types={"MESH"},use_triangles=True,bake_anim=False,axis_forward="-Z",axis_up="Y",apply_scale_options="FBX_SCALE_NONE")
(root/"Documentation/park-cast.json").write_text(json.dumps(actors,indent=2))
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)


