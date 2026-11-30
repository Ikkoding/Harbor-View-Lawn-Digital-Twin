import bpy,bmesh,json,os
from pathlib import Path
o=bpy.context.scene.objects["PROPOSED string lights bulbs"]
bm=bmesh.new()
bm.from_mesh(o.data)
unseen=set(bm.verts)
centers=[]
while unseen:
    component=[]
    stack=[unseen.pop()]
    while stack:
        v=stack.pop()
        component.append(o.matrix_world@v.co)
        for e in v.link_edges:
            n=e.other_vert(v)
            if n in unseen:
                unseen.remove(n)
                stack.append(n)
    centers.append([sum(p[i] for p in component)/len(component) for i in range(3)])
bm.free()
selected=[]
for p in sorted(centers):
    if all(sum((x-y)**2 for x,y in zip(p,q))>=16 for q in selected):
        selected.append(p)
Path(os.environ["HARBOR_BULBS"]).write_text(json.dumps(selected,indent=2))
print(len(centers),len(selected))
