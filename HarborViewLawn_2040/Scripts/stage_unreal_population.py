"""Stage reviewed human/wildlife assets at explicit, terrain-checked placements."""
import json
import os
from pathlib import Path

import unreal


LEVEL = "/Game/HarborViewLawn_2040/Maps/HarborViewLawn_2040"
FOLDERS = {"People", "Dogs", "Geese", "Birds & Squirrels"}


def stage(config):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world.get_path_name().partition(".")[0] != LEVEL:
        raise RuntimeError("Open the 2040 working map")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    existing = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    pending = {}
    for placement in config["placements"]:
        name, group = placement["name"], placement["group"]
        if not name.startswith("POP_") or name in pending or group not in FOLDERS:
            raise ValueError(f"Invalid placement: {name}, {group}")
        if name in existing and not isinstance(existing[name], unreal.SkeletalMeshActor):
            raise RuntimeError(f"{name} already belongs to another actor class")
        if group == "Geese" and placement.get("zone") != "Goose Habitat":
            raise ValueError(f"{name}: geese belong in the approved habitat")
        if group == "Dogs" and placement.get("zone") not in {"Dog Park", "Dog-Friendly Path"}:
            raise ValueError(f"{name}: use a dog-friendly route or the dog park")
        mesh = unreal.load_asset(placement["mesh"])
        animation = unreal.load_asset(placement["animation"]) if placement.get("animation") else None
        if not isinstance(mesh, unreal.SkeletalMesh):
            raise ValueError(f"{name}: invalid skeletal mesh")
        if placement.get("animation") and (
            not isinstance(animation, unreal.AnimSequence)
            or mesh.get_editor_property("skeleton") != animation.get_editor_property("skeleton")
        ):
            raise ValueError(f"{name}: select an animation for the same skeleton")
        x, y, z = placement["location_cm"]
        location = unreal.Vector(float(x), float(y), float(z))
        rotation = unreal.Rotator(yaw=float(placement.get("yaw", 0)))
        pending[name] = group, mesh, animation, location, rotation

    with unreal.ScopedEditorTransaction("Stage Harbor View Lawn population"):
        for name, (group, mesh, animation, location, rotation) in pending.items():
            actor = existing.get(name)
            if actor is None:
                actor = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, location, rotation)
                if actor is None:
                    raise RuntimeError(f"Could not create {name}")
                actor.set_actor_label(name)
            actor.modify()
            actor.set_actor_location(location, False, False)
            actor.set_actor_rotation(rotation, False)
            actor.set_folder_path("Characters/" + group)
            component = actor.get_component_by_class(unreal.SkeletalMeshComponent)
            component.set_skeletal_mesh_asset(mesh)
            if animation is not None:
                component.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
                data = component.get_editor_property("animation_data")
                data.set_editor_property("anim_to_play", animation)
                data.set_editor_property("saved_looping", True)
                data.set_editor_property("saved_playing", True)
                component.set_editor_property("animation_data", data)
    print(f"Staged {len(pending)} reviewed population placements")


stage(json.loads(Path(os.environ["HARBOR_POPULATION_CONFIG"]).read_text(encoding="utf-8")))
