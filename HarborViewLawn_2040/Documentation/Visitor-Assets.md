# Previous visitor assets and material treatment

[Current stakeholder and wildlife models](Park-Cast.md). This page documents the earlier two-visitor build.

The level uses two static CC0 characters published by Innerscene, adapted from MakeHuman CC0 assets. The figures have embedded skin, hair and clothing textures. The Blender source stores the textures and shares the mesh data between visitors. The UE map places 25 separate actors on the previous foot positions and uses their previous heights and headings.

- [Relaxed stance](https://www.innerscene.com/tools/library/3d-parts/relaxed-stance-3d-person-standing-139755ea) — source GLB SHA-256 c51e54d75e118463d81debba7f6ec11a55bc3bf390ec493f830b8887301371ea.
- [Thoughtful stance](https://www.innerscene.com/tools/library/3d-parts/thoughtful-stance-3d-person-standing-4ac99d5a) — source GLB SHA-256 7a07d0ab0bb7783c5245d6a14f6abbd7da52b5fff86d46a3d8b0ff7a770f15b9.

The two poses and outfits repeat. The characters have no animation skeletons. The original seven cyclists and bicycles are preserved together. For an update from the earlier proxy scene, place the two downloads under HARBOR_VISITORS as relaxed.glb and thoughtful.glb, run upgrade_static_visitors.py in Blender, then run refresh_visitor_visuals.py and restore_tree_atlas.py in UE with the same environment variable.

The tree material uses the original 256-pixel branch atlas, UVs and alpha mask on both sides. World-space tonal variation breaks up the lawn, bark, limestone, roofing and shoreline stone. Water roughness is 0.28. The warm-sun cue uses a 4650 K key, cooler fill, a 1.1 degree source angle and reduced exposure. The overhead context remains simplified massing.
