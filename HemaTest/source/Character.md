Open Fencer.blend in Blender 4.0 or later. Alt-H reveals the equipment meshes. The hierarchy uses separate objects pivoting at the hips, knees, ankles, shoulders and elbows. Godot animates the joints in Player.gd and swaps visible meshes by stage. Keep object names and pivots intact when exporting all objects to Fencer.glb with +Y up, including hidden objects.

The head uses an adapted subset of MakeHuman's CC0 base.obj. Original license and credits are in base.obj.
https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj

To regenerate the original Blender and GLB files from the project root, run `blender -b --factory-startup --python source/fencer.py`. This overwrites manual edits to both files.

The same script also regenerates GearRack.blend and GearRack.glb. Within one meter of any rack edge, E equips the nearest available piece and F returns the worn piece whose rack slot is closest. Both keys work once per press.
