"""Create per-route blocking clips and editor-only markers, separate from documentary timelines."""
import json, math
from pathlib import Path
import unreal

root=Path(__file__).resolve().parents[1]
routes=json.loads((root/"Documentation/activity-routes.json").read_text())
source=json.loads((root/"Documentation/intervention-parts.json").read_text())
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().split(".")[0]=="/Game/HarborViewLawn_2040/Maps/HarborViewLawn_2040"
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
def position(p):
    return unreal.Vector(p[0]*100,-p[1]*100,p[2]*100)
def marker(label,p,folder,actions):
    obj=existing.get(label) or actors.spawn_actor_from_class(unreal.TargetPoint,position(p),unreal.Rotator())
    obj.set_actor_label(label)
    obj.set_folder_path("HarborViewLawn_2040/"+folder)
    obj.set_editor_property("is_editor_only_actor",True)
    obj.set_editor_property("tags",actions)
    return obj
for label,p in source["anchors"].items():
    if "food stand" in label.lower() or "rental stand" in label.lower():
        marker("Interact "+label,p,"Interventions/Picnic Rental & Food Stand",["Queue","Receive"])
    elif "movable table set" in label:
        marker("Interact "+label,p,"Interventions/Movable Furniture",["Approach","Sit","Reposition"])
    elif label.startswith("ENTRANCE SIGN ") or "Art_Fountain" in label:
        marker("Interact "+label,p,"Interventions/Wayfinding & Landmark",["Read","Look","Photograph"])
for group,data in routes.items():
    folder_group={"Birds":"Birds & Squirrels","Squirrels":"Birds & Squirrels","Cyclists":"People"}.get(group,group)
    pts=data["points"]
    start=marker(group+" route start",pts[0],"Characters/"+folder_group,data["actions"])
    marker(group+" route end",pts[-1],"Characters/"+folder_group,data["actions"])
    obj=existing["Dog_1"] if group=="Dogs" else existing["Goose_1"] if group=="Geese" else start
    name="Preview_"+group+"_Route"
    folder="/Game/HarborViewLawn_2040/Characters/"+group
    seq=unreal.load_asset(folder+"/"+name)
    if seq: continue
    seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,unreal.LevelSequence,unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(24,1))
    binding=seq.add_possessable(obj)
    section=binding.add_track(unreal.MovieScene3DTransformTrack).add_section()
    channels=section.get_all_channels()
    speed={"People":1.15,"Dogs":1.45,"Geese":.37,"Birds":2.5,"Squirrels":.8,"Cyclists":3.5}[group]
    offset=obj.get_actor_bounds(False)[1].z if group in ("Dogs","Geese") else 0
    frame=0
    for i,p in enumerate(pts):
        if i: frame+=max(1,round(math.dist(pts[i-1],p)*24/speed))
        v=position(p)
        nextp=pts[min(i+1,len(pts)-1)]
        if nextp!=p:yaw=math.degrees(math.atan2(p[1]-nextp[1],nextp[0]-p[0]))
        for channel,val in zip(channels,(v.x,v.y,v.z+offset,0,0,yaw,1,1,1)):
            channel.add_key(unreal.FrameNumber(frame),val,interpolation=unreal.MovieSceneKeyInterpolation.LINEAR)
    section.set_range(0,frame+36)
    seq.set_playback_end(frame+36)
    assert unreal.EditorAssetLibrary.save_loaded_asset(seq)
    print(name,frame+36)
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
