"""Restore the source tree's branch atlas and its cutout silhouette in UE."""
import os
from pathlib import Path
import unreal

folder="/Game/HarborViewLawn_2040/Materials"
texture=unreal.load_asset(folder+"/TreeBranch")
if texture is None:
    task=unreal.AssetImportTask()
    task.filename=str(Path(os.environ["HARBOR_VISITORS"])/"TreeBranch.png")
    task.destination_path=folder
    task.automated=True
    task.save=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture=unreal.load_asset(folder+"/TreeBranch")
assert isinstance(texture,unreal.Texture2D)
name="M_TreeBranch_Masked"
material=unreal.load_asset(folder+"/"+name)
if material is None:
    material=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,unreal.Material,unreal.MaterialFactoryNew())
    material.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED)
    material.set_editor_property("two_sided",True)
    material.set_editor_property("opacity_mask_clip_value",.30)
    edit=unreal.MaterialEditingLibrary
    tex=edit.create_material_expression(material,unreal.MaterialExpressionTextureSample)
    tex.set_editor_property("texture",texture)
    assert edit.connect_material_property(tex,"RGB",unreal.MaterialProperty.MP_BASE_COLOR)
    assert edit.connect_material_property(tex,"A",unreal.MaterialProperty.MP_OPACITY_MASK)
    rough=edit.create_material_expression(material,unreal.MaterialExpressionConstant)
    rough.set_editor_property("r",.82)
    assert edit.connect_material_property(rough,"",unreal.MaterialProperty.MP_ROUGHNESS)
    edit.recompile_material(material)
    assert unreal.EditorAssetLibrary.save_loaded_asset(material)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tree=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=="Trees")
comp=tree.get_component_by_class(unreal.StaticMeshComponent)
idx=comp.get_material_index("leaves")
assert idx>=0
comp.modify()
comp.set_material(idx,material)
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("Verified leaf slot",idx,comp.get_material(idx).get_path_name())
