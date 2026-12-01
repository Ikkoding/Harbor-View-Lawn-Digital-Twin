# Park cast

The 2040 level places 87 character actors using 34 shared, textured static meshes. The family mesh includes four people. The original bicycles are separate from the riders. Two commuters stand beside their bicycles.

[Review material colors in UE](Previews/Park-Cast-UE.jpg) · [Role and placement inventory](park-cast.json)

[Current dog park models and sources](../Characters/Dogs/README.md)

## Picnic blankets

The 16 blankets host 38 individually placed guests. Six family groups include a child, and ten pairs use different seated, reaching and stretching poses. All five variants are textured static meshes. The blankets and picnic items are part of the PicnicRental mesh. People are separate actors under Characters/People.

[Blender close-ups of two blanket groups](Previews/Picnic-Groups.jpg)

Three additional models come from the Innerscene library. The child is adapted from Eli in the family model and the stretching visitor uses the existing Picnic mesh.

- [PicnicJamie](https://www.innerscene.com/tools/library/3d-parts/jamie-3d-person-woman-seated-on-floor-1a124883)
- [PicnicRest](https://www.innerscene.com/tools/library/3d-parts/sitting-with-knees-bent-3d-person-resting-c47749a7)
- [PicnicReach](https://www.innerscene.com/tools/library/3d-parts/crouching-to-pick-up-3d-person-kneeling-reaching-e8f99a55)

## Original park cast sources

The following Innerscene library models are published under CC0. The scene uses adapted static poses. The UE review image uses the base color buffer.
- [Runner](https://www.innerscene.com/tools/library/3d-parts/runner-mid-stride-3d-person-for-a-treadmill-00843a64)
- [Senior](https://www.innerscene.com/tools/library/3d-parts/ellis-3d-person-older-man-with-cane-c3ba9734)
- [Student](https://www.innerscene.com/tools/library/3d-parts/theo-3d-person-teenager-standing-with-backpack-a62b7955)
- [Family](https://www.innerscene.com/tools/library/3d-parts/sam-mina-eli-and-riley-3d-person-family-of-four-7d1199a8)
- [Cyclist](https://www.innerscene.com/tools/library/3d-parts/cyclist-on-a-spin-bike-3d-person-8ae68076)
- [DogStanding](https://www.innerscene.com/tools/library/3d-parts/standing-dog-bf156da2)
- [DogSmall](https://www.innerscene.com/tools/library/3d-parts/small-dog-standing-ce18ca9c)
- [DogSeated](https://www.innerscene.com/tools/library/3d-parts/medium-dog-sitting-c404663e)
- [Goose](https://www.innerscene.com/tools/library/3d-parts/goose-667a348d)
- [Pigeon](https://www.innerscene.com/tools/library/3d-parts/urban-pigeon-3977bbba)
- [Sparrow](https://www.innerscene.com/tools/library/3d-parts/sparrow-cbc5c52d)
- [Squirrel](https://www.innerscene.com/tools/library/3d-parts/eastern-gray-squirrel-220fce3d)
- [Queue](https://www.innerscene.com/tools/library/3d-parts/avery-morgan-rowan-and-sage-3d-person-queue-of-four-63b932d5)
- [Wheelchair](https://www.innerscene.com/tools/library/3d-parts/seated-adult-in-a-manual-wheelchair-05d08277)
- [Staff](https://www.innerscene.com/tools/library/3d-parts/taylor-3d-person-worker-with-clipboard-4590fe0f)
- [LaptopWorker](https://www.innerscene.com/tools/library/3d-parts/taylor-3d-person-woman-seated-on-chair-b792e2dc)
- [Picnic](https://www.innerscene.com/tools/library/3d-parts/seated-hamstring-stretch-3d-person-on-the-floor-6ce6c2b3)
- [Camera](https://www.innerscene.com/tools/library/3d-parts/compact-camera-f5cb8504)
- [Vendor](https://www.innerscene.com/tools/library/3d-parts/sam-3d-person-chef-with-original-toque-and-apron-cf280545)
- [Maintenance](https://www.innerscene.com/tools/library/3d-parts/drew-3d-person-construction-worker-with-hard-hat-and-hi-vis-a4aa98af)

For a rebuild from the previous two-visitor Blender scene, copy park-cast-sources.json to assets.json in the PARK_CAST working folder. Download each source as its key plus .glb. Run prepare_park_cast.py in Blender, build_park_cast.py against the previous scene and install_park_cast.py in the UE level.

