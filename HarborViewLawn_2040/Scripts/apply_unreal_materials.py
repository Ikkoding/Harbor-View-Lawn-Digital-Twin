"""Apply reversible PBR material overrides to recognized 2040 mesh sections."""
import re

import unreal


ROOT = "/Game/HarborViewLawn_2040"
# Linear RGB endpoints and roughness, with world-space variation in centimeters.
STYLES = {
    "sitewater": ("M_EastRiver_Preview", (0.025, 0.063, 0.073), (0.049, 0.104, 0.113), 0.22, 0.003),
    "detaillightconcrete": ("M_PromenadeConcrete", (0.29, 0.27, 0.24), (0.42, 0.39, 0.34), 0.82, 0.06),
    "detailwarmasphaltaggregate": ("M_WarmAsphalt", (0.033, 0.030, 0.028), (0.058, 0.052, 0.044), 0.89, 0.07),
    "v06waterfrontconcreteretainingface": ("M_QuayConcrete", (0.23, 0.22, 0.19), (0.38, 0.35, 0.29), 0.85, 0.04),
    "v05marshgrassliving": ("M_LivingMarshGrass", (0.035, 0.073, 0.022), (0.12, 0.18, 0.050), 0.84, 0.016),
}


def make_material(style):
    name, low, high, roughness, scale = style
    folder = ROOT + "/Materials"
    path = folder + "/" + name
    existing = unreal.load_asset(path)
    if isinstance(existing, unreal.Material):
        return existing
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    material = tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    edit = unreal.MaterialEditingLibrary
    noise = edit.create_material_expression(material, unreal.MaterialExpressionNoise, -650, 100)
    noise.set_editor_property("scale", scale)
    noise.set_editor_property("levels", 2)
    noise.set_editor_property("output_min", 0.0)
    noise.set_editor_property("output_max", 1.0)
    blend = edit.create_material_expression(material, unreal.MaterialExpressionLinearInterpolate, -220, 0)
    for index, (pin, color) in enumerate((("A", low), ("B", high))):
        node = edit.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -650, -300 + 160 * index)
        node.set_editor_property("constant", unreal.LinearColor(*color, 1.0))
        if not edit.connect_material_expressions(node, "", blend, pin):
            raise RuntimeError(f"Could not connect {name} {pin}")
    if not edit.connect_material_expressions(noise, "", blend, "Alpha"):
        raise RuntimeError(f"Could not connect {name} noise")
    if not edit.connect_material_property(blend, "", unreal.MaterialProperty.MP_BASE_COLOR):
        raise RuntimeError(f"Could not connect {name} base color")
    node = edit.create_material_expression(material, unreal.MaterialExpressionConstant, -240, 210)
    node.set_editor_property("r", roughness)
    if not edit.connect_material_property(node, "", unreal.MaterialProperty.MP_ROUGHNESS):
        raise RuntimeError(f"Could not connect {name} roughness")
    edit.recompile_material(material)
    if not unreal.EditorAssetLibrary.save_loaded_asset(material):
        raise RuntimeError(f"Could not save {name}")
    return material


world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world.get_path_name().partition(".")[0] != ROOT + "/Maps/HarborViewLawn_2040":
    raise RuntimeError("Open the 2040 working map")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
applied = {}
for actor in actors.get_all_level_actors():
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    if component is None:
        continue
    for index, original in enumerate(component.get_editor_property("static_mesh").get_editor_property("static_materials")):
        source = original.get_editor_property("material_interface")
        key = re.sub(r"[^a-z0-9]", "", source.get_name().lower()) if source else ""
        style = STYLES.get(key)
        if style:
            if key not in applied:
                applied[key] = [make_material(style), 0]
            material, count = applied[key]
            component.modify()
            component.set_material(index, material)
            applied[key][1] = count + 1
if applied:
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("PBR overrides:", {key: entry[1] for key, entry in applied.items()})
