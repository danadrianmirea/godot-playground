# HEMA fencer

Edit the polygon meshes in [Fencer.blend](Fencer.blend) and [GearRack.blend](GearRack.blend) directly. Each file contains its own copy of the equipment. Apply design changes to both copies. The blackened steel weave is packed into each file.

The player opens in training clothes. Press Alt-H in Blender's 3D viewport to reveal the equipment. Hide the corresponding clothing while checking fit. Keep the object names, parenting and origins intact. Player.gd rotates the rigid Torso, Arm, Fore, Thigh, Shin and Trainer objects and switches meshes by name.

Export the complete scene as glTF Binary with +Y up, including hidden objects. Save to Fencer.glb or GearRack.glb in the project root. Godot extracts the packed texture during import. Each pickup must remain a single mesh with its origin at the rack slot.

In Godot, select Player and use Preview Gear to check individual pieces. The game starts in training clothes. E picks up gear and F returns it within one metre of the stand.

[Training clothes](FencerPreview.png) · [Full kit](Equipped.png) · [Mask](MaskPreview.png) · [Rack](GearRackPreview.png)
