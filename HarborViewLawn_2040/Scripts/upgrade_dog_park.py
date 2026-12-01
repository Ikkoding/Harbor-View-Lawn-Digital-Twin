"""Adapt CC0 breed meshes to the existing dog park. DOG_MODELS contains the Mint source GLBs."""
import bpy,json,os,math
from pathlib import Path
from mathutils import Vector,Matrix
root=Path(bpy.data.filepath).parent
doc=root/"HarborViewLawn_2040/Documentation/park-cast.json"
plan=json.loads(doc.read_text())
source=Path(os.environ["DOG_MODELS"])
out=Path(os.environ["PARK_CAST"])/"models"
# Heights measured from the ground to the highest point, including erect ears.
dogs=[
 ("GoldenRetriever","golden-retriever-dog",.76,-45.22,14.04,20),
 ("Corgi","corgi-dog",.42,-50.52,11.14,-60),
 ("Pug","pug-dog",.35,-47.72,7.74,30),
 ("Dachshund","dachshund-dog",.28,-49.1,15.1,115),
 ("FrenchBulldog","french-bulldog",.40,-46.4,11.5,-120),
 ("Labrador","labrador-retriever-dog",.71,-52.2,9.5,68),
 ("Husky","husky-dog",.76,-46.8,17.5,-32)]
def detail_coat(obj,key,seed):
    import numpy as np
    rng=np.random.default_rng(seed)
    data=obj.data
    mat=data.materials[0]
    bs=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    for link in list(bs.inputs["Metallic"].links):mat.node_tree.links.remove(link)
    bs.inputs["Metallic"].default_value=0
    data.calc_loop_triangles()
    tris=list(data.loop_triangles)
    points=np.array([tuple(v.co) for v in data.vertices])
    xyz=points[np.array([tuple(t.vertices) for t in tris])]
    cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);area=np.linalg.norm(cross,axis=1)
    long=key in ("Husky","GoldenRetriever")
    ids=rng.choice(len(tris),size=55000 if long else 27000,p=area/area.sum())
    w=rng.random((len(ids),2));w[w.sum(axis=1)>1]=1-w[w.sum(axis=1)>1]
    bary=np.column_stack((1-w.sum(axis=1),w));roots=(xyz[ids]*bary[:,:,None]).sum(axis=1)
    uvdata=data.uv_layers.active
    uvtri=np.array([[tuple(uvdata.data[i].uv) for i in t.loops] for t in tris])
    uv=(uvtri[ids]*bary[:,:,None]).sum(axis=1)
    diffuse=bs.inputs["Base Color"].links[0].from_node.image
    width,height=diffuse.size
    pixels=np.empty(width*height*4,np.float32);diffuse.pixels.foreach_get(pixels)
    color=pixels.reshape(height,width,4)[(uv[:,1]*height).astype(int)%height,(uv[:,0]*width).astype(int)%width,:3]
    # Leave the darkest nose, pupils and paw pads clear of projecting fibres.
    keep=(color.max(axis=1)>.032)&(roots[:,2]>points[:,2].min()+.018)
    roots,uv,ids=roots[keep],uv[keep],ids[keep]
    n=cross[ids]/area[ids,None]
    down=np.tile([0.,0.,-1.],(len(ids),1))
    down[:,0]+=.22
    t=down-(down*n).sum(axis=1)[:,None]*n;t/=np.maximum(np.linalg.norm(t,axis=1)[:,None],.001)
    side=np.cross(n,t)
    length=rng.uniform(.005,.015,(len(ids),1)) if long else rng.uniform(.0013,.004,(len(ids),1))
    delta=side*length*.11
    roots-=n*.00025
    tips=roots+length*(.83*t+.48*n+side*rng.uniform(-.25,.25,(len(ids),1)))
    vs=np.stack((roots-delta,roots+delta,tips),axis=1).reshape(-1,3)
    geo=bpy.data.meshes.new(key+"_coat");geo.from_pydata(vs.tolist(),[],np.arange(len(vs)).reshape(-1,3).tolist());geo.update()
    geo.materials.append(mat);layer=geo.uv_layers.new(name=uvdata.name);layer.data.foreach_set("uv",np.repeat(uv,3,axis=0).astype(np.float32).ravel())
    tuft=bpy.data.objects.new(key+"_coat",geo);bpy.context.scene.collection.objects.link(tuft)
    bpy.ops.object.select_all(action="DESELECT");tuft.select_set(True);obj.select_set(True);bpy.context.view_layer.objects.active=obj;bpy.ops.object.join()

for i,(key,slug,height,x,y,yaw) in enumerate(dogs,1):
    label="Dog_"+str(i)
    obj=bpy.data.objects.get("PROPOSED dog "+str(i))
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(source/(slug+".glb")))
    imported=set(bpy.context.scene.objects)-before
    mesh,=[o for o in imported if o.type=="MESH"]
    world=mesh.matrix_world.copy();mesh.parent=None;mesh.data.transform(world);mesh.matrix_world=Matrix.Identity(4)
    pts=mesh.data.vertices
    lo,hi=[Vector([fn(v.co[k] for v in pts) for k in range(3)]) for fn in (min,max)]
    pivot=.345 if i==1 else 0.
    mesh.data.transform(Matrix.Translation((0,0,-pivot))@Matrix.Scale(height/(hi.z-lo.z),4)@Matrix.Translation((-(hi.x+lo.x)/2,-(hi.y+lo.y)/2,-lo.z)))
    detail_coat(mesh,key,i)
    mesh.name="Cast_"+key;mesh.data.name=mesh.name
    bpy.ops.object.select_all(action="DESELECT");mesh.select_set(True);bpy.context.view_layer.objects.active=mesh
    bpy.ops.export_scene.gltf(filepath=str(out/(mesh.name+".glb")),export_format="GLB",use_selection=True,export_animations=False)
    if not obj:
        obj=bpy.data.objects.new("PROPOSED dog "+str(i),mesh.data)
        bpy.data.objects["PROPOSED dog 1"].users_collection[0].objects.link(obj)
    obj.data=mesh.data
    pos=(x,y,3.16+pivot)
    obj.matrix_world=Matrix.Translation(pos)@Matrix.Rotation(math.radians(-yaw),4,"Z")
    obj["stakeholder"]="Dog";obj["breed"]=key
    row=next((r for r in plan if r["label"]==label),None)
    if row is None:row={};plan.append(row)
    row.update(label=label,model=key,group="Dogs",role="dog",position=pos,yaw=yaw,scale=1)
    for o in imported:bpy.data.objects.remove(o,do_unlink=True)
doc.write_text(json.dumps(plan,indent=2))
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
