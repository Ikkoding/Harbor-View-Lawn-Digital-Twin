# Harbor View Lawn 2040

Open the Unreal Engine 5.8 project in the repository's HarborViewLawn directory. Load the map at `/Game/HarborViewLawn_2040/Maps/HarborViewLawn_2040`. The folders here match the team’s Outliner structure. Unreal package paths use engine-compatible names. The [Outliner inventory](Documentation/outliner.json) records actor labels by folder.

## Lighting in Unreal Editor

Use File → Execute Python Script and choose a cue inside Lighting. Daylight and Nighttime each have one cue. Golden Hour contains WarmSun for low direct sunlight on the lawn and Afterglow for the sun below the horizon with city windows and strings illuminated. The lighting rig uses the same map and cameras. Save the level to retain a chosen cue.

The Blender bulb mesh has 200 connected mesh pieces. Fourteen source-derived positions at least four meters apart carry local, warm, shadowless light pools. The skyline shader varies lit windows by facade grid cell. Both river mesh groups use animated normals. Screen-space reflection coverage changes with camera framing and renderer quality. Sun headings, window occupancy and lamp intensities are art-directed starting points.

## Characters and interaction

Six individual UE Level Sequences are available under `/Game/HarborViewLawn_2040/Characters`. Search for `Preview_` in the Content Browser, open a clip in Sequencer and scrub its transform track. Dogs and geese use separate original static animal meshes. The pedestrian, cyclist, bird and squirrel use editor markers pending rigs. Reference each sequence as a blocking reference when setting up future shots. Final performance clips need a compatible skeleton, prop contacts, foot placement and individual retiming.

| Preview | Source | Activity to match with a rig |
| --- | --- | --- |
| People | Connected triangles on mapped path 1257980093 near north entrance | Walk, pause, turn and read |
| Cyclists | Brooklyn Bridge Park Greenway.001 | Pedal, coast and stop |
| Dogs | Connected triangles inside the dog park surface | Walk, sniff and pause |
| Geese | Short segment joining two existing goose placements in the habitat | Waddle, graze and rest |
| Birds | Canopy vertex of tree 11694772583 | Short flight, landing and perching |
| Squirrels | Base and approximate trunk axis of the same tree | Approach, climb and pause |

The [route measurements](Documentation/activity-routes.json) include 648 sample rays on four ground routes with no hits on the named fixture types. These are short test segments. Surface slope, turning envelopes, dynamic collisions, tree contact, gate clearance and wheelchair access still need shot-level review. Editor markers identify signs, the fountain, the rental counter, food stand and movable table sets.

The stage supports 3 dogs and 8 geese in daylight, 2 and 5 at golden hour, and 1 and 1 at night. Set HARBOR_DENSITY between 0 and 1 to scale those budgets. Human density remains limited by the grouped source proxy mesh.

## Asset audit and outstanding work

The UE project registry returned no skeletal mesh, animation sequence, animation blueprint, rig or blend-space asset. The Blender file contains zero armatures and eight fountain spray actions. Remaining assets include human walking, seated, wheelchair, bicycle, stroller, queue, service and interaction animations, plus dog, goose, bird and squirrel rigs and species-specific clips. The team can replace the route markers and meshes with licensed assets using the population staging script. The Blueprints directory is reserved for the matching animation blueprints once skeletons are available.

The water and dusk lights are live effects. Source fountain actions still need an Unreal counterpart. Wind-driven foliage, branch movement, string sway, mist, boats, clouds, clothing and hair require further authoring and verification. Close-up string-light meshes reported degenerate tangent warnings. The original working map files and geometry pilot are described in Documentation.

## Rebuild the current layout

Run the base Blender grouped export and UE build from Scripts, then export the intervention parts with `export_intervention_parts.py` using HARBOR_SPLIT_DIR. In the editor run `organize_working_level.py` with the same directory, then `install_activity_previews.py` and a lighting cue. Keep the split metadata in Documentation/intervention-parts.json for route staging. Rebuild route data with extract_review_routes.py and check_route_clearance.py in Blender, setting HARBOR_ROUTES to Documentation/activity-routes.json. The six preview sequences are created once so subsequent runs preserve team edits. The Blender source remains fully editable.
