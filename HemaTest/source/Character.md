# HEMA fencer

Edit [Fencer.blend](Fencer.blend) and [GearRack.blend](GearRack.blend) directly. Each file contains its own copy of the equipment. Apply design changes to both copies. The materials and texture maps are packed into the Blender files.

The player opens in training clothes. Press Alt-H in Blender's 3D viewport to reveal the equipment. Hide the corresponding clothing while checking fit. Keep the object names, parenting and origins intact. Player.gd rotates the rigid Torso, Arm, Fore, Thigh, Shin and Trainer objects and switches meshes by name.

Export the complete scene as glTF Binary with +Y up, UVs, normals and tangents, including hidden objects. Save to Fencer.glb or GearRack.glb in the project root. Godot extracts the packed textures during import. Each pickup must remain a single mesh with its origin at the rack slot.

In Godot, select Player and use Preview Gear to check individual pieces. The game starts in training clothes. E picks up gear and F returns it within one metre of the stand.

## Godot previews

[Training clothes](FencerPreview.png) · [Face](Portrait.png) · [Full kit](Equipped.png) · [Mask](MaskPreview.png) · [Feder](FederPreview.png) · [Rack](GearRackPreview.png) · [Gym](CourtPreview.png)

## Materials and references

The texture sources are AI-generated illustrations of a fictional adult athlete and his equipment. The front and profile images in head.png and side.png were projected onto the head and baked into a 2048-pixel UV atlas. Skin, fabric and equipment use the original swatches in this folder and tangent-space detail maps baked in Blender. Eyes and facial hair are part of the static texture. The helmet and guards use rigid meshes.

- [Figure proportions](https://www.thedrawingsource.com/figure-drawing-proportions.html) and [facial surface detail](https://www.digitalrealitylab.com/blog/3d-scan-textures/) informed the anatomy and skin work.
- The [Regenyei Standard](https://hemasupplies.com/product/standard-feder/) reference specifies a 100 cm blade, 25 cm crossguard and 32 cm grip including the pommel. The model uses a flared schilt, folded tip, oval cord grip and pear pommel.
- Equipment references include the [SPES AP Light jacket](https://www.trainingsschwerter.de/en/SPES-AP-Light-HEMA-Jacket-350N-color/SW10295M.157), [Black Lobster gloves](https://histfenc.eu/en/men/1282-black-lobster-heavy-gloves-350n.html), [knee shells](https://histfenc.eu/en/men/88-shell-knee-overlays-5901290007739.html) and [Unity overlay](https://histfenc.eu/en/home/144-unity-mask-overlay-ng-800n-5905841807472.html).
